"""Emite tabelas Markdown a partir de stats.csv (para colar no relatorio)."""
import sys
from pathlib import Path

_root = Path(__file__).resolve()
while not (_root / "config.py").exists() and _root != _root.parent:
    _root = _root.parent
sys.path.insert(0, str(_root))
import config
import pandas as pd


def tabela_tempos(df, lang):
    sub = df[df.lang == lang]
    linhas = [f"#### Tempos — {lang.upper()} (ms, média ± desvio, {config.ROUNDS} rodadas)", ""]
    header = "| Caso | " + " | ".join(f"n={n}" for n in config.SIZES) + " |"
    sep = "|---" * (len(config.SIZES) + 1) + "|"
    linhas += [header, sep]
    for case in config.CASES:
        cells = []
        for n in config.SIZES:
            row = sub[(sub.case == case) & (sub.n == n)]
            if row.empty:
                cells.append("-")
            else:
                mean = row["mean"].iloc[0] / 1e6
                sd = row["std"].iloc[0] / 1e6
                cells.append(f"{mean:.3f} ± {sd:.3f}")
        linhas.append(f"| {case} | " + " | ".join(cells) + " |")
    return "\n".join(linhas)


def tabela_speedup(df):
    piv = df.pivot_table(index=["case", "n"], columns="lang", values="mean").reset_index()
    linhas = ["#### Speedup (Python / C) — quantas vezes C é mais rápido", "",
              "| Caso | n | C (ms) | Python (ms) | Python/C |", "|---|---|---|---|---|"]
    for _, r in piv.sort_values(["case", "n"]).iterrows():
        c = r.get("c")
        p = r.get("python")
        if pd.isna(c) or pd.isna(p):
            continue
        linhas.append(f"| {r['case']} | {int(r['n'])} | {c/1e6:.3f} | {p/1e6:.3f} | {p/c:.1f}x |")
    return "\n".join(linhas)


def main():
    df = pd.read_csv(config.RESULTS_DIR / "stats.csv")
    blocos = [tabela_tempos(df, "c"), "", tabela_tempos(df, "python"), "", tabela_speedup(df)]
    texto = "\n".join(blocos)
    out = config.RESULTS_DIR / "tabelas.md"
    out.write_text(texto, encoding="utf-8")
    print(texto)
    print("\n(tambem salvo em", out, ")")


if __name__ == "__main__":
    main()
