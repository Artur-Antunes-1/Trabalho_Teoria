#include "rabin_karp.h"

size_t rabin_karp(const unsigned char *text, size_t n,
                  const unsigned char *pattern, size_t m,
                  unsigned long long base, unsigned long long mod,
                  size_t *out, size_t out_cap) {
    if (m == 0 || m > n) return 0;

    unsigned long long high = 1;            /* base^(m-1) mod mod */
    for (size_t k = 0; k + 1 < m; k++)
        high = (high * base) % mod;

    unsigned long long hp = 0, ht = 0;      /* hash do padrao e da janela */
    for (size_t k = 0; k < m; k++) {
        hp = (hp * base + pattern[k]) % mod;
        ht = (ht * base + text[k]) % mod;
    }

    size_t count = 0;
    for (size_t i = 0; i + m <= n; i++) {
        if (hp == ht) {                     /* hash bate -> verifica */
            size_t j = 0;
            while (j < m && text[i + j] == pattern[j]) j++;
            if (j == m) {
                if (count < out_cap) out[count] = i;
                count++;
            }
        }
        if (i + m < n) {                    /* rola para a proxima janela */
            unsigned long long remove = (unsigned long long)text[i] * high % mod;
            ht = (ht + mod - remove) % mod;             /* +mod evita underflow */
            ht = (ht * base + text[i + m]) % mod;
        }
    }
    return count;
}
