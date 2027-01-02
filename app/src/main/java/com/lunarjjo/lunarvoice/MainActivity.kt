package com.lunarjjo.lunarvoice

import android.net.Uri
import android.os.Bundle
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts.CreateDocument
import androidx.activity.result.contract.ActivityResultContracts.OpenDocument
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.*
import java.io.File
import java.io.OutputStream

class MainActivity : ComponentActivity() {
    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        setContent {
            MaterialTheme(darkColorScheme(primary = Color(0xFFC3CEF0))) { Surface(Modifier.fillMaxSize()) { App() } }
        }
    }
}

@Composable
fun <T> Chips(items: List<Pair<String, T>>, selected: T, pick: (T) -> Unit) =
    Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        items.forEach { (name, v) -> FilterChip(v == selected, { pick(v) }, { Text(name) }) }
    }

@Composable
fun Knob(name: String, value: Float, range: ClosedFloatingPointRange<Float>, set: (Float) -> Unit) = Column {
    Text("$name: ${value.toInt()}")
    Slider(value, set, valueRange = range)
}

@Composable
fun App() {
    val ctx = LocalContext.current
    val scope = rememberCoroutineScope()
    var video by remember { mutableStateOf<Uri?>(null) }
    var langs by remember { mutableStateOf(listOf("id", "en")) }
    var lang by remember { mutableStateOf("id") }
    var langOpen by remember { mutableStateOf(false) }
    var chars by remember { mutableFloatStateOf(42f) }
    var style by remember { mutableStateOf(Style()) }
    val cues = remember { mutableStateListOf<Cue>() }
    var status by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }
    var taps by remember { mutableIntStateOf(0) }
    var save by remember { mutableStateOf<(OutputStream) -> Unit>({}) }
    val saver = rememberLauncherForActivityResult(CreateDocument("application/octet-stream")) { u ->
        if (u != null) scope.launch(Dispatchers.IO) {
            status = runCatching { ctx.contentResolver.openOutputStream(u)!!.use(save) }
                .fold({ "Tersimpan" }, { "Gagal menyimpan: ${it.message}" })
        }
    }
    val picker = rememberLauncherForActivityResult(OpenDocument()) { if (it != null) { video = it; cues.clear() } }
    LaunchedEffect(Unit) {
        withContext(Dispatchers.IO) {
            runCatching {
                langs = catalog(ctx.filesDir).keys.filter { it !in listOf("silero-vad", "tinylid", "tinypar") }
                    .sortedBy { langName(it) }
            }
        }
    }
    fun export(name: String, text: String) { save = { it.write(text.toByteArray()) }; saver.launch(name) }

    fun generate() = scope.launch {
        busy = true
        try {
            val (detectedLang, result) = withContext(Dispatchers.IO) {
                status = "Menyiapkan model…"
                val cat = catalog(ctx.filesDir)
                val vad = fetch(ctx.filesDir, cat.getValue("silero-vad"))
                val pcm = File(ctx.cacheDir, "audio.pcm")
                status = "Membaca audio…"
                extractAudio(ctx, video!!, pcm)
                val chosen = if (lang == "auto") {
                    status = "Mendeteksi bahasa…"
                    val lid = fetch(ctx.filesDir, cat.getValue("tinylid"))
                    val candidates = cat.keys
                        .filter { it !in listOf("silero-vad", "tinylid", "tinypar") }
                        .map { it.substringBefore("-") }.distinct().joinToString(",")
                    val answer = Asr.detect(lid.path, vad.path, candidates, pcm.path)
                        ?: error("Bahasa tidak terdeteksi; pilih bahasa secara manual")
                    val code = answer.substringBefore("|")
                    cat.keys.firstOrNull { it.equals(code, true) }
                        ?: cat.keys.firstOrNull { it.substringBefore("-").equals(code.substringBefore("-"), true) }
                        ?: error("Bahasa $code tidak tersedia")
                } else lang
                val model = fetch(ctx.filesDir, cat[chosen] ?: error("Bahasa tidak tersedia"))
                status = "Mentranskripsi…"
                val raw = Asr.run(model.path, vad.path, chosen, pcm.path).decodeToString()
                pcm.delete()
                chosen to cues(raw, chosen, chars.toInt())
            }
            lang = detectedLang
            cues.clear(); cues.addAll(result)
            status = "${cues.size} baris subtitle"
        } catch (e: Exception) { status = "Gagal: ${e.message}" }
        busy = false
    }

    LazyColumn(Modifier.safeDrawingPadding().padding(horizontal = 16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        item {
            // Kredit tersembunyi: ketuk judul 5 kali.
            Text("Lunarvoice", style = MaterialTheme.typography.headlineMedium, modifier = Modifier.clickable {
                if (++taps % 5 == 0) Toast.makeText(ctx, "Developed by LunarJJO", Toast.LENGTH_SHORT).show()
            })
        }
        item { OutlinedButton({ picker.launch(arrayOf("video/*")) }, enabled = !busy) { Text(if (video == null) "Pilih video" else "Ganti video") } }
        item {
            Text("Bahasa ucapan")
            Box {
                OutlinedButton({ langOpen = true }, enabled = !busy) {
                    Text(if (lang == "auto") "Deteksi otomatis" else langName(lang))
                }
                DropdownMenu(expanded = langOpen, onDismissRequest = { langOpen = false }) {
                    DropdownMenuItem(text = { Text("Deteksi otomatis") }, onClick = { lang = "auto"; langOpen = false })
                    langs.forEach { code ->
                        DropdownMenuItem(text = { Text(langName(code)) }, onClick = { lang = code; langOpen = false })
                    }
                }
            }
        }
        item { Knob("Maksimal huruf per subtitle", chars, 16f..84f) { chars = it } }
        item {
            Button({ generate() }, Modifier.fillMaxWidth(), enabled = video != null && !busy) { Text("Buat subtitle") }
            if (busy) LinearProgressIndicator(Modifier.fillMaxWidth())
            Text(status)
        }
        if (cues.isNotEmpty()) {
            item {
                Box(Modifier.fillMaxWidth().background(Color(0xFF556070)).padding(12.dp)) {
                    val preview = remember(cues[0].text, style) { drawSub(cues[0].text, style, 720).asImageBitmap() }
                    Image(preview, "Pratinjau gaya", Modifier.fillMaxWidth())
                }
                Knob("Ukuran", style.size, 3f..10f) { style = style.copy(size = it) }
                Knob("Posisi dari bawah (%)", style.y, 0f..80f) { style = style.copy(y = it) }
                Chips(listOf("Putih" to -1, "Kuning" to 0xFFFFE14D.toInt(), "Cyan" to 0xFF5CE1FF.toInt(), "Hijau" to 0xFF7CFF8A.toInt(), "Pink" to 0xFFFF8AC4.toInt()), style.color) { style = style.copy(color = it) }
                Chips(listOf("Sans" to "sans-serif", "Serif" to "serif", "Mono" to "monospace", "Condensed" to "sans-serif-condensed"), style.font) { style = style.copy(font = it) }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    FilterChip(style.bold, { style = style.copy(bold = !style.bold) }, { Text("Tebal") })
                    FilterChip(style.outline, { style = style.copy(outline = !style.outline) }, { Text("Garis tepi") })
                    FilterChip(style.box, { style = style.copy(box = !style.box) }, { Text("Latar") })
                    FilterChip(style.caps, { style = style.copy(caps = !style.caps) }, { Text("KAPITAL") })
                }
            }
            item {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton({ export("subtitle.srt", srt(cues)) }, enabled = !busy) { Text("SRT") }
                    OutlinedButton({ export("subtitle.vtt", vtt(cues)) }, enabled = !busy) { Text("VTT") }
                    OutlinedButton({ export("subtitle.ass", ass(cues, style)) }, enabled = !busy) { Text("ASS") }
                }
                Button({
                    val out = File(ctx.cacheDir, "lunarvoice.mp4")
                    busy = true; status = "Merender video, jangan tutup aplikasi…"
                    render(ctx, video!!, cues.toList(), style, out) { error ->
                        busy = false
                        if (error != null) status = "Gagal: $error"
                        else { save = { os -> out.inputStream().use { it.copyTo(os) } }; saver.launch("lunarvoice.mp4") }
                    }
                }, Modifier.fillMaxWidth(), enabled = !busy) { Text("Render video dengan subtitle") }
            }
            itemsIndexed(cues) { i, q ->
                OutlinedTextField(q.text, { cues[i] = q.copy(text = it) }, Modifier.fillMaxWidth(),
                    label = { Text("${ts(q.start, ".")} – ${ts(q.end, ".")}") })
            }
        }
    }
}
