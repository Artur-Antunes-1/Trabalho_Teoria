"""Algoritmo de Rabin-Karp: posições de todas as ocorrências de um padrão em um texto.

Hash polinomial com rolling hash em O(1) por janela; na coincidência de hash,
verifica caractere a caractere para descartar colisões (spurious hits).
"""
from typing import List

BASE = 256
MOD = 1_000_000_007


def rabin_karp(text: str, pattern: str, base: int = BASE, mod: int = MOD) -> List[int]:
    """Retorna as posições iniciais (0-based) de todas as ocorrências de `pattern`."""
    n, m = len(text), len(pattern)
    if m == 0 or m > n:
        return []

    high = pow(base, m - 1, mod)          # base^(m-1) mod mod
    hp = 0                                # hash do padrão
    ht = 0                                # hash da janela atual do texto
    for k in range(m):
        hp = (hp * base + ord(pattern[k])) % mod
        ht = (ht * base + ord(text[k])) % mod

    occurrences: List[int] = []
    for i in range(n - m + 1):
        if hp == ht and text[i:i + m] == pattern:   # hash bate -> verifica
            occurrences.append(i)
        if i < n - m:                                # rola para a próxima janela
            ht = ((ht - ord(text[i]) * high) * base + ord(text[i + m])) % mod
    return occurrences
