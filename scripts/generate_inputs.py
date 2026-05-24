"""Gera entradas determinísticas (melhor/medio/pior x tamanhos) e um manifest.csv.

Saída: data/inputs/<caso>_<n>.txt (texto), <caso>_<n>.pat (padrão),
       data/inputs/manifest.csv (case,n,m).
"""
import csv
import random
import string
import sys
from pathlib import Path

_root = Path(__file__).resolve()
while not (_root / "config.py").exists() and _root != _root.parent:
    _root = _root.parent
sys.path.insert(0, str(_root))
import config


def gen_melhor(n, rng):
    """Hash nunca coincide: texto 'a...', padrao 'b...' -> 0 verificacoes."""
    return "a" * n, "b" * config.pattern_len(n)


def gen_pior(n, rng):
    """Toda janela coincide: texto 'a...', padrao 'a...' -> O(n*m) verificacoes."""
    return "a" * n, "a" * config.pattern_len(n)


def gen_medio(n, rng):
    """Texto aleatorio; padrao = fatia aleatoria do texto (1 ocorrencia real)."""
    text = "".join(rng.choice(string.ascii_lowercase) for _ in range(n))
    m = config.pattern_len(n)
    start = rng.randint(0, n - m) if n > m else 0
    return text, text[start:start + m]


GENERATORS = {"melhor": gen_melhor, "medio": gen_medio, "pior": gen_pior}


def main():
    config.INPUTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(config.INPUTS_DIR / "manifest.csv", "w", newline="", encoding="utf-8") as mf:
        w = csv.writer(mf)
        w.writerow(["case", "n", "m"])
        for case in config.CASES:
            for n in config.SIZES:
                rng = random.Random(config.SEED + n)   # determinístico por tamanho
                text, pattern = GENERATORS[case](n, rng)
                (config.INPUTS_DIR / f"{case}_{n}.txt").write_text(text, encoding="ascii")
                (config.INPUTS_DIR / f"{case}_{n}.pat").write_text(pattern, encoding="ascii")
                w.writerow([case, n, len(pattern)])
                print(f"  gerado {case} n={n} m={len(pattern)}")
    print("Entradas e manifest em", config.INPUTS_DIR)


if __name__ == "__main__":
    main()
