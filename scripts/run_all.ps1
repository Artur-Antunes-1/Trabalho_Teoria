# Pipeline completo: gera entradas -> compila C -> roda benchmarks -> agrega -> plota -> tabelas.
# Usa caminhos relativos nos argumentos do benchmark.exe (caminhos absolutos com
# acentos sao corrompidos ao chegar no programa C).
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
New-Item -ItemType Directory -Force -Path "data\results" | Out-Null
& ".\src\c\benchmark.exe" "data/inputs/manifest.csv" "data/inputs" "data/results/raw_c.csv" $rounds $warmup
if ($LASTEXITCODE -ne 0) { throw "benchmark C falhou (exit $LASTEXITCODE)" }

Write-Host "== 4/6 Benchmark Python =="
python src/python/benchmark.py

Write-Host "== 5/6 Agregando =="
python scripts/aggregate.py | Out-Null

Write-Host "== 6/6 Graficos e tabelas =="
python scripts/plot_results.py | Out-Null
python scripts/make_tables.py | Out-Null

Write-Host "Pipeline concluido. Veja data/results/ e figures/."
