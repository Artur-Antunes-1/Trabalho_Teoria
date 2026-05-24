/* Benchmark da lib Rabin-Karp (C): le o manifest, roda N rodadas por entrada,
 * cronometra so a busca com QueryPerformanceCounter, grava raw_c.csv.
 * Uso: benchmark <manifest.csv> <inputs_dir> <out.csv> <rounds> <warmup> */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <windows.h>
#include "rabin_karp.h"

#define BASE 256ULL          /* manter em sincronia com config.py */
#define MOD  1000000007ULL

static unsigned char *read_file(const char *path, size_t *len) {
    FILE *f = fopen(path, "rb");
    if (!f) { fprintf(stderr, "erro ao abrir %s\n", path); exit(1); }
    fseek(f, 0, SEEK_END);
    long sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    unsigned char *buf = (unsigned char *)malloc((size_t)sz + 1);
    size_t rd = fread(buf, 1, (size_t)sz, f);
    buf[rd] = '\0';
    fclose(f);
    *len = rd;
    return buf;
}

int main(int argc, char **argv) {
    if (argc < 6) {
        fprintf(stderr, "uso: benchmark <manifest.csv> <inputs_dir> <out.csv> <rounds> <warmup>\n");
        return 1;
    }
    const char *manifest = argv[1];
    const char *inputs_dir = argv[2];
    const char *out_path = argv[3];
    int rounds = atoi(argv[4]);
    int warmup = atoi(argv[5]);

    LARGE_INTEGER freq;
    QueryPerformanceFrequency(&freq);

    FILE *mf = fopen(manifest, "r");
    if (!mf) { fprintf(stderr, "manifest nao encontrado: %s\n", manifest); return 1; }
    FILE *out = fopen(out_path, "w");
    if (!out) { fprintf(stderr, "nao foi possivel criar %s\n", out_path); return 1; }
    fprintf(out, "lang,case,n,m,run,occurrences,time_ns\n");

    char line[256];
    if (!fgets(line, sizeof line, mf)) { fclose(mf); fclose(out); return 1; } /* cabecalho */
    while (fgets(line, sizeof line, mf)) {
        char caso[64];
        long n, m;
        if (sscanf(line, "%63[^,],%ld,%ld", caso, &n, &m) != 3) continue;

        char txt_path[600], pat_path[600];
        snprintf(txt_path, sizeof txt_path, "%s/%s_%ld.txt", inputs_dir, caso, n);
        snprintf(pat_path, sizeof pat_path, "%s/%s_%ld.pat", inputs_dir, caso, n);
        size_t tn, pm;
        unsigned char *text = read_file(txt_path, &tn);
        unsigned char *pat = read_file(pat_path, &pm);

        size_t sink[1];
        for (int w = 0; w < warmup; w++)
            rabin_karp(text, tn, pat, pm, BASE, MOD, sink, 1);

        for (int run = 0; run < rounds; run++) {
            LARGE_INTEGER t0, t1;
            QueryPerformanceCounter(&t0);
            size_t occ = rabin_karp(text, tn, pat, pm, BASE, MOD, sink, 1);
            QueryPerformanceCounter(&t1);
            unsigned long long ns = (unsigned long long)(t1.QuadPart - t0.QuadPart)
                                    * 1000000000ULL / (unsigned long long)freq.QuadPart;
            fprintf(out, "c,%s,%ld,%ld,%d,%zu,%llu\n", caso, n, m, run, occ, ns);
        }
        free(text);
        free(pat);
        printf("  c %s n=%ld ok\n", caso, n);
    }
    fclose(mf);
    fclose(out);
    printf("Resultados C em %s\n", out_path);
    return 0;
}
