package com.lunarjjo.lunarvoice

import android.content.Context
import android.graphics.*
import android.media.*
import android.net.Uri
import android.text.*
import androidx.media3.common.MediaItem
import androidx.media3.common.MimeTypes
import androidx.media3.common.util.Size
import androidx.media3.effect.*
import androidx.media3.transformer.*
import com.google.common.collect.ImmutableList
import org.json.JSONArray
import java.io.File
import java.net.URL
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.Locale
import java.util.zip.GZIPInputStream

object Asr {
    init { System.loadLibrary("lunar") }
    external fun run(model: String, vad: String, lang: String, pcm: String): ByteArray
    /** Returns "<lang>|<probability>" or null when nothing was detected. */
    external fun detect(lid: String, vad: String, candidates: String, pcm: String): String?
}

data class Cue(val start: Double, val end: Double, val text: String)
data class Style(
    val size: Float = 5f, val y: Float = 8f, val color: Int = -1, val outline: Boolean = true,
    val box: Boolean = false, val bold: Boolean = true, val caps: Boolean = false, val font: String = "sans-serif",
)

fun langName(code: String): String {
    val base = Locale.forLanguageTag(code.substringBefore("-")).getDisplayLanguage(Locale.ENGLISH)
    val name = if (base.isBlank() || base.equals(code, true)) code else base.replaceFirstChar { it.uppercase() }
    return if (code.contains("-")) "$name (${code.substringAfter("-")})" else name
}

fun catalog(dir: File): Map<String, String> {
    val cache = File(dir, "models.json")
    runCatching { cache.writeText(URL("https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models.json").readText()) }
    val a = JSONArray(cache.readText())
    val all = List(a.length()) { a.getJSONObject(it) }.filter { it.getInt("version") <= 10 }.sortedBy { it.getInt("version") }
    return buildMap {
        for (o in all) o.getJSONArray("languages").let { l -> for (i in 0 until l.length()) put(l.getString(i), o.getString("model")) }
    }
}

fun fetch(dir: File, url: String): File {
    val out = File(dir, url.substringAfterLast('/').removeSuffix(".gz"))
    if (out.exists()) return out
    val tmp = File(dir, out.name + ".part")
    GZIPInputStream(URL(url).openStream()).use { i -> tmp.outputStream().use { i.copyTo(it) } }
    check(tmp.renameTo(out))
    return out
}

/** Audio video -> float mono 16 kHz. */
fun extractAudio(ctx: Context, uri: Uri, out: File) {
    val ex = MediaExtractor().apply { setDataSource(ctx, uri, null) }
    val track = (0 until ex.trackCount).firstOrNull { ex.getTrackFormat(it).getString(MediaFormat.KEY_MIME)!!.startsWith("audio/") }
        ?: error("Video tidak punya audio")
    ex.selectTrack(track)
    var fmt = ex.getTrackFormat(track)
    val codec = MediaCodec.createDecoderByType(fmt.getString(MediaFormat.KEY_MIME)!!)
    codec.configure(fmt, null, null, 0)
    codec.start()
    val info = MediaCodec.BufferInfo()
    var inputDone = false
    var phase = 0
    var sum = 0f
    var count = 0
    val four = ByteBuffer.allocate(4).order(ByteOrder.LITTLE_ENDIAN)
    try {
        out.outputStream().buffered().use { os ->
            while (true) {
                if (!inputDone) {
                    val i = codec.dequeueInputBuffer(10_000)
                    if (i >= 0) {
                        val n = ex.readSampleData(codec.getInputBuffer(i)!!, 0)
                        if (n < 0) {
                            codec.queueInputBuffer(i, 0, 0, 0, MediaCodec.BUFFER_FLAG_END_OF_STREAM)
                            inputDone = true
                        } else {
                            codec.queueInputBuffer(i, 0, n, ex.sampleTime, 0)
                            ex.advance()
                        }
                    }
                }
                val o = codec.dequeueOutputBuffer(info, 10_000)
                if (o == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) fmt = codec.outputFormat
                if (o < 0) continue
                val rate = fmt.getInteger(MediaFormat.KEY_SAMPLE_RATE)
                val ch = fmt.getInteger(MediaFormat.KEY_CHANNEL_COUNT)
                val isFloat = fmt.containsKey(MediaFormat.KEY_PCM_ENCODING) &&
                    fmt.getInteger(MediaFormat.KEY_PCM_ENCODING) == AudioFormat.ENCODING_PCM_FLOAT
                val buf = codec.getOutputBuffer(o)!!.order(ByteOrder.nativeOrder())
                buf.limit(info.offset + info.size); buf.position(info.offset)
                while (buf.remaining() >= ch * if (isFloat) 4 else 2) {
                    var s = 0f
                    repeat(ch) { s += if (isFloat) buf.float else buf.short / 32768f }
                    sum += s / ch; count++; phase += 16000
                    if (phase >= rate) {
                        four.putFloat(0, sum / count)
                        while (phase >= rate) { os.write(four.array()); phase -= rate }
                        sum = 0f; count = 0
                    }
                }
                codec.releaseOutputBuffer(o, false)
                if (info.flags and MediaCodec.BUFFER_FLAG_END_OF_STREAM != 0) break
            }
        }
    } finally { codec.release(); ex.release() }
}

fun cues(raw: String, lang: String, max: Int): List<Cue> {
    val words = raw.lines().filter { it.isNotBlank() }.flatMap { line ->
        val a = JSONArray(line)
        List(a.length()) { a.getJSONObject(it).run { Cue(getDouble("start"), getDouble("end"), getString("text").trim()) } }
    }.filter { it.text.isNotEmpty() }
    val sep = if (lang.take(2) in listOf("zh", "ja", "th")) "" else " "
    val out = mutableListOf<Cue>()
    for (w in words) {
        val l = out.lastOrNull()
        if (l == null || l.text.length + w.text.length >= max || w.start - l.end > 0.8 || l.text.last() in ".?!。？！") out += w
        else out[out.lastIndex] = Cue(l.start, w.end, l.text + sep + w.text)
    }
    return out
}

fun ts(s: Double, sep: String): String {
    val ms = (s * 1000).toLong()
    return "%02d:%02d:%02d%s%03d".format(Locale.US, ms / 3600000, ms / 60000 % 60, ms / 1000 % 60, sep, ms % 1000)
}
fun srt(c: List<Cue>) = c.mapIndexed { i, q -> "${i + 1}\n${ts(q.start, ",")} --> ${ts(q.end, ",")}\n${q.text}\n" }.joinToString("\n")
fun vtt(c: List<Cue>) = "WEBVTT\n\n" + c.joinToString("\n") { "${ts(it.start, ".")} --> ${ts(it.end, ".")}\n${it.text}\n" }
fun ass(c: List<Cue>, s: Style): String {
    val color = "&H00%02X%02X%02X".format(Color.blue(s.color), Color.green(s.color), Color.red(s.color))
    fun t(x: Double) = ts(x, ".").drop(1).dropLast(1)
    return """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, Bold, BorderStyle, Outline, Alignment, MarginV
Style: D,${s.font},${(s.size * 12.8f).toInt()},$color,${if (s.box) "&H60000000" else "&H00000000"},${if (s.bold) -1 else 0},${if (s.box) 3 else 1},${if (s.outline || s.box) 3 else 0},2,${(s.y * 7.2f).toInt()}

[Events]
Format: Layer, Start, End, Style, Text
""" + c.joinToString("\n") { "Dialogue: 0,${t(it.start)},${t(it.end)},D,${if (s.caps) it.text.uppercase() else it.text}" }
}

/** Dipakai untuk pratinjau dan render, jadi hasilnya sama. */
fun drawSub(text: String, s: Style, width: Int): Bitmap {
    val p = TextPaint(Paint.ANTI_ALIAS_FLAG)
    p.textSize = width * s.size / 100
    p.typeface = Typeface.create(s.font, if (s.bold) Typeface.BOLD else Typeface.NORMAL)
    val t = if (s.caps) text.uppercase() else text
    val pad = (p.textSize / 4).toInt()
    val w = (Layout.getDesiredWidth(t, p).toInt() + 1).coerceAtMost(width * 9 / 10)
    val l = StaticLayout.Builder.obtain(t, 0, t.length, p, w).setAlignment(Layout.Alignment.ALIGN_CENTER).build()
    val bmp = Bitmap.createBitmap(w + 2 * pad, l.height + 2 * pad, Bitmap.Config.ARGB_8888)
    Canvas(bmp).apply {
        if (s.box) drawColor(0xAA000000.toInt())
        translate(pad.toFloat(), pad.toFloat())
        if (s.outline) {
            p.style = Paint.Style.STROKE; p.strokeWidth = p.textSize * 0.12f; p.color = Color.BLACK
            l.draw(this)
        }
        p.style = Paint.Style.FILL; p.color = s.color
        l.draw(this)
    }
    return bmp
}

fun render(ctx: Context, uri: Uri, cues: List<Cue>, s: Style, out: File, done: (String?) -> Unit) {
    val overlay = object : BitmapOverlay() {
        var width = 720
        var last: String? = null
        var bmp = Bitmap.createBitmap(1, 1, Bitmap.Config.ARGB_8888)
        override fun configure(videoSize: Size) { super.configure(videoSize); width = videoSize.width; last = null }
        override fun getBitmap(presentationTimeUs: Long): Bitmap {
            val t = presentationTimeUs / 1e6
            val text = cues.firstOrNull { t >= it.start && t < it.end }?.text ?: ""
            if (text != last) {
                last = text
                bmp = if (text.isBlank()) Bitmap.createBitmap(1, 1, Bitmap.Config.ARGB_8888) else drawSub(text, s, width)
            }
            return bmp
        }
        override fun getOverlaySettings(presentationTimeUs: Long): OverlaySettings =
            OverlaySettings.Builder().setBackgroundFrameAnchor(0f, -1f + s.y / 50).setOverlayFrameAnchor(0f, -1f).build()
    }
    val item = EditedMediaItem.Builder(MediaItem.fromUri(uri))
        .setEffects(Effects(listOf(), listOf(OverlayEffect(ImmutableList.of<TextureOverlay>(overlay))))).build()
    out.delete()
    Transformer.Builder(ctx).setVideoMimeType(MimeTypes.VIDEO_H264).addListener(object : Transformer.Listener {
        override fun onCompleted(composition: Composition, exportResult: ExportResult) = done(null)
        override fun onError(composition: Composition, exportResult: ExportResult, exportException: ExportException) =
            done(exportException.message ?: "render error")
    }).build().start(item, out.path)
}
