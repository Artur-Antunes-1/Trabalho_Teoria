"""Parâmetros centrais do experimento Rabin-Karp.

Importado pelos scripts em scripts/ e por src/python/benchmark.py.
benchmark.c recebe os valores variáveis (rodadas/warmup) por linha de comando
e lê os tamanhos a partir de data/inputs/manifest.csv.
"""
from pathlib import Path

# --- Diretórios (derivados da localização deste arquivo = raiz do projeto) ---
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
INPUTS_DIR = DATA_DIR / "inputs"
RESULTS_DIR = DATA_DIR / "results"
FIGURES_DIR = ROOT / "figures"

# --- Hash polinomial (mesmos valores usados em C, ver src/c/benchmark.c) ---
BASE = 256
MOD = 1_000_000_007

# --- Parâmetros do experimento ---
SIZES = [1000, 2000, 4000, 8000, 16000]   # valores de n (tamanho do texto)
CASES = ["melhor", "medio", "pior"]
ROUNDS = 30      # rodadas cronometradas por célula
WARMUP = 3       # rodadas de aquecimento (descartadas)
SEED = 42        # semente base para geração determinística

# Tiers nomeados (subconjunto de SIZES) para as tabelas do relatório
TIERS = {"pequena": 1000, "media": 4000, "grande": 16000}


def pattern_len(n: int) -> int:
    """Tamanho do padrão em função de n (m = n // 2)."""
    return n // 2
