#ifndef RABIN_KARP_H
#define RABIN_KARP_H

#include <stddef.h>

/* Busca todas as ocorrencias de `pattern` (tam. m) em `text` (tam. n).
 * Grava as posicoes iniciais (0-based) em `out` (capacidade `out_cap`);
 * se houver mais ocorrencias que `out_cap`, grava apenas as primeiras.
 * Retorna o numero TOTAL de ocorrencias encontradas. */
size_t rabin_karp(const unsigned char *text, size_t n,
                  const unsigned char *pattern, size_t m,
                  unsigned long long base, unsigned long long mod,
                  size_t *out, size_t out_cap);

#endif /* RABIN_KARP_H */
