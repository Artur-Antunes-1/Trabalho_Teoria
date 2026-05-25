![Rabin-Karp — Teoria da Computação](assets/b3-github-social-preview.png)

# Rabin-Karp — Implementação e Análise de Complexidade

Trabalho de **Teoria da Computação** (Prof. Daniel Bezerra): implementação do algoritmo de
Rabin-Karp em **C** e **Python**, com benchmark rigoroso e análise de complexidade de tempo.

## Estrutura

- `src/c/`, `src/python/` — implementações + testes + benchmarks de cada linguagem.
- `scripts/` — geração de entradas, agregação, gráficos, tabelas e orquestrador.
- `config.py` — parâmetros centrais (tamanhos, base/módulo do hash, rodadas, seed).
- `data/results/` — CSVs de tempo e estatísticas. `figures/` — gráficos.
- `report/relatorio.md` — relatório. `slides/index.html` — apresentação (reveal.js).
- `docs/superpowers/` — documento de design e plano de implementação.

## Pré-requisitos

- Python 3.12 (`pip install matplotlib`; numpy e pandas já costumam vir instalados).
- gcc (MSYS2/UCRT) no PATH.

## Como rodar

Pipeline completo (gera entradas, compila C, mede, agrega, plota e monta tabelas):

```powershell
./scripts/run_all.ps1
```

Saídas: `data/results/*.csv`, `data/results/tabelas.md` e `figures/*.png`.

## Testes

```powershell
# Python
cd src/python ; python -m unittest test_rabin_karp -v ; cd ../..
cd scripts ; python -m unittest test_generate_inputs -v ; cd ..
# C
./src/c/build.ps1 ; ./src/c/test_rk.exe
```

## Relatório e slides

- Relatório: `report/relatorio.md` (abrir/renderizar; `report/style.css` para impressão em PDF).
- Slides: abrir `slides/index.html` no navegador (requer internet para o reveal.js via CDN).

## Resultados (resumo)

- Melhor e médio: **Θ(n+m)** (lineares e quase coincidentes — força do algoritmo).
- Pior caso (m=n/2): **Θ(n·m) = Θ(n²)**.
- C é ~15–20× mais rápido que Python nos casos lineares; a vantagem cai no pior caso.

## Equipe

Artur Antunes · Ricardo Machado · Victor Tien
