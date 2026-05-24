"""Consolida raw_python.csv e raw_c.csv em stats.csv (média, desvio, mínimo)."""
import sys
from pathlib import Path

_root = Path(__file__).resolve()
while not (_root / "config.py").exists() and _root != _root.parent:
    _root = _root.parent
sys.path.insert(0, str(_root))
import config
import pandas as pd


def main():
    frames = []
    for name in ["raw_python.csv", "raw_c.csv"]:
        p = config.RESULTS_DIR / name
        if p.exists():
            frames.append(pd.read_csv(p))
    if not frames:
        print("Nenhum CSV bruto encontrado em", config.RESULTS_DIR)
        return
    df = pd.concat(frames, ignore_index=True)
    g = (df.groupby(["lang", "case", "n", "m"])["time_ns"]
           .agg(mean="mean", std="std", min="min", count="count")
           .reset_index()
           .sort_values(["lang", "case", "n"]))
    out = config.RESULTS_DIR / "stats.csv"
    g.to_csv(out, index=False)
    print("Estatisticas em", out)
    print(g.to_string(index=False))


if __name__ == "__main__":
    main()
