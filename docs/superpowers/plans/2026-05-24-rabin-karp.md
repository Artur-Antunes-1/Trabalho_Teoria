# Rabin-Karp — Plano de Implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implementar Rabin-Karp em C e Python, medir tempos (30 rodadas × 3 casos × 5 tamanhos × 2 linguagens) e demonstrar aderência à complexidade teórica, entregando código, gráficos, relatório (Markdown) e slides (reveal.js).

**Architecture:** Biblioteca RK pura (sem I/O) em cada linguagem; gerador de entradas determinístico (seed fixa) que serve arquivos idênticos aos dois benchmarks; benchmarks cronometram só a busca e gravam CSV; scripts Python agregam estatísticas e plotam medido × teórico. Orquestração via PowerShell.

**Tech Stack:** C (gcc 15.2/MSYS2-UCRT, `-O2`, QueryPerformanceCounter), Python 3.12 (`time.perf_counter_ns`, numpy, pandas, matplotlib), PowerShell, git.

> **Convenções:** todos os commits terminam com o trailer `Co-Authored-By: Claude Opus 4.7 (1M context) <noreply@anthropic.com>`. Comandos Python rodam a partir da **raiz do projeto** salvo indicação contrária. A raiz é `C:\Users\artur\Área de Trabalho\Artur Faculdade\Teoria\ProjetoDisciplina`.

---

## Estrutura de arquivos

| Arquivo | Responsabilidade |
|---|---|
| `config.py` | Parâmetros centrais (tamanhos, BASE, MOD, rodadas, seed) |
| `src/python/rabin_karp.py` | Biblioteca RK (Python) |
| `src/python/test_rabin_karp.py` | Testes da lib Python (vs força bruta) |
| `src/python/benchmark.py` | Mede a lib Python, grava `raw_python.csv` |
| `src/c/rabin_karp.h` / `.c` | Biblioteca RK (C) |
| `src/c/test_rabin_karp.c` | Testes da lib C (vs força bruta) |
| `src/c/benchmark.c` | Mede a lib C, grava `raw_c.csv` |
| `src/c/build.ps1` | Compila testes e benchmark com gcc |
| `scripts/generate_inputs.py` | Gera entradas + `manifest.csv` (seed fixa) |
| `scripts/aggregate.py` | `raw_*.csv` → `stats.csv` (média/desvio/mín) |
| `scripts/plot_results.py` | Gera gráficos PNG (medido × teórico, log-log) |
| `scripts/make_tables.py` | Emite tabelas Markdown a partir de `stats.csv` |
| `scripts/run_all.ps1` | Pipeline completo |
| `report/relatorio.md` + `style.css` | Relatório |
| `slides/index.html` | Slides reveal.js |
| `README.md` | Visão geral + como rodar |

---

## Task 1: Configuração central e scaffolding

**Files:**
- Create: `config.py`

- [ ] **Step 1: Criar `config.py`**

```python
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
```

- [ ] **Step 2: Verificar que importa e calcula corretamente**

Run: `python -c "import config; print(config.SIZES, config.pattern_len(16000), config.MOD)"`
Expected: `[1000, 2000, 4000, 8000, 16000] 8000 1000000007`

- [ ] **Step 3: Commit**

```bash
git add config.py
git commit -m "feat: config central do experimento Rabin-Karp"
```

---

## Task 2: Biblioteca Rabin-Karp em Python (TDD)

**Files:**
- Create: `src/python/rabin_karp.py`
- Test: `src/python/test_rabin_karp.py`

- [ ] **Step 1: Escrever os testes (falhando)**

Criar `src/python/test_rabin_karp.py`:

```python
"""Testes de Rabin-Karp (Python), comparando contra uma referência de força bruta."""
import random
import unittest

from rabin_karp import rabin_karp


def brute_force(text, pattern):
    n, m = len(text), len(pattern)
    if m == 0 or m > n:
        return []
    return [i for i in range(n - m + 1) if text[i:i + m] == pattern]


class TestRabinKarp(unittest.TestCase):
    def test_ocorrencias_simples(self):
        self.assertEqual(rabin_karp("abcabcabc", "abc"), [0, 3, 6])

    def test_sem_ocorrencia(self):
        self.assertEqual(rabin_karp("abcdef", "xyz"), [])

    def test_sobrepostas(self):
        self.assertEqual(rabin_karp("aaaa", "aa"), [0, 1, 2])

    def test_padrao_igual_texto(self):
        self.assertEqual(rabin_karp("hello", "hello"), [0])

    def test_padrao_maior_que_texto(self):
        self.assertEqual(rabin_karp("ab", "abc"), [])

    def test_padrao_vazio(self):
        self.assertEqual(rabin_karp("abc", ""), [])

    def test_inicio_e_fim(self):
        self.assertEqual(rabin_karp("xaaax", "x"), [0, 4])

    def test_alfabeto_unario(self):
        self.assertEqual(rabin_karp("aaaaa", "aaa"), [0, 1, 2])

    def test_vs_forca_bruta_aleatorio(self):
        rng = random.Random(123)
        for _ in range(500):
            alphabet = rng.choice(["ab", "abc", "abcdefghij"])
            n = rng.randint(0, 40)
            m = rng.randint(0, 6)
            text = "".join(rng.choice(alphabet) for _ in range(n))
            pattern = "".join(rng.choice(alphabet) for _ in range(m))
            self.assertEqual(
                rabin_karp(text, pattern), brute_force(text, pattern),
                msg=f"text={text!r} pattern={pattern!r}")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Rodar os testes e confirmar que falham**

Run (a partir de `src/python`): `cd "src/python"; python -m unittest test_rabin_karp -v`
Expected: FALHA com `ModuleNotFoundError: No module named 'rabin_karp'`

- [ ] **Step 3: Implementar a biblioteca**

Criar `src/python/rabin_karp.py`:

```python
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
```

- [ ] **Step 4: Rodar os testes e confirmar que passam**

Run (a partir de `src/python`): `python -m unittest test_rabin_karp -v`
Expected: `OK` (9 testes)

- [ ] **Step 5: Commit**

```bash
git add src/python/rabin_karp.py src/python/test_rabin_karp.py
git commit -m "feat(py): biblioteca Rabin-Karp + testes vs forca bruta"
```

---

## Task 3: Biblioteca Rabin-Karp em C (TDD)

**Files:**
- Create: `src/c/rabin_karp.h`, `src/c/rabin_karp.c`, `src/c/test_rabin_karp.c`, `src/c/build.ps1`

- [ ] **Step 1: Escrever o cabeçalho da API**

Criar `src/c/rabin_karp.h`:

```c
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
```

- [ ] **Step 2: Escrever os testes (falhando, pois falta a implementação)**

Criar `src/c/test_rabin_karp.c`:

```c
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
```

- [ ] **Step 3: Criar o script de build**

Criar `src/c/build.ps1`:

```powershell
# Compila os testes e o benchmark em C com gcc (MSYS2/UCRT).
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$flags = @("-O2", "-Wall", "-Wextra", "-std=c11")
gcc @flags -o "$here\test_rk.exe"   "$here\rabin_karp.c" "$here\test_rabin_karp.c"
gcc @flags -o "$here\benchmark.exe" "$here\rabin_karp.c" "$here\benchmark.c"
Write-Host "Build C concluido: test_rk.exe e benchmark.exe"
```

> Nota: este script também compila `benchmark.c` (Task 6). Até lá, compile apenas os testes manualmente no Step 4.

- [ ] **Step 4: Compilar os testes e confirmar que NÃO linkam (falta `rabin_karp.c`)**

Run (a partir de `src/c`): `gcc -O2 -Wall -Wextra -std=c11 -o test_rk.exe rabin_karp.c test_rabin_karp.c`
Expected: erro de compilação — `rabin_karp.c` ainda não existe (`No such file or directory`).

- [ ] **Step 5: Implementar a biblioteca**

Criar `src/c/rabin_karp.c`:

```c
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
```

- [ ] **Step 6: Compilar e rodar os testes**

Run (a partir de `src/c`):
```
gcc -O2 -Wall -Wextra -std=c11 -o test_rk.exe rabin_karp.c test_rabin_karp.c
./test_rk.exe
```
Expected: sem warnings; saída `Todos os testes de Rabin-Karp (C) passaram.`

- [ ] **Step 7: Commit**

```bash
git add src/c/rabin_karp.h src/c/rabin_karp.c src/c/test_rabin_karp.c src/c/build.ps1
git commit -m "feat(c): biblioteca Rabin-Karp + testes vs forca bruta"
```

---

## Task 4: Gerador de entradas determinístico

**Files:**
- Create: `scripts/generate_inputs.py`, `scripts/test_generate_inputs.py`

- [ ] **Step 1: Escrever os testes das funções geradoras (falhando)**

Criar `scripts/test_generate_inputs.py`:

```python
"""Testes das funcoes geradoras de entrada (invariantes dos casos)."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_inputs as gi


class TestGeradores(unittest.TestCase):
    def test_melhor_sem_ocorrencia(self):
        text, pat = gi.gen_melhor(1000, random.Random(0))
        self.assertEqual(len(text), 1000)
        self.assertEqual(len(pat), 500)
        self.assertNotIn(pat, text)            # padrao 'b...' nao aparece em 'a...'

    def test_pior_ocorre_em_zero(self):
        text, pat = gi.gen_pior(1000, random.Random(0))
        self.assertEqual(len(pat), 500)
        self.assertTrue(text.startswith(pat))  # 'a'*500 ocorre no inicio

    def test_medio_ocorre_ao_menos_uma_vez(self):
        text, pat = gi.gen_medio(1000, random.Random(0))
        self.assertEqual(len(text), 1000)
        self.assertEqual(len(pat), 500)
        self.assertIn(pat, text)               # padrao e' fatia do texto


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Rodar e confirmar falha**

Run (a partir de `scripts`): `python -m unittest test_generate_inputs -v`
Expected: FALHA com `ModuleNotFoundError: No module named 'generate_inputs'`

- [ ] **Step 3: Implementar o gerador**

Criar `scripts/generate_inputs.py`:

```python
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
    """Pior dos hashes nunca coincide: texto 'a...', padrao 'b...' -> 0 verificacoes."""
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
```

- [ ] **Step 4: Rodar os testes e confirmar que passam**

Run (a partir de `scripts`): `python -m unittest test_generate_inputs -v`
Expected: `OK` (3 testes)

- [ ] **Step 5: Gerar as entradas de verdade**

Run (a partir da raiz): `python scripts/generate_inputs.py`
Expected: 15 linhas `gerado ...`; arquivos em `data/inputs/` e `manifest.csv` criado.
Verificar: `python -c "import config,os; print(len(os.listdir(config.INPUTS_DIR)))"` → `31` (15 .txt + 15 .pat + manifest).

- [ ] **Step 6: Commit**

```bash
git add scripts/generate_inputs.py scripts/test_generate_inputs.py
git commit -m "feat: gerador deterministico de entradas + manifest"
```

---

## Task 5: Benchmark Python

**Files:**
- Create: `src/python/benchmark.py`

- [ ] **Step 1: Implementar o benchmark**

Criar `src/python/benchmark.py`:

```python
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
```

- [ ] **Step 2: Rodar e verificar o CSV**

Run (a partir da raiz): `python src/python/benchmark.py`
Expected: 15 linhas `python ... ok`; arquivo `data/results/raw_python.csv`.
Verificar: `python -c "import pandas as pd,config; d=pd.read_csv(config.RESULTS_DIR/'raw_python.csv'); print(d.shape, d.case.nunique(), d.n.nunique())"` → `(450, 7) 3 5`

- [ ] **Step 3: Commit**

```bash
git add src/python/benchmark.py
git commit -m "feat(py): benchmark da lib Rabin-Karp (30 rodadas, perf_counter_ns)"
```

---

## Task 6: Benchmark C

**Files:**
- Create: `src/c/benchmark.c`

- [ ] **Step 1: Implementar o benchmark**

Criar `src/c/benchmark.c`:

```c
/* Benchmark da lib Rabin-Karp (C): le o manifest, roda N rodadas por entrada,
 * cronometra so a busca com QueryPerformanceCounter, grava raw_c.csv.
 * Uso: benchmark <manifest.csv> <inputs_dir> <out.csv> <rounds> <warmup> */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <windows.h>
#include "rabin_karp.h"

#define BASE 256ULL          /* manter em sincronia com config.py */
#define MOD  1000000007ULL

static unsigned char *read_file(const char *path, size_t *len) {
    FILE *f = fopen(path, "rb");
    if (!f) { fprintf(stderr, "erro ao abrir %s\n", path); exit(1); }
    fseek(f, 0, SEEK_END);
    long sz = ftell(f);
    fseek(f, 0, SEEK_SET);
    unsigned char *buf = (unsigned char *)malloc((size_t)sz + 1);
    size_t rd = fread(buf, 1, (size_t)sz, f);
    buf[rd] = '\0';
    fclose(f);
    *len = rd;
    return buf;
}

int main(int argc, char **argv) {
    if (argc < 6) {
        fprintf(stderr, "uso: benchmark <manifest.csv> <inputs_dir> <out.csv> <rounds> <warmup>\n");
        return 1;
    }
    const char *manifest = argv[1];
    const char *inputs_dir = argv[2];
    const char *out_path = argv[3];
    int rounds = atoi(argv[4]);
    int warmup = atoi(argv[5]);

    LARGE_INTEGER freq;
    QueryPerformanceFrequency(&freq);

    FILE *mf = fopen(manifest, "r");
    if (!mf) { fprintf(stderr, "manifest nao encontrado: %s\n", manifest); return 1; }
    FILE *out = fopen(out_path, "w");
    if (!out) { fprintf(stderr, "nao foi possivel criar %s\n", out_path); return 1; }
    fprintf(out, "lang,case,n,m,run,occurrences,time_ns\n");

    char line[256];
    if (!fgets(line, sizeof line, mf)) { fclose(mf); fclose(out); return 1; } /* cabecalho */
    while (fgets(line, sizeof line, mf)) {
        char caso[64];
        long n, m;
        if (sscanf(line, "%63[^,],%ld,%ld", caso, &n, &m) != 3) continue;

        char txt_path[600], pat_path[600];
        snprintf(txt_path, sizeof txt_path, "%s/%s_%ld.txt", inputs_dir, caso, n);
        snprintf(pat_path, sizeof pat_path, "%s/%s_%ld.pat", inputs_dir, caso, n);
        size_t tn, pm;
        unsigned char *text = read_file(txt_path, &tn);
        unsigned char *pat = read_file(pat_path, &pm);

        size_t sink[1];
        for (int w = 0; w < warmup; w++)
            rabin_karp(text, tn, pat, pm, BASE, MOD, sink, 1);

        for (int run = 0; run < rounds; run++) {
            LARGE_INTEGER t0, t1;
            QueryPerformanceCounter(&t0);
            size_t occ = rabin_karp(text, tn, pat, pm, BASE, MOD, sink, 1);
            QueryPerformanceCounter(&t1);
            unsigned long long ns = (unsigned long long)(t1.QuadPart - t0.QuadPart)
                                    * 1000000000ULL / (unsigned long long)freq.QuadPart;
            fprintf(out, "c,%s,%ld,%ld,%d,%zu,%llu\n", caso, n, m, run, occ, ns);
        }
        free(text);
        free(pat);
        printf("  c %s n=%ld ok\n", caso, n);
    }
    fclose(mf);
    fclose(out);
    printf("Resultados C em %s\n", out_path);
    return 0;
}
```

- [ ] **Step 2: Compilar (testes + benchmark) com o build.ps1**

Run (a partir da raiz): `./src/c/build.ps1`
Expected: `Build C concluido: test_rk.exe e benchmark.exe` (sem warnings).

- [ ] **Step 3: Rodar o benchmark C**

Run (a partir da raiz):
```
./src/c/benchmark.exe data/inputs/manifest.csv data/inputs data/results/raw_c.csv 30 3
```
Expected: 15 linhas `c ... ok`; arquivo `data/results/raw_c.csv`.
Verificar: `python -c "import pandas as pd,config; d=pd.read_csv(config.RESULTS_DIR/'raw_c.csv'); print(d.shape, sorted(d.case.unique()))"` → `(450, 7) ['melhor', 'medio', 'pior']`

- [ ] **Step 4: Conferir que C e Python concordam no nº de ocorrências**

Run (a partir da raiz):
```
python -c "import pandas as pd,config; c=pd.read_csv(config.RESULTS_DIR/'raw_c.csv'); p=pd.read_csv(config.RESULTS_DIR/'raw_python.csv'); a=c.groupby(['case','n']).occurrences.first(); b=p.groupby(['case','n']).occurrences.first(); print('IGUAIS' if a.equals(b) else 'DIVERGEM'); print(a)"
```
Expected: `IGUAIS` (mesma contagem de ocorrências nas duas linguagens).

- [ ] **Step 5: Commit**

```bash
git add src/c/benchmark.c
git commit -m "feat(c): benchmark da lib Rabin-Karp (QueryPerformanceCounter, manifest)"
```

---

## Task 7: Agregação estatística

**Files:**
- Create: `scripts/aggregate.py`

- [ ] **Step 1: Implementar a agregação**

Criar `scripts/aggregate.py`:

```python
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
```

- [ ] **Step 2: Rodar e verificar**

Run (a partir da raiz): `python scripts/aggregate.py`
Expected: tabela impressa; `data/results/stats.csv` com 30 linhas (2 langs × 3 casos × 5 tamanhos).

- [ ] **Step 3: Commit**

```bash
git add scripts/aggregate.py
git commit -m "feat: agregacao estatistica (media/desvio/minimo) -> stats.csv"
```

---

## Task 8: Gráficos (medido × teórico)

**Files:**
- Create: `scripts/plot_results.py`

- [ ] **Step 1: Instalar matplotlib**

Run: `pip install matplotlib`
Expected: instala matplotlib + dependências (kiwisolver, pillow, etc.).
Verificar: `python -c "import matplotlib; print(matplotlib.__version__)"`

- [ ] **Step 2: Implementar o plotter**

Criar `scripts/plot_results.py`:

```python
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
    """Ajusta a classe teorica (Theta(n) ou Theta(n^2)) por minimos quadrados."""
    n = np.asarray(n, float)
    y = np.asarray(y, float)
    xs = np.linspace(n.min(), n.max(), 200)
    if case == "pior":
        a = np.sum(y) / np.sum(n ** 2)        # y = a*n^2
        return xs, a * xs ** 2, "Theta(n^2) teorico"
    a = np.sum(n * y) / np.sum(n ** 2)        # y = a*n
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
```

- [ ] **Step 3: Rodar e verificar as figuras**

Run (a partir da raiz): `python scripts/plot_results.py`
Expected: figuras em `figures/`: `c_casos.png`, `python_casos.png`, `c_loglog.png`, `python_loglog.png`, `comp_melhor.png`, `comp_medio.png`, `comp_pior.png` (7 PNGs).

- [ ] **Step 4: Commit**

```bash
git add scripts/plot_results.py
git commit -m "feat: graficos medido x teorico + log-log + comparacao C/Python"
```

---

## Task 9: Tabelas Markdown + orquestrador + execução completa

**Files:**
- Create: `scripts/make_tables.py`, `scripts/run_all.ps1`

- [ ] **Step 1: Implementar gerador de tabelas Markdown**

Criar `scripts/make_tables.py`:

```python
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
        c = r.get("c"); p = r.get("python")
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
```

- [ ] **Step 2: Implementar o orquestrador**

Criar `scripts/run_all.ps1`:

```powershell
# Pipeline completo: gera entradas -> compila C -> roda benchmarks -> agrega -> plota -> tabelas.
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
Set-Location $root

Write-Host "== 1/6 Gerando entradas =="
python scripts/generate_inputs.py

Write-Host "== 2/6 Compilando C =="
& "$root\src\c\build.ps1"

Write-Host "== 3/6 Benchmark C =="
$rounds = (python -c "import config; print(config.ROUNDS)").Trim()
$warmup = (python -c "import config; print(config.WARMUP)").Trim()
New-Item -ItemType Directory -Force -Path "$root\data\results" | Out-Null
& "$root\src\c\benchmark.exe" "$root\data\inputs\manifest.csv" "$root\data\inputs" "$root\data\results\raw_c.csv" $rounds $warmup

Write-Host "== 4/6 Benchmark Python =="
python src/python/benchmark.py

Write-Host "== 5/6 Agregando =="
python scripts/aggregate.py

Write-Host "== 6/6 Graficos e tabelas =="
python scripts/plot_results.py
python scripts/make_tables.py | Out-Null

Write-Host "Pipeline concluido. Veja data/results/ e figures/."
```

- [ ] **Step 3: Rodar o pipeline completo de ponta a ponta**

Run (a partir da raiz): `./scripts/run_all.ps1`
Expected: executa as 6 etapas sem erro; ao final existem `data/results/raw_c.csv`, `raw_python.csv`, `stats.csv`, `tabelas.md` e 7 PNGs em `figures/`.

- [ ] **Step 4: Inspecionar os resultados (sanidade da teoria)**

Run (a partir da raiz): `python scripts/make_tables.py`
Confirmar nos números: para **melhor** e **medio** o tempo cresce ~linearmente com n; para **pior** cresce ~quadraticamente (ao dobrar n, tempo ×~4). C deve ser bem mais rápido que Python (speedup > 1x, tipicamente dezenas a centenas de vezes).

- [ ] **Step 5: Commit (inclui resultados e figuras como evidência)**

```bash
git add scripts/make_tables.py scripts/run_all.ps1 data/results/ figures/
git commit -m "feat: orquestrador + tabelas; coleta de dados e figuras"
```

---

## Task 10: Relatório (Markdown + CSS imprimível)

**Files:**
- Create: `report/relatorio.md`, `report/style.css`

- [ ] **Step 1: Criar o CSS de impressão**

Criar `report/style.css`:

```css
body { font-family: Georgia, "Times New Roman", serif; max-width: 800px; margin: 2rem auto;
       line-height: 1.5; color: #1a1a1a; padding: 0 1rem; }
h1, h2, h3, h4 { font-family: Arial, Helvetica, sans-serif; line-height: 1.2; }
h1 { font-size: 1.9rem; border-bottom: 2px solid #333; padding-bottom: .3rem; }
h2 { font-size: 1.4rem; margin-top: 2rem; border-bottom: 1px solid #ccc; }
code, pre { font-family: "Consolas", "Courier New", monospace; }
pre { background: #f5f5f5; padding: .8rem; overflow-x: auto; border-radius: 4px; }
table { border-collapse: collapse; width: 100%; margin: 1rem 0; font-size: .9rem; }
th, td { border: 1px solid #bbb; padding: .35rem .6rem; text-align: center; }
th { background: #eee; }
img { max-width: 100%; display: block; margin: 1rem auto; }
@media print { body { max-width: none; } h2 { page-break-after: avoid; } }
```

- [ ] **Step 2: Gerar as tabelas para colar no relatório**

Run (a partir da raiz): `python scripts/make_tables.py`
Guarde a saída (também salva em `data/results/tabelas.md`) — ela será colada na seção de Resultados no próximo passo.

- [ ] **Step 3: Criar o relatório**

Criar `report/relatorio.md` com o conteúdo abaixo. **Onde indicado `<<COLAR ...>>`, cole o bloco correspondente da saída de `make_tables.py`** (Step 2) e escreva 1–2 frases citando os números observados.

```markdown
# Rabin-Karp: Implementação e Análise de Complexidade de Tempo

**Disciplina:** Teoria da Computação — **Professor:** Daniel Bezerra
**Equipe:** <<NOMES DA EQUIPE>>
**Repositório:** <<LINK DO GITHUB>>
**Data:** Junho/2026

## 1. Descrição do algoritmo

O **Rabin-Karp** resolve o problema de **busca de padrão em texto**: dado um texto `T` de
tamanho `n` e um padrão `P` de tamanho `m`, encontrar todas as posições onde `P` ocorre em `T`.

A ideia central é evitar comparar `P` com cada janela de `T` caractere a caractere (força bruta
O(n·m)). Em vez disso, calcula-se um **hash** numérico de `P` e o hash de cada janela de tamanho
`m` de `T`. Dois trechos iguais têm o mesmo hash; logo, só quando os hashes coincidem é feita a
verificação caractere a caractere — necessária porque hashes diferentes nunca colidem, mas hashes
iguais podem (raramente) corresponder a conteúdos diferentes (*colisão* / *spurious hit*).

O ganho vem do **rolling hash**: o hash de uma janela é obtido do hash da janela anterior em tempo
**O(1)**, removendo a contribuição do caractere que sai e somando a do que entra.

### Hash polinomial e rolagem

Com base `B = 256` e módulo primo `Q = 1 000 000 007`:

- `hash(T[i..i+m-1]) = (Σ T[i+k]·B^(m-1-k)) mod Q`
- Rolagem: `h' = ((h − T[i]·B^(m-1))·B + T[i+m]) mod Q`

### Pseudocódigo

```
RABIN-KARP(T, P, B, Q):
    n ← |T|; m ← |P|
    se m = 0 ou m > n: retorne ∅
    high ← B^(m-1) mod Q
    hp ← hash(P); ht ← hash(T[0..m-1])
    ocorrencias ← []
    para i de 0 até n-m:
        se hp = ht e T[i..i+m-1] = P:      # hash bate e verificação confirma
            ocorrencias.adiciona(i)
        se i < n-m:                        # rola para a próxima janela em O(1)
            ht ← ((ht − T[i]·high)·B + T[i+m]) mod Q
    retorne ocorrencias
```

## 2. Classificação assintótica

Seja `v` o número de janelas cujo hash coincide com o do padrão (verificações disparadas).

| Etapa | Custo |
|---|---|
| Pré-processamento (hashes iniciais e potência) | Θ(m) |
| Laço principal (rolagem O(1) por janela) | Θ(n) |
| Verificações | O(v·m) |

- **Big-O (limite superior):** `O(n·m)` — quando toda janela exige verificação completa.
- **Big-Ω (limite inferior):** `Ω(n)` — o laço sempre percorre as `n−m+1` janelas.
- **Big-Θ (limite justo):** depende do caso (Seção 3).

## 3. Análise de casos

| Caso | Entrada que o provoca | Verificações `v` | Complexidade |
|---|---|---|---|
| **Melhor** | `T="aaa…"`, `P="bbb…"` (hash nunca coincide) | 0 | **Θ(n + m)** |
| **Médio** | `T` aleatório, `P` típico | ~`(n−m+1)/Q` ≈ 0 | **Θ(n + m)** |
| **Pior** | `T="aaa…"`, `P="aaa…"` (toda janela coincide) | `n−m+1` | **Θ(n · m)** |

**Observação importante:** em Rabin-Karp o **caso médio coincide assintoticamente com o melhor
caso** (Θ(n+m)) — esse é justamente o ponto forte do algoritmo. A fraqueza está no pior caso,
quando colisões/repetições forçam Θ(n·m).

Para evidenciar essa diferença nos experimentos, fixamos `m = n/2`. Assim:
- melhor e médio → Θ(n) (curva **linear**);
- pior → Θ(n·m) = Θ(n²/4) = **Θ(n²)** (curva **quadrática**).

## 4. Discussão sobre aplicabilidade

**Onde é eficiente:** busca de **múltiplos padrões** simultaneamente (compara-se vários hashes),
**detecção de plágio/duplicatas** e *fingerprinting* de documentos (Rabin fingerprint), e
detecção de trechos repetidos em arquivos grandes. Em texto aleatório real, comporta-se como
Θ(n+m), tão bom quanto KMP na prática e mais simples de estender a múltiplos padrões.

**Limitações:** o pior caso é Θ(n·m) (pior que os Θ(n+m) garantidos de KMP/Boyer-Moore); a
correção e o desempenho dependem da escolha do primo `Q` e da base `B` (módulo pequeno aumenta
colisões). Para um único padrão em dados adversários, KMP é preferível.

## 5. Metodologia experimental

- **Hardware:** Intel Core Ultra 9 185H (16 núcleos físicos / 22 lógicos), 15,4 GB RAM.
- **SO:** Windows 11 Home Single Language 64-bit (build 26200).
- **Ferramentas:** gcc 15.2.0 (MSYS2/UCRT) com `-O2`; Python 3.12.
- **Precisão de tempo:** Python `time.perf_counter_ns()`; C `QueryPerformanceCounter`.
- **Protocolo:** entradas idênticas geradas com seed fixa e lidas pelas duas linguagens; mede-se
  **somente** a função de busca (sem I/O); 3 rodadas de aquecimento descartadas; **30 rodadas**
  cronometradas por (linguagem, caso, tamanho). Reporta-se média e desvio-padrão.
- **Tamanhos:** n ∈ {1000, 2000, 4000, 8000, 16000}, com m = n/2.
- **Isolamento:** medições com a máquina ociosa e programas em segundo plano fechados.

## 6. Resultados

### 6.1 Tabelas

<<COLAR AQUI as tabelas de tempos (C e Python) e a tabela de speedup geradas por make_tables.py>>

### 6.2 Gráficos — medido × teórico

![Rabin-Karp em C](../figures/c_casos.png)

![Rabin-Karp em Python](../figures/python_casos.png)

Os pontos são os tempos medidos (com barras de desvio-padrão); o tracejado é a curva teórica
ajustada (Θ(n) para melhor/médio, Θ(n²) para o pior). <<Comente em 1–2 frases a aderência
observada: os pontos seguem a curva teórica?>>

### 6.3 Escala log-log

![C — log-log](../figures/c_loglog.png)

![Python — log-log](../figures/python_loglog.png)

Em escala log-log a inclinação da reta corresponde ao expoente da complexidade: ~1 para
melhor/médio e ~2 para o pior caso. <<Comente as inclinações observadas.>>

### 6.4 Comparação entre linguagens

![Comparação — pior caso](../figures/comp_pior.png)

<<Comente o speedup C/Python observado na tabela de speedup — tipicamente C é dezenas a centenas
de vezes mais rápido, pelo overhead do interpretador Python.>>

## 7. Discussão

A aderência dos pontos às curvas teóricas confirma a análise: melhor/médio crescem linearmente e
o pior caso, quadraticamente. A diferença de constante entre C e Python decorre do overhead do
interpretador (Python executa o laço de rolagem em bytecode, enquanto o C compilado roda
instruções nativas). O caso médio praticamente coincide com o melhor caso, como previsto pela
teoria. <<Cite qualquer anomalia, p.ex. ruído nos tamanhos pequenos por limite de resolução do
relógio.>>

## 8. Reflexão final (classes de complexidade)

- **Rabin-Karp pertence à classe P?** Sim. A versão de decisão ("`P` ocorre em `T`?") é resolvida
  em tempo polinomial — pior caso O(n·m); com KMP, até O(n+m). Portanto a busca exata está em **P**
  (e, como P ⊆ NP, também em NP).
- **Existe uma versão NP?** A busca exata não tem uma versão "mais difícil" NP-completa, mas
  **generalizações são NP-difíceis**: casamento de expressões regulares com *backreferences* é
  NP-completo; certos modelos de casamento aproximado/com curingas também.
- **Problemas semelhantes NP-completos?** Sim: o **Shortest Common Superstring** (menor string que
  contém um conjunto de strings como subcadeias) é NP-difícil; e o **Subset Sum** — que aparece na
  própria lista de algoritmos deste trabalho — é NP-completo. Eles ilustram a fronteira entre os
  problemas de string tratáveis (como a busca exata, em P) e os intratáveis.

## 9. Conclusão

O Rabin-Karp confirma, empírica e teoricamente, complexidade Θ(n+m) nos casos melhor e médio e
Θ(n·m) no pior. A implementação em C e Python produz resultados idênticos (mesmas ocorrências) e
os tempos medidos aderem às curvas teóricas, validando a metodologia.

## 10. Referências

- CORMEN, T. H. et al. *Introduction to Algorithms* (CLRS), 3ª/4ª ed. — Cap. de String Matching.
- KARP, R. M.; RABIN, M. O. *Efficient randomized pattern-matching algorithms*. IBM J. Res. Dev., 1987.

## 11. Repositório

<<LINK DO GITHUB>>
```

- [ ] **Step 4: Renderizar para conferência (opcional) e validar links de figuras**

Run (a partir da raiz): `python -c "from pathlib import Path; import re; t=Path('report/relatorio.md').read_text(encoding='utf-8'); figs=re.findall(r'\\(\\.\\./figures/([^)]+)\\)', t); import config; missing=[f for f in figs if not (config.FIGURES_DIR/f).exists()]; print('FIGS OK' if not missing else 'FALTAM: '+str(missing))"`
Expected: `FIGS OK`

- [ ] **Step 5: Commit**

```bash
git add report/relatorio.md report/style.css
git commit -m "docs: relatorio completo (analise, metodologia, resultados, P/NP)"
```

---

## Task 11: Slides (reveal.js)

**Files:**
- Create: `slides/index.html`

- [ ] **Step 1: Criar os slides**

Criar `slides/index.html` (reveal.js via CDN; copie as figuras referenciadas com caminho relativo `../figures/`):

```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Rabin-Karp — Teoria da Computação</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5/dist/reveal.css">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/reveal.js@5/dist/theme/white.css">
  <style>
    .reveal h1 { font-size: 1.8em; } .reveal h2 { font-size: 1.3em; }
    .reveal section img { max-height: 460px; border: none; box-shadow: none; }
    .reveal pre code { font-size: .8em; } .small { font-size: .7em; color: #555; }
    table { font-size: .7em; }
  </style>
</head>
<body>
<div class="reveal"><div class="slides">

  <section>
    <h1>Rabin-Karp</h1>
    <h3>Busca de padrão em texto — análise de complexidade</h3>
    <p class="small">Teoria da Computação · Prof. Daniel Bezerra</p>
    <p class="small">Equipe: NOMES · Junho/2026</p>
  </section>

  <section>
    <h2>O problema</h2>
    <p>Encontrar todas as ocorrências de um padrão <code>P</code> (tam. m)
       em um texto <code>T</code> (tam. n).</p>
    <p>Força bruta compara janela a janela: <strong>O(n·m)</strong>.</p>
  </section>

  <section>
    <h2>A ideia: rolling hash</h2>
    <ul>
      <li>Compara <em>hashes</em> de P e de cada janela de T.</li>
      <li>Hash de janelas vizinhas atualizado em <strong>O(1)</strong>.</li>
      <li>Só verifica caractere a caractere quando o hash coincide (descarta colisões).</li>
    </ul>
    <p class="small">Hash polinomial: base B=256, módulo primo Q=10⁹+7.</p>
  </section>

  <section>
    <h2>Pseudocódigo</h2>
    <pre><code>high ← B^(m-1) mod Q
hp ← hash(P);  ht ← hash(T[0..m-1])
para i de 0 até n-m:
    se hp = ht e T[i..i+m-1] = P:
        registra ocorrência em i
    ht ← ((ht − T[i]·high)·B + T[i+m]) mod Q</code></pre>
  </section>

  <section>
    <h2>Complexidade</h2>
    <table>
      <tr><th>Caso</th><th>Entrada</th><th>Θ</th></tr>
      <tr><td>Melhor</td><td>T="aaa…", P="bbb…"</td><td>Θ(n+m)</td></tr>
      <tr><td>Médio</td><td>aleatória</td><td>Θ(n+m)</td></tr>
      <tr><td>Pior</td><td>T="aaa…", P="aaa…"</td><td>Θ(n·m)</td></tr>
    </table>
    <p class="small">Big-O: O(n·m) · Big-Ω: Ω(n). Caso médio ≈ melhor caso!</p>
  </section>

  <section>
    <h2>Metodologia</h2>
    <ul>
      <li>C (gcc -O2, QueryPerformanceCounter) × Python (perf_counter_ns).</li>
      <li>Entradas idênticas (seed fixa); mede só a busca.</li>
      <li>30 rodadas/caso/tamanho; n até 16k; m = n/2.</li>
    </ul>
  </section>

  <section>
    <h2>Resultados — C</h2>
    <img src="../figures/c_casos.png" alt="C medido x teorico">
  </section>

  <section>
    <h2>Resultados — Python</h2>
    <img src="../figures/python_casos.png" alt="Python medido x teorico">
  </section>

  <section>
    <h2>Escala log-log</h2>
    <img src="../figures/c_loglog.png" alt="C log-log">
    <p class="small">Inclinação ≈ 1 (linear) e ≈ 2 (quadrático).</p>
  </section>

  <section>
    <h2>C × Python — pior caso</h2>
    <img src="../figures/comp_pior.png" alt="Comparacao pior caso">
    <p class="small">C é ordens de grandeza mais rápido (overhead do interpretador).</p>
  </section>

  <section>
    <h2>Reflexão P/NP</h2>
    <ul>
      <li>Busca exata ∈ <strong>P</strong> (polinomial; KMP é O(n+m)).</li>
      <li>Generalizações NP-difíceis: regex com <em>backreferences</em>.</li>
      <li>Semelhantes NP-completos: Shortest Common Superstring, Subset Sum.</li>
    </ul>
  </section>

  <section>
    <h2>Conclusão</h2>
    <ul>
      <li>Medições aderem à teoria: Θ(n+m) melhor/médio, Θ(n²) pior (m=n/2).</li>
      <li>C e Python concordam nas ocorrências; diferem só na constante.</li>
    </ul>
    <p class="small">Obrigado! Repositório: LINK</p>
  </section>

</div></div>
<script src="https://cdn.jsdelivr.net/npm/reveal.js@5/dist/reveal.js"></script>
<script>Reveal.initialize({ hash: true });</script>
</body>
</html>
```

- [ ] **Step 2: Abrir no navegador para conferir**

Run (a partir da raiz): `start slides/index.html`
Expected: abre a apresentação; navegar com as setas; as imagens carregam de `../figures/`.

- [ ] **Step 3: Commit**

```bash
git add slides/index.html
git commit -m "docs: slides reveal.js da apresentacao"
```

---

## Task 12: README e finalização

**Files:**
- Create: `README.md`

- [ ] **Step 1: Criar o README**

Criar `README.md`:

```markdown
# Rabin-Karp — Implementação e Análise de Complexidade

Trabalho de **Teoria da Computação** (Prof. Daniel Bezerra): implementação do algoritmo de
Rabin-Karp em **C** e **Python**, com benchmark rigoroso e análise de complexidade de tempo.

## Estrutura

- `src/c/`, `src/python/` — implementações + testes + benchmarks.
- `scripts/` — geração de entradas, agregação, gráficos, tabelas, orquestrador.
- `data/results/` — CSVs de tempo e estatísticas. `figures/` — gráficos.
- `report/relatorio.md` — relatório. `slides/index.html` — apresentação.
- `docs/superpowers/` — design e plano de implementação.

## Como rodar

Pré-requisitos: Python 3.12, gcc (MSYS2/UCRT), `pip install matplotlib`.

```powershell
./scripts/run_all.ps1     # gera entradas, compila C, mede, agrega, plota
```

Testes:

```powershell
cd src/python; python -m unittest test_rabin_karp -v; cd ../..
cd src/c; ./build.ps1; ./test_rk.exe; cd ../..
```

Relatório: abrir `report/relatorio.md` (ou renderizar para PDF). Slides: abrir `slides/index.html`.

## Parâmetros

Editáveis em `config.py` (tamanhos, nº de rodadas, base/módulo do hash, seed).

## Equipe

NOMES DA EQUIPE.
```

- [ ] **Step 2: Verificação final — testes, pipeline e git limpo**

Run (a partir da raiz):
```
cd src/python; python -m unittest test_rabin_karp; cd ../..
cd scripts; python -m unittest test_generate_inputs; cd ..
./src/c/test_rk.exe
git status -s
```
Expected: todos os testes `OK`/passaram; `git status` mostra apenas `README.md` (e nada quebrado).

- [ ] **Step 3: Commit final**

```bash
git add README.md
git commit -m "docs: README com instrucoes de execucao"
```

---

## Self-Review (preenchido pelo autor do plano)

- **Cobertura da spec:** algoritmo+pseudocódigo (Task 2/3/10), O/Ω/Θ (Task 10 §2), casos
  melhor/médio/pior (Task 4 gera; Task 10 §3 analisa), aplicabilidade (§4), simulação com tamanhos
  (Task 5/6), gráficos com sobreposição teórica e log-log (Task 8), tabelas média±desvio (Task 9),
  metodologia/hardware (§5), reflexão P/NP (§8), GitHub link (README/§11). ✔
- **Sem placeholders de plano:** todo passo tem código/comando completo. Os marcadores
  `<<COLAR ...>>`/`<<NOMES>>` no relatório são inserções de dados de runtime (tabelas geradas por
  `make_tables.py`) e dos nomes da equipe — concretos e com fonte indicada, não TODOs de código.
- **Consistência de tipos/nomes:** assinatura `rabin_karp(text,n,pattern,m,base,mod,out,out_cap)`
  igual em `.h`, `.c`, testes e benchmark C; `rabin_karp(text,pattern,base,mod)` igual em lib/teste/
  benchmark Python; colunas CSV `lang,case,n,m,run,occurrences,time_ns` idênticas em C e Python e
  consumidas por `aggregate.py`; nomes de figuras gerados em Task 8 batem com os embutidos em
  Task 10/11.
```
