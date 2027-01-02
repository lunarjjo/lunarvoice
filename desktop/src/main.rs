//! lunarvoice-asr — a tiny command-line bridge to the TinyASR C API.
//!
//! Commands:
//!   lunarvoice-asr version
//!   lunarvoice-asr transcribe --model FILE --vad FILE --lang CODE --pcm FILE
//!                             [--threads N] [--beam N] [--para FILE]
//!   lunarvoice-asr detect --model FILE --vad FILE --pcm FILE [--candidates "en,id,..."]
//!
//! The PCM file is raw mono float32 little-endian at 16 kHz in [-1, 1].
//! Output is one JSON array of word objects per line, like the Android app.
//! `detect` prints one JSON object: {"lang":"en","p":0.9312}.

extern crate tinyasr;

use std::env;
use std::ffi::{CStr, CString};
use std::fs::File;
use std::io::{self, Read, Write};
use std::os::raw::{c_char, c_float};
use std::process::ExitCode;

#[repr(C)]
struct Models {
    _private: [u8; 0],
}

#[repr(C)]
struct TFile {
    _private: [u8; 0],
}

#[repr(C)]
struct Lid {
    _private: [u8; 0],
}

extern "C" {
    fn tinyasr_version() -> u32;
    fn tinyasr_load_file(
        asr: *const c_char,
        vad: *const c_char,
        err: *mut c_char,
        err_len: usize,
    ) -> *mut Models;
    fn tinyasr_set_threads(m: *mut Models, n: u32);
    fn tinyasr_set_para_file(
        m: *mut Models,
        para: *const c_char,
        err: *mut c_char,
        err_len: usize,
    ) -> i32;
    fn tinyasr_file_new(
        m: *const Models,
        lang: *const c_char,
        beam: u32,
        err: *mut c_char,
        err_len: usize,
    ) -> *mut TFile;
    fn tinyasr_file_push(f: *mut TFile, pcm: *const c_float, n: usize);
    fn tinyasr_file_finish(f: *mut TFile);
    fn tinyasr_file_next(f: *mut TFile) -> *const c_char;
    fn tinyasr_file_progress(f: *const TFile) -> c_float;
    fn tinyasr_file_free(f: *mut TFile);
    fn tinyasr_free(m: *mut Models);
    fn tinylid_load(model: *const u8, len: usize) -> *mut Lid;
    fn tinylid_free(m: *mut Lid);
    fn tinylid_set_vad(m: *mut Lid, data: *const u8, len: usize) -> i32;
    fn tinylid_detect(
        m: *const Lid,
        audio: *const c_float,
        n: usize,
        candidates: *const c_char,
        lang_out: *mut c_char,
        lang_len: usize,
        p_out: *mut c_float,
    ) -> i32;
}

const CHUNK: usize = 4096;

fn cpath(p: &str) -> Result<CString, String> {
    CString::new(p.as_bytes()).map_err(|_| format!("path contains a null byte: {p}"))
}

fn err_string(buf: &[c_char]) -> String {
    let s = unsafe { CStr::from_ptr(buf.as_ptr()) }.to_string_lossy().trim().to_string();
    if s.is_empty() { "unknown error".to_string() } else { s }
}

fn usage() -> ExitCode {
    eprintln!(
        "Lunarvoice ASR bridge\n\n\
         Usage:\n\
         \x20 lunarvoice-asr version\n\
         \x20 lunarvoice-asr transcribe --model FILE --vad FILE --lang CODE --pcm FILE\n\
         \x20                          [--threads N] [--beam N] [--para FILE]\n\
         \x20 lunarvoice-asr detect --model FILE --vad FILE --pcm FILE [--candidates LIST]\n\n\
         The PCM file must be mono float32 little-endian at 16 kHz in [-1, 1].\n\
         transcribe prints one JSON array of words per line.\n\
         detect prints one JSON object with the detected language and probability."
    );
    ExitCode::from(2)
}

fn drain(f: *mut TFile, out: &mut impl Write) -> io::Result<()> {
    loop {
        let p = unsafe { tinyasr_file_next(f) };
        if p.is_null() {
            return Ok(());
        }
        let s = unsafe { CStr::from_ptr(p) }.to_string_lossy();
        writeln!(out, "{s}")?;
    }
}

fn transcribe(args: &[String]) -> ExitCode {
    let mut model = None;
    let mut vad = None;
    let mut lang = None;
    let mut pcm = None;
    let mut para = None;
    let mut threads: u32 = 0;
    let mut beam: u32 = 0;
    let mut i = 0;
    while i < args.len() {
        let key = args[i].as_str();
        let mut value = || -> Option<String> {
            if i + 1 < args.len() {
                i += 1;
                Some(args[i].clone())
            } else {
                None
            }
        };
        match key {
            "--model" => model = value(),
            "--vad" => vad = value(),
            "--lang" => lang = value(),
            "--pcm" => pcm = value(),
            "--para" => para = value(),
            "--threads" => threads = value().and_then(|v| v.parse().ok()).unwrap_or(0),
            "--beam" => beam = value().and_then(|v| v.parse().ok()).unwrap_or(0),
            "-h" | "--help" => return usage(),
            other => {
                eprintln!("unknown option: {other}");
                return usage();
            }
        }
        i += 1;
    }
    let (Some(model), Some(vad), Some(lang), Some(pcm)) = (model, vad, lang, pcm) else {
        eprintln!("transcribe needs --model, --vad, --lang and --pcm");
        return usage();
    };

    let c_model = match cpath(&model) {
        Ok(v) => v,
        Err(e) => return fail(&e),
    };
    let c_vad = match cpath(&vad) {
        Ok(v) => v,
        Err(e) => return fail(&e),
    };
    let c_lang = match CString::new(lang.as_bytes()) {
        Ok(v) => v,
        Err(_) => return fail("language code contains a null byte"),
    };

    let mut err = [0 as c_char; 512];
    let m = unsafe { tinyasr_load_file(c_model.as_ptr(), c_vad.as_ptr(), err.as_mut_ptr(), err.len()) };
    if m.is_null() {
        return fail(&format!("cannot load model: {}", err_string(&err)));
    }

    if let Some(para) = para {
        let c_para = match cpath(&para) {
            Ok(v) => v,
            Err(e) => {
                unsafe { tinyasr_free(m) };
                return fail(&e);
            }
        };
        if unsafe { tinyasr_set_para_file(m, c_para.as_ptr(), err.as_mut_ptr(), err.len()) } != 1 {
            eprintln!("warning: paragraph model not loaded: {}", err_string(&err));
        }
    }

    let auto = std::thread::available_parallelism().map(|n| n.get() as u32).unwrap_or(1);
    let n = if threads == 0 { auto.clamp(1, 8) } else { threads };
    unsafe { tinyasr_set_threads(m, n) };

    let f = unsafe { tinyasr_file_new(m, c_lang.as_ptr(), beam, err.as_mut_ptr(), err.len()) };
    if f.is_null() {
        let msg = format!("cannot start recognition: {}", err_string(&err));
        unsafe { tinyasr_free(m) };
        return fail(&msg);
    }

    let mut input = match File::open(&pcm) {
        Ok(v) => v,
        Err(e) => {
            unsafe {
                tinyasr_file_free(f);
                tinyasr_free(m);
            }
            return fail(&format!("cannot open {pcm}: {e}"));
        }
    };

    let stdout = io::stdout();
    let mut out = io::BufWriter::new(stdout.lock());
    let mut raw = vec![0u8; CHUNK * 4];
    let mut samples = [0f32; CHUNK];
    let mut last_step = 0u32;
    let mut result = Ok(());
    loop {
        let mut filled = 0usize;
        while filled < raw.len() {
            match input.read(&mut raw[filled..]) {
                Ok(0) => break,
                Ok(k) => filled += k,
                Err(e) if e.kind() == io::ErrorKind::Interrupted => continue,
                Err(e) => {
                    result = Err(e);
                    break;
                }
            }
        }
        if result.is_err() {
            break;
        }
        let count = filled / 4;
        if count == 0 {
            break;
        }
        for (slot, bytes) in samples.iter_mut().zip(raw[..count * 4].chunks_exact(4)) {
            *slot = f32::from_le_bytes([bytes[0], bytes[1], bytes[2], bytes[3]]);
        }
        unsafe { tinyasr_file_push(f, samples.as_ptr(), count) };
        if let Err(e) = drain(f, &mut out) {
            result = Err(e);
            break;
        }
        let step = (unsafe { tinyasr_file_progress(f) } * 10.0) as u32;
        if step > last_step {
            last_step = step;
            eprintln!("progress {}%", step * 10);
        }
    }

    if result.is_ok() {
        unsafe { tinyasr_file_finish(f) };
        if let Err(e) = drain(f, &mut out) {
            result = Err(e);
        }
    }
    let _ = out.flush();

    unsafe {
        tinyasr_file_free(f);
        tinyasr_free(m);
    }

    match result {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => fail(&format!("read/write error: {e}")),
    }
}

fn pcm_from_file(path: &str) -> Result<Vec<f32>, String> {
    let bytes = std::fs::read(path).map_err(|e| format!("cannot read {path}: {e}"))?;
    let mut out = Vec::with_capacity(bytes.len() / 4);
    for chunk in bytes.chunks_exact(4) {
        out.push(f32::from_le_bytes([chunk[0], chunk[1], chunk[2], chunk[3]]));
    }
    Ok(out)
}

fn detect(args: &[String]) -> ExitCode {
    let mut model = None;
    let mut vad = None;
    let mut pcm = None;
    let mut candidates: Option<String> = None;
    let mut i = 0;
    while i < args.len() {
        let key = args[i].as_str();
        let mut value = || -> Option<String> {
            if i + 1 < args.len() {
                i += 1;
                Some(args[i].clone())
            } else {
                None
            }
        };
        match key {
            "--model" => model = value(),
            "--vad" => vad = value(),
            "--pcm" => pcm = value(),
            "--candidates" => candidates = value(),
            "-h" | "--help" => return usage(),
            other => {
                eprintln!("unknown option: {other}");
                return usage();
            }
        }
        i += 1;
    }
    let (Some(model), Some(vad), Some(pcm)) = (model, vad, pcm) else {
        eprintln!("detect needs --model, --vad and --pcm");
        return usage();
    };

    let model_bytes = match std::fs::read(&model) {
        Ok(v) if !v.is_empty() => v,
        Ok(_) => return fail(&format!("language model is empty: {model}")),
        Err(e) => return fail(&format!("cannot read {model}: {e}")),
    };
    let m = unsafe { tinylid_load(model_bytes.as_ptr(), model_bytes.len()) };
    if m.is_null() {
        return fail("cannot load the tinylid language model");
    }
    if let Ok(vad_bytes) = std::fs::read(&vad) {
        if unsafe { tinylid_set_vad(m, vad_bytes.as_ptr(), vad_bytes.len()) } != 0 {
            eprintln!("warning: VAD not loaded; detecting on the raw audio");
        }
    } else {
        eprintln!("warning: VAD file not readable; detecting on the raw audio");
    }
    let audio = match pcm_from_file(&pcm) {
        Ok(v) => v,
        Err(e) => {
            unsafe { tinylid_free(m) };
            return fail(&e);
        }
    };
    if audio.is_empty() {
        unsafe { tinylid_free(m) };
        return fail("the PCM file is empty");
    }

    let cand = candidates.unwrap_or_default();
    let c_cand = match CString::new(cand.as_bytes()) {
        Ok(v) => v,
        Err(_) => {
            unsafe { tinylid_free(m) };
            return fail("candidates contain a null byte");
        }
    };
    let mut lang_buf = [0 as c_char; 32];
    let mut p: f32 = 0.0;
    let rc = unsafe {
        tinylid_detect(
            m,
            audio.as_ptr(),
            audio.len(),
            c_cand.as_ptr(),
            lang_buf.as_mut_ptr(),
            lang_buf.len(),
            &mut p,
        )
    };
    unsafe { tinylid_free(m) };
    match rc {
        1 => {
            let lang = unsafe { CStr::from_ptr(lang_buf.as_ptr()) }.to_string_lossy();
            let p = if p.is_finite() { p.clamp(0.0, 1.0) } else { 0.0 };
            println!("{{\"lang\":\"{}\",\"p\":{:.4}}}", lang, p);
            ExitCode::SUCCESS
        }
        0 => fail("no language was detected (no speech, or none of the candidates is known)"),
        _ => fail("language detection failed"),
    }
}

fn fail(msg: &str) -> ExitCode {
    eprintln!("error: {msg}");
    ExitCode::from(1)
}

fn main() -> ExitCode {
    let args: Vec<String> = env::args().skip(1).collect();
    match args.first().map(String::as_str) {
        Some("version") | Some("--version") | Some("-V") => {
            println!("{}", unsafe { tinyasr_version() });
            ExitCode::SUCCESS
        }
        Some("transcribe") => transcribe(&args[1..]),
        Some("detect") => detect(&args[1..]),
        Some("-h") | Some("--help") | Some("help") => usage(),
        Some(other) => {
            eprintln!("unknown command: {other}");
            usage()
        }
        None => usage(),
    }
}
