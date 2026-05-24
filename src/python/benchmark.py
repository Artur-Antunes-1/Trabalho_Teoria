"""Mede a lib Rabin-Karp (Python): 30 rodadas por (caso, n), grava raw_python.csv."""
import csv
import sys
import time
from pathlib import Path

_root = Path(__file__).resolve()
while not (_root / "config.py").exists() and _root != _root.parent:
    _root = _root.parent
sys.path.insert(0, str(_root))
import config
sys.path.insert(0, str(Path(__file__).resolve().parent))  # para importar rabin_karp
from rabin_karp import rabin_karp


def main():
    config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = config.RESULTS_DIR / "raw_python.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["lang", "case", "n", "m", "run", "occurrences", "time_ns"])
        for case in config.CASES:
            for n in config.SIZES:
                text = (config.INPUTS_DIR / f"{case}_{n}.txt").read_text(encoding="ascii")
                pattern = (config.INPUTS_DIR / f"{case}_{n}.pat").read_text(encoding="ascii")
                m = len(pattern)
                for _ in range(config.WARMUP):           # aquecimento (descartado)
                    rabin_karp(text, pattern)
                for run in range(config.ROUNDS):
                    t0 = time.perf_counter_ns()
                    occ = rabin_karp(text, pattern)
                    t1 = time.perf_counter_ns()
                    w.writerow(["python", case, n, m, run, len(occ), t1 - t0])
                print(f"  python {case} n={n} ok")
    print("Resultados Python em", out_path)


if __name__ == "__main__":
    main()
