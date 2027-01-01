#include <jni.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "tinyasr.h"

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
