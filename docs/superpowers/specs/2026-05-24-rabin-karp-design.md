# Design — Rabin-Karp: Implementação e Análise de Complexidade

**Disciplina:** Teoria da Computação · **Professor:** Daniel Bezerra
**Algoritmo sorteado:** Rabin-Karp (busca de padrão em texto)
**Linguagens:** C (gcc/MSYS2-UCRT) e Python 3.12
**Data:** 2026-05-24

---

## 1. Objetivo

Implementar o algoritmo de Rabin-Karp em duas linguagens distintas, medir seu tempo de
execução com rigor estatístico e demonstrar empiricamente que os tempos medidos aderem à
complexidade teórica esperada. Entregáveis: código (C + Python), gerador de entradas, harness
de benchmark, gráficos (medido × teórico), relatório (Markdown) e slides (reveal.js), tudo
pronto para publicação no GitHub.

## 2. Decisões já tomadas

| Decisão | Escolha | Motivo |
|---|---|---|
| Linguagens | C e Python | Distintas (compilada/baixo nível × interpretada/alto nível) |
| Relação `m`×`n` | `m = ⌊n/2⌋` | Faz o pior caso aparecer como curva **quadrática** Θ(n²) |
| Perfil de tamanhos | "Menor/rápido": `n ∈ {1000, 2000, 4000, 8000, 16000}` | Coleta em segundos; configurável |
| Formato do relatório | Markdown (+ CSS para HTML imprimível → PDF) | Sem pandoc/LaTeX na máquina; versionável |
| Formato dos slides | reveal.js (HTML, CDN) | Leve, exporta PDF pela impressão do navegador |
| Tiers nomeados | pequena=1k, média=4k, grande=16k | Subconjunto da lista para as tabelas |

## 3. O algoritmo de Rabin-Karp

**Problema:** dado um texto `T` (tamanho `n`) e um padrão `P` (tamanho `m`), encontrar todas as
posições `i` onde `P` ocorre em `T`.

**Ideia:** em vez de comparar `P` com cada janela de `T` caractere a caractere (força bruta
O(nm)), compara-se um **hash** do padrão com o hash de cada janela. O hash de janelas
consecutivas é atualizado em O(1) com um *rolling hash* (hash polinomial). Só quando os hashes
coincidem é feita a verificação caractere a caractere (para descartar colisões / *spurious hits*).

**Hash polinomial (rolling hash):**
- Base `B = 256`, módulo primo `Q = 1_000_000_007`.
- `hash(T[i..i+m-1]) = (Σ_{k=0}^{m-1} T[i+k] · B^{m-1-k}) mod Q`
- Rolagem: `h' = ((h − T[i]·B^{m-1})·B + T[i+m]) mod Q`
- Aritmética em `uint64_t` (C) e com `% Q` a cada passo (Python) para evitar overflow / bigint.

**Pseudocódigo:**
```
RABIN-KARP(T, P, B, Q):
    n ← |T|; m ← |P|
    se m > n: retorne ∅
    high ← B^{m-1} mod Q
    hp ← hash(P); ht ← hash(T[0..m-1])
    ocorrencias ← []
    para i de 0 até n-m:
        se hp == ht:                      # hash bate
            se T[i..i+m-1] == P:          # verificação (descarta colisão)
                ocorrencias.add(i)
        se i < n-m:                       # rola para a próxima janela
            ht ← ((ht − T[i]·high)·B + T[i+m]) mod Q
    retorne ocorrencias
```

## 4. Análise de complexidade

Seja `v` o número de verificações disparadas (janelas cujo hash coincide com o do padrão).

| Caso | Custo | Complexidade |
|---|---|---|
| Pré-processamento | hash de `P` e `T[0..m-1]`, potência | Θ(m) |
| Laço principal (rolagem) | `n−m+1` iterações × O(1) | Θ(n) |
| Verificações | `v` verificações × O(m) | O(v·m) |

- **Melhor caso — Θ(n + m):** nenhum hash coincide (`v = 0`). Ex.: `T = "aaaa…"`, `P = "bbbb…"`.
- **Caso médio — Θ(n + m):** entrada aleatória; nº esperado de colisões ≈ `(n−m+1)/Q ≈ 0`.
  *(Propriedade notável: em Rabin-Karp o caso médio coincide assintoticamente com o melhor caso
  — esse é justamente o ponto forte do algoritmo. Será destacado como resultado.)*
- **Pior caso — Θ(n·m):** toda janela coincide e exige verificação completa (`v = n−m+1`).
  Ex.: `T = "aaaa…"`, `P = "aaaa…"` (conteúdo idêntico ⇒ hashes idênticos ⇒ verifica sempre).

**Com `m = n/2`:** melhor/médio → Θ(n); pior → Θ(n²/4) = **Θ(n²)**. As curvas teóricas plotadas
serão `c₁·n` (melhor/médio) e `c₂·n²` (pior), ajustadas por regressão (`numpy.polyfit`).

Notação: **O** (limite superior), **Ω** (limite inferior), **Θ** (limite justo) — derivadas e
discutidas no relatório para cada caso.

## 5. Arquitetura

```
ProjetoDisciplina/
├─ src/
│  ├─ c/
│  │  ├─ rabin_karp.h        # API da biblioteca
│  │  ├─ rabin_karp.c        # implementação RK (busca pura)
│  │  ├─ benchmark.c         # lê entradas, mede 30 rodadas, grava CSV
│  │  ├─ test_rabin_karp.c   # testes (RK × força bruta, casos de borda)
│  │  └─ build.ps1           # compila com gcc (sem make na máquina)
│  └─ python/
│     ├─ rabin_karp.py       # implementação RK
│     ├─ benchmark.py        # lê entradas, mede 30 rodadas, grava CSV
│     └─ test_rabin_karp.py  # testes (unittest)
├─ scripts/
│  ├─ generate_inputs.py     # gera entradas (melhor/médio/pior × tamanhos), seed fixa
│  ├─ aggregate.py           # consolida CSVs → estatísticas (média ± desvio)
│  ├─ plot_results.py        # gráficos: medido × teórico, comparação entre linguagens
│  └─ run_all.ps1            # orquestra: gen → build → roda C → roda Py → agrega → plota
├─ config.py                 # parâmetros centrais (tamanhos, B, Q, nº de rodadas, seed)
├─ data/
│  ├─ inputs/                # entradas geradas (gitignored; regeneráveis via seed)
│  └─ results/               # CSVs de tempo + estatísticas agregadas (versionados)
├─ figures/                  # gráficos PNG (versionados; usados no relatório)
├─ report/
│  ├─ relatorio.md           # relatório completo
│  └─ style.css              # estilo para render HTML → impressão em PDF
├─ slides/
│  └─ index.html             # apresentação reveal.js (CDN)
├─ README.md                 # visão geral, como rodar, link do GitHub
└─ docs/superpowers/specs/   # este documento
```

**Princípio:** cada módulo tem uma responsabilidade única e interface clara. A *lib* RK não sabe
nada sobre cronometragem; o *benchmark* não sabe gerar entradas; o *plotter* só lê CSV.

## 6. Componentes

### 6.1 `rabin_karp` (C e Python)
- **Faz:** dado `texto`, `padrão`, `B`, `Q`, retorna lista de índices de ocorrência.
- **Entrada/Saída:** strings/bytes → vetor de inteiros (posições).
- **Verificação:** na coincidência de hash, compara os `m` bytes (C: laço/`memcmp`; Python: fatia
  `texto[i:i+m] == padrao`). Mantém a complexidade Θ(m) por verificação, preservando a curva
  quadrática do pior caso.
- **Depende de:** nada (biblioteca pura, sem I/O).

### 6.2 `generate_inputs.py`
- **Faz:** para cada `(caso, n)` escreve `data/inputs/<caso>_<n>.txt` (texto) e `..._pat.txt`
  (padrão), de forma **determinística** (seed fixa em `config.py`).
  - **melhor:** texto = `'a'*n`; padrão = `'b'*(n/2)`.
  - **médio:** texto aleatório (alfabeto a–z) de tamanho `n`; padrão = uma fatia aleatória do
    próprio texto de tamanho `n/2` (garante 1 ocorrência real + cenário típico).
  - **pior:** texto = `'a'*n`; padrão = `'a'*(n/2)`.
- **Depende de:** `config.py`.

### 6.3 `benchmark.c` / `benchmark.py`
- **Faz:** lê uma entrada já gerada, carrega na memória, executa um *warm-up* (descartado), roda
  a busca **30 vezes** cronometrando **somente** a chamada RK, grava uma linha por rodada em CSV.
- **Cronômetro:** Python `time.perf_counter_ns()`; C relógio monotônico de alta resolução
  (`clock_gettime(CLOCK_MONOTONIC)` / `QueryPerformanceCounter`).
- **Saída CSV** (`data/results/raw_<lang>.csv`): `lang,case,n,m,run,occurrences,time_ns`.
- **Depende de:** entradas geradas; a lib RK.

### 6.4 `aggregate.py`
- **Faz:** lê os CSVs brutos, agrupa por `(lang, case, n)`, calcula **média, desvio-padrão,
  mínimo**; grava `data/results/stats.csv`.

### 6.5 `plot_results.py`
- **Faz:** a partir de `stats.csv` gera, em `figures/`:
  - por linguagem: tempo × `n` para os 3 casos + curva teórica sobreposta (regressão).
  - por caso: comparação C × Python (mesmo eixo).
  - versões em escala log-log quando útil.
  - eixo X = `n`, eixo Y = tempo; barras de erro = desvio-padrão.

### 6.6 `run_all.ps1`
- **Faz:** pipeline completo, idempotente: gerar entradas → compilar C → rodar benchmarks →
  agregar → plotar. Imprime um resumo ao final.

## 7. Protocolo experimental (rigor científico)

- **Ambiente (para o relatório):** CPU Intel Core Ultra 9 185H (16C/22T); 15,4 GB RAM; Windows 11
  Home 64-bit (build 26200); gcc 15.2.0 (`-O2`); Python 3.12.
- **Isolamento:** fechar apps em segundo plano; rodar com a máquina ociosa.
- **Entradas idênticas** entre linguagens: geradas uma vez por seed fixa, lidas pelos dois
  benchmarks → comparação justa.
- **30 rodadas** por `(lang, caso, n)`; *warm-up* descartado; mede só a busca (sem I/O).
- **Reporta** média ± desvio-padrão (e mínimo) — base para tabelas e barras de erro.

## 8. Estrutura do relatório (`report/relatorio.md`)

Mapeado aos critérios de avaliação (cada um peso 2,0):
1. Capa (equipe — *placeholders* para nomes —, disciplina, professor, data).
2. **Descrição do algoritmo:** problema, lógica, pseudocódigo, exemplo passo a passo do rolling hash. *(correção teórica)*
3. **Classificação assintótica:** O, Ω, Θ; derivação por caso; papel do hash e das colisões. *(análise de complexidade)*
4. **Análise de casos:** melhor, médio, pior — entrada que provoca cada um + justificativa formal.
5. **Aplicabilidade:** fingerprinting/detecção de plágio, busca de múltiplos padrões; limitações; comparação com KMP e Boyer-Moore.
6. **Metodologia:** ambiente, ferramentas, protocolo, geração de entradas, o que foi medido. *(metodologia)*
7. **Resultados:** tabelas (média ± desvio) + gráficos (medido × teórico, log-log) + speedup C/Python. *(experimentos e gráficos)*
8. **Discussão:** aderência à teoria, fatores constantes, overhead do interpretador, cache, anomalias.
9. **Reflexão P/NP** (ver §10).
10. Conclusão · Referências (CLRS) · Link do GitHub.

## 9. Estrutura dos slides (`slides/index.html`, ~12–14 telas)

Capa → problema → ideia do rolling hash (animação simples) → pseudocódigo → complexidade
(tabela O/Ω/Θ) → casos → metodologia → gráficos (1 por caso/linguagem) → comparação C×Python →
aderência teórica → reflexão P/NP → conclusão.

## 10. Reflexão final P/NP (conteúdo a cobrir, teoricamente correto)

- **Rabin-Karp ∈ P?** A versão de decisão ("`P` ocorre em `T`?") é resolvida em tempo polinomial
  (pior caso O(nm); com KMP, O(n+m)). Logo o problema de busca exata está em **P** (e portanto
  em NP, pois P ⊆ NP).
- **Existe versão NP?** A busca exata não tem versão "mais difícil" NP-completa, mas
  **generalizações são NP-difíceis:** casamento com *backreferences* em expressões regulares
  (NP-completo), casamento aproximado/com curingas em certos modelos.
- **Problemas semelhantes NP-completos:** **Shortest Common Superstring** (NP-difícil) e o
  **Subset Sum** (NP-completo) — este último, inclusive, faz parte da própria lista de algoritmos
  do trabalho, bom para contextualizar P × NP.

## 11. Plano de testes (TDD)

- **Python (`unittest`)** e **C (`assert`)**: comparar RK contra uma referência de força bruta em
  entradas aleatórias e casos de borda: padrão vazio, `m > n`, padrão = texto, múltiplas
  ocorrências, ocorrências **sobrepostas** (ex.: `"aaa"` em `"aaaaa"`), ocorrência no início/fim,
  alfabeto unário (pior caso). A implementação será guiada por esses testes (escrever teste →
  implementar → passar).

## 12. Como rodar (resumo)

```powershell
pip install matplotlib            # única dependência faltante
./scripts/run_all.ps1             # pipeline completo
# abre report/relatorio.md (render → PDF) e slides/index.html no navegador
```

## 13. Riscos e mitigações

| Risco | Mitigação |
|---|---|
| Python lento no pior caso (Θ(n²)) | Perfil "menor" (n ≤ 16k) + verificação via fatia (C-speed) |
| Precisão de timer no Windows | Relógio monotônico de alta resolução; 30 rodadas + warm-up |
| `make` ausente | `build.ps1` chama `gcc` diretamente |
| Variância de medição | Máquina ociosa; relatar desvio-padrão e mínimo |
| Colisões de hash mascararem casos | `Q` primo grande; conteúdo idêntico garante o pior caso determinístico |

## 14. Critérios de aceitação

- [ ] RK em C e Python passam em todos os testes (vs força bruta).
- [ ] `run_all.ps1` executa de ponta a ponta e gera CSVs + figuras.
- [ ] Gráficos mostram melhor/médio ≈ Θ(n) e pior ≈ Θ(n²), com curva teórica sobreposta aderente.
- [ ] Tabelas com média ± desvio-padrão para 3 casos × tamanhos × 2 linguagens.
- [ ] Relatório cobre todos os itens da rubrica; slides prontos para apresentar.
- [ ] Repositório limpo, com README e instruções reproduzíveis.

## 15. Fora de escopo (YAGNI)

- Variante de múltiplos padrões e Rabin-Karp 2D.
- Outras linguagens além de C e Python.
- Comparação com implementações de terceiros (usaremos só nossas implementações + força bruta de referência).
- GUI; automação de exportação de PDF (feita manualmente pelo navegador).
