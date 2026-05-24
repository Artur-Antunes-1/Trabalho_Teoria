# Compila os testes e o benchmark em C com gcc (MSYS2/UCRT).
$ErrorActionPreference = "Stop"
$here = $PSScriptRoot
$flags = @("-O2", "-Wall", "-Wextra", "-std=c11")
gcc @flags -o "$here\test_rk.exe"   "$here\rabin_karp.c" "$here\test_rabin_karp.c"
gcc @flags -o "$here\benchmark.exe" "$here\rabin_karp.c" "$here\benchmark.c"
Write-Host "Build C concluido: test_rk.exe e benchmark.exe"
