#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "rabin_karp.h"

#define BASE 256ULL
#define MOD  1000000007ULL

static size_t brute_force(const unsigned char *t, size_t n,
                          const unsigned char *p, size_t m,
                          size_t *out, size_t cap) {
    if (m == 0 || m > n) return 0;
    size_t count = 0;
    for (size_t i = 0; i + m <= n; i++) {
        if (memcmp(t + i, p, m) == 0) {
            if (count < cap) out[count] = i;
            count++;
        }
    }
    return count;
}

static void check(const char *t, const char *p) {
    size_t n = strlen(t), m = strlen(p);
    size_t a[4096], b[4096];
    size_t ca = rabin_karp((const unsigned char *)t, n,
                           (const unsigned char *)p, m, BASE, MOD, a, 4096);
    size_t cb = brute_force((const unsigned char *)t, n,
                            (const unsigned char *)p, m, b, 4096);
    assert(ca == cb);
    for (size_t i = 0; i < ca && i < 4096; i++) assert(a[i] == b[i]);
}

int main(void) {
    check("abcabcabc", "abc");
    check("abcdef", "xyz");
    check("aaaa", "aa");
    check("hello", "hello");
    check("ab", "abc");
    check("abc", "");
    check("xaaax", "x");
    check("aaaaa", "aaa");

    const char *alphabets[] = {"ab", "abc", "abcdefghij"};
    srand(123);
    char text[64], pat[16];
    for (int iter = 0; iter < 2000; iter++) {
        const char *al = alphabets[rand() % 3];
        int al_len = (int)strlen(al);
        int n = rand() % 50;
        int m = rand() % 7;
        for (int i = 0; i < n; i++) text[i] = al[rand() % al_len];
        text[n] = '\0';
        for (int i = 0; i < m; i++) pat[i] = al[rand() % al_len];
        pat[m] = '\0';
        check(text, pat);
    }
    printf("Todos os testes de Rabin-Karp (C) passaram.\n");
    return 0;
}
