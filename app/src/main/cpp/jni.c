#include <jni.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "tinyasr.h"
#include "tinylid.h"

typedef struct { char *p; size_t n; } Buf;
static void drain(tinyasr_file *f, Buf *b) {
    const char *j;
    while ((j = tinyasr_file_next(f))) {
        size_t l = strlen(j);
        b->p = realloc(b->p, b->n + l + 1);
        memcpy(b->p + b->n, j, l);
        b->n += l;
        b->p[b->n++] = '\n';
    }
}
#define STR(s) (*e)->GetStringUTFChars(e, s, 0)
JNIEXPORT jbyteArray JNICALL Java_com_lunarjjo_lunarvoice_Asr_run(JNIEnv *e, jobject o, jstring jm, jstring jv, jstring jl, jstring ja) {
    const char *m = STR(jm), *v = STR(jv), *l = STR(jl), *a = STR(ja);
    char err[512] = "Gagal membuka model atau audio";
    tinyasr_models *mod = tinyasr_load_file(m, v, err, sizeof err);
    tinyasr_set_threads(mod, 2);
    tinyasr_file *f = tinyasr_file_new(mod, l, 0, err, sizeof err);
    FILE *in = fopen(a, "rb");
    Buf b = {0};
    jbyteArray r = NULL;
    if (f && in) {
        float pcm[4096];
        size_t n;
        while ((n = fread(pcm, sizeof(float), 4096, in))) { tinyasr_file_push(f, pcm, n); drain(f, &b); }
        tinyasr_file_finish(f);
        drain(f, &b);
        r = (*e)->NewByteArray(e, b.n);
        (*e)->SetByteArrayRegion(e, r, 0, b.n, (const jbyte *)b.p);
    } else (*e)->ThrowNew(e, (*e)->FindClass(e, "java/lang/RuntimeException"), err);
    if (in) fclose(in);
    tinyasr_file_free(f);
    tinyasr_free(mod);
    free(b.p);
    (*e)->ReleaseStringUTFChars(e, jm, m); (*e)->ReleaseStringUTFChars(e, jv, v);
    (*e)->ReleaseStringUTFChars(e, jl, l); (*e)->ReleaseStringUTFChars(e, ja, a);
    return r;
}

static unsigned char *slurp(const char *path, size_t *len) {
    FILE *f = fopen(path, "rb");
    if (!f) return NULL;
    if (fseek(f, 0, SEEK_END) != 0) { fclose(f); return NULL; }
    long n = ftell(f);
    if (n <= 0) { fclose(f); return NULL; }
    if (fseek(f, 0, SEEK_SET) != 0) { fclose(f); return NULL; }
    unsigned char *buf = malloc((size_t)n);
    if (buf && fread(buf, 1, (size_t)n, f) != (size_t)n) { free(buf); buf = NULL; }
    fclose(f);
    if (buf) *len = (size_t)n;
    return buf;
}

/* Spoken language detection with tinylid. Returns "<code>|<probability>" or NULL. */
JNIEXPORT jstring JNICALL Java_com_lunarjjo_lunarvoice_Asr_detect(JNIEnv *e, jobject o, jstring jl, jstring jv, jstring jc, jstring ja) {
    (void)o;
    const char *lp = STR(jl), *vp = STR(jv), *cp = STR(jc), *ap = STR(ja);
    size_t lm = 0, vm = 0;
    unsigned char *lm_buf = slurp(lp, &lm);
    unsigned char *vm_buf = slurp(vp, &vm);
    jstring result = NULL;
    if (lm_buf && vm_buf) {
        TinylidModel *m = tinylid_load(lm_buf, lm);
        if (m) {
            tinylid_set_vad(m, vm_buf, vm);
            FILE *in = fopen(ap, "rb");
            float *pcm = NULL;
            size_t n = 0;
            if (in) {
                size_t cap = 16000 * 90;
                pcm = malloc(cap * sizeof(float));
                if (pcm) n = fread(pcm, sizeof(float), cap, in);
                fclose(in);
            }
            if (pcm && n > 0) {
                char lang[32];
                float p = 0;
                if (tinylid_detect(m, pcm, n, cp, lang, sizeof lang, &p) == 1) {
                    char out[96];
                    snprintf(out, sizeof out, "%s|%.4f", lang, (double)p);
                    result = (*e)->NewStringUTF(e, out);
                }
            }
            free(pcm);
            tinylid_free(m);
        }
    }
    free(lm_buf);
    free(vm_buf);
    (*e)->ReleaseStringUTFChars(e, jl, lp); (*e)->ReleaseStringUTFChars(e, jv, vp);
    (*e)->ReleaseStringUTFChars(e, jc, cp); (*e)->ReleaseStringUTFChars(e, ja, ap);
    return result;
}
