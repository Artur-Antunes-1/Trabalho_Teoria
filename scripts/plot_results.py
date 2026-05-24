"""Gera gráficos a partir de stats.csv: medido × teórico e comparação entre linguagens."""
import sys
from pathlib import Path

_root = Path(__file__).resolve()
while not (_root / "config.py").exists() and _root != _root.parent:
    _root = _root.parent
sys.path.insert(0, str(_root))
import config
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CASE_LABEL = {"melhor": "Melhor caso", "medio": "Caso medio", "pior": "Pior caso"}
CASE_COLOR = {"melhor": "#2ca02c", "medio": "#1f77b4", "pior": "#d62728"}


def theoretical(case, n, y):
    """Ajusta a classe teorica por minimos quadrados.

    Pior caso: T(n) = a*n + b*n^2 (varredura linear + verificacao quadratica),
    o modelo teorico real do Rabin-Karp com m = n/2 -> Theta(n^2) dominante.
    Demais casos: T(n) = a*n -> Theta(n).
    """
    n = np.asarray(n, float)
    y = np.asarray(y, float)
    xs = np.linspace(n.min(), n.max(), 200)
    if case == "pior":
        A = np.column_stack([n, n ** 2])              # modelo a*n + b*n^2
        (a, b), *_ = np.linalg.lstsq(A, y, rcond=None)
        return xs, a * xs + b * xs ** 2, "ajuste a*n + b*n^2 (Theta(n^2))"
    a = np.sum(n * y) / np.sum(n ** 2)                 # modelo a*n
    return xs, a * xs, "Theta(n) teorico"


def plot_por_linguagem(df, lang):
    sub = df[df.lang == lang]
    plt.figure(figsize=(8, 5))
    for case in config.CASES:
        d = sub[sub.case == case].sort_values("n")
        if d.empty:
            continue
        n = d.n.values
        y = d["mean"].values / 1e6            # ns -> ms
        err = d["std"].values / 1e6
        plt.errorbar(n, y, yerr=err, fmt="o", color=CASE_COLOR[case],
                     label=CASE_LABEL[case], capsize=3)
        xs, ym, _ = theoretical(case, n, d["mean"].values)
        plt.plot(xs, ym / 1e6, "--", color=CASE_COLOR[case], alpha=0.7)
    plt.xlabel("Tamanho da entrada n (caracteres)")
    plt.ylabel("Tempo (ms)")
    plt.title(f"Rabin-Karp em {lang.upper()} - medido (pontos) x teorico (tracejado)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    out = config.FIGURES_DIR / f"{lang}_casos.png"
    plt.savefig(out, dpi=130)
    plt.close()
    print("  figura", out)


def plot_loglog(df, lang):
    sub = df[df.lang == lang]
    plt.figure(figsize=(8, 5))
    for case in config.CASES:
        d = sub[sub.case == case].sort_values("n")
        if d.empty:
            continue
        plt.loglog(d.n.values, d["mean"].values / 1e6, "o-",
                   color=CASE_COLOR[case], label=CASE_LABEL[case])
    plt.xlabel("n (escala log)")
    plt.ylabel("Tempo ms (escala log)")
    plt.title(f"{lang.upper()} - log-log (inclinacao ~ expoente da complexidade)")
    plt.legend()
    plt.grid(True, which="both", alpha=0.3)
    plt.tight_layout()
    out = config.FIGURES_DIR / f"{lang}_loglog.png"
    plt.savefig(out, dpi=130)
    plt.close()
    print("  figura", out)


def plot_comparacao(df, case):
    plt.figure(figsize=(8, 5))
    for lang, marker in [("c", "s"), ("python", "o")]:
        d = df[(df.lang == lang) & (df.case == case)].sort_values("n")
        if d.empty:
            continue
        plt.errorbar(d.n.values, d["mean"].values / 1e6, yerr=d["std"].values / 1e6,
                     fmt=marker + "-", capsize=3, label=lang.upper())
    plt.xlabel("Tamanho da entrada n")
    plt.ylabel("Tempo (ms)")
    plt.title(f"C x Python - {CASE_LABEL[case]}")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    out = config.FIGURES_DIR / f"comp_{case}.png"
    plt.savefig(out, dpi=130)
    plt.close()
    print("  figura", out)


def main():
    config.FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(config.RESULTS_DIR / "stats.csv")
    for lang in sorted(df.lang.unique()):
        plot_por_linguagem(df, lang)
        plot_loglog(df, lang)
    for case in config.CASES:
        plot_comparacao(df, case)
    print("Figuras geradas em", config.FIGURES_DIR)


if __name__ == "__main__":
    main()
