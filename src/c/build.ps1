# Compila os testes e o benchmark em C com gcc (MSYS2/UCRT).
# Usa caminhos RELATIVOS (entra no diretorio): caminhos absolutos com acentos
# (ex.: "Area de Trabalho") sao corrompidos ao serem passados ao ld.exe.
$ErrorActionPreference = "Stop"
Push-Location $PSScriptRoot
try {
    $flags = @("-O2", "-Wall", "-Wextra", "-std=c11")
    gcc @flags -o "test_rk.exe" "rabin_karp.c" "test_rabin_karp.c"
    if ($LASTEXITCODE -ne 0) { throw "falha ao compilar test_rk.exe" }
    gcc @flags -o "benchmark.exe" "rabin_karp.c" "benchmark.c"
    if ($LASTEXITCODE -ne 0) { throw "falha ao compilar benchmark.exe" }
    Write-Host "Build C concluido: test_rk.exe e benchmark.exe"
}
finally {
    Pop-Location
}
