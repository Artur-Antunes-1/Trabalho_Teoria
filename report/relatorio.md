# Rabin-Karp: Implementação e Análise de Complexidade de Tempo

**Disciplina:** Teoria da Computação — **Professor:** Daniel Bezerra
**Equipe:** Artur Antunes · Ricardo Machado · Victor Tien
**Repositório:** https://github.com/Artur-Antunes-1/Trabalho_Teoria
**Data:** Junho/2026

---

## 1. Descrição do algoritmo

O **Rabin-Karp** resolve o problema de **busca de padrão em texto**: dado um texto `T` de
tamanho `n` e um padrão `P` de tamanho `m`, encontrar todas as posições onde `P` ocorre em `T`.

A ideia central é evitar comparar `P` com cada janela de `T` caractere a caractere (força bruta
O(n·m)). Em vez disso, calcula-se um **hash** numérico de `P` e o hash de cada janela de tamanho
`m` de `T`. Dois trechos iguais têm o mesmo hash; logo, só quando os hashes coincidem é feita a
verificação caractere a caractere — necessária porque hashes diferentes **nunca** correspondem a
conteúdos iguais, mas hashes iguais podem (raramente) corresponder a conteúdos diferentes
(*colisão* / *spurious hit*).

O ganho vem do **rolling hash**: o hash de uma janela é obtido do hash da janela anterior em
tempo **O(1)**, removendo a contribuição do caractere que sai e somando a do que entra.

### 1.1 Hash polinomial e rolagem

Com base `B = 256` e módulo primo `Q = 1 000 000 007`:

- `hash(T[i..i+m-1]) = (Σ_{k=0}^{m-1} T[i+k]·B^(m-1-k)) mod Q`
- Rolagem: `h' = ((h − T[i]·B^(m-1))·B + T[i+m]) mod Q`

O primo grande `Q` torna as colisões raras (probabilidade ≈ 1/Q por janela). A aritmética é feita
com módulo a cada passo para evitar estouro (em C, `unsigned long long`).

### 1.2 Pseudocódigo

```
RABIN-KARP(T, P, B, Q):
    n ← |T|; m ← |P|
    se m = 0 ou m > n: retorne ∅
    high ← B^(m-1) mod Q
    hp ← hash(P); ht ← hash(T[0..m-1])
    ocorrencias ← []
    para i de 0 até n-m:
        se hp = ht e T[i..i+m-1] = P:      # hash bate E verificação confirma
            ocorrencias.adiciona(i)
        se i < n-m:                        # rola para a próxima janela em O(1)
            ht ← ((ht − T[i]·high)·B + T[i+m]) mod Q
    retorne ocorrencias
```

### 1.3 Exemplo do rolling hash

Para `T = "abcd"`, `P = "bc"` (m=2, B=256): `hash("bc") = 98·256 + 99 = 25187`. A primeira janela
`"ab"` tem hash `97·256+98 = 24930` (≠, não verifica). Rola para `"bc"`: remove `'a'`, entra `'c'`
→ hash `25187` (=, verifica → ocorrência em i=1). Rola para `"cd"`: hash diferente. Resultado:
`[1]`.

## 2. Classificação assintótica (O, Ω, Θ)

Seja `v` o número de janelas cujo hash coincide com o do padrão (verificações disparadas).

| Etapa | Custo |
|---|---|
| Pré-processamento (hashes iniciais e potência `B^(m-1)`) | Θ(m) |
| Laço principal (rolagem O(1) por janela) | Θ(n) |
| Verificações | O(v·m) |

- **Big-O (limite superior):** `O(n·m)` — quando toda janela exige verificação completa.
- **Big-Ω (limite inferior):** `Ω(n)` — o laço sempre percorre as `n−m+1` janelas, mesmo sem
  nenhuma verificação.
- **Big-Θ (limite justo):** depende do caso (Seção 3): Θ(n+m) no melhor/médio, Θ(n·m) no pior.

## 3. Análise de casos

| Caso | Entrada que o provoca | Verificações `v` | Complexidade |
|---|---|---|---|
| **Melhor** | `T="aaa…"`, `P="bbb…"` (hash nunca coincide) | 0 | **Θ(n + m)** |
| **Médio** | `T` aleatório, `P` típico | ≈ `(n−m+1)/Q` ≈ 0 | **Θ(n + m)** |
| **Pior** | `T="aaa…"`, `P="aaa…"` (toda janela coincide) | `n−m+1` | **Θ(n · m)** |

**Observação importante:** em Rabin-Karp o **caso médio coincide assintoticamente com o melhor
caso** (ambos Θ(n+m)) — esse é justamente o ponto forte do algoritmo. A fraqueza está no pior
caso, quando colisões/repetições forçam a verificação em toda janela, levando a Θ(n·m).

Para evidenciar essa diferença nos experimentos, fixamos **`m = n/2`**. Assim:
- melhor e médio → Θ(n) (curva **linear**);
- pior → Θ(n·m) = Θ(n²/4) = **Θ(n²)** (curva **quadrática**).

## 4. Discussão sobre aplicabilidade

**Onde é eficiente:** busca de **múltiplos padrões** simultaneamente (basta comparar vários
hashes contra o da janela), **detecção de plágio/duplicatas** e *fingerprinting* de documentos
(Rabin fingerprint), e localização de trechos repetidos em arquivos grandes. Em texto real
(aleatório), comporta-se como Θ(n+m) — tão bom quanto KMP na prática e mais simples de estender a
múltiplos padrões.

**Limitações:** o pior caso é Θ(n·m), pior que os Θ(n+m) **garantidos** de KMP e Boyer-Moore; a
correção e o desempenho dependem da escolha do primo `Q` e da base `B` (módulo pequeno aumenta
colisões). Para um único padrão em dados adversários, KMP é preferível.

## 5. Metodologia experimental

- **Hardware:** Intel Core Ultra 9 185H (16 núcleos físicos / 22 lógicos), 15,4 GB RAM.
- **SO:** Windows 11 Home Single Language 64-bit (build 26200).
- **Ferramentas:** gcc 15.2.0 (MSYS2/UCRT) com `-O2`; Python 3.12.
- **Precisão de tempo:** Python `time.perf_counter_ns()`; C `QueryPerformanceCounter` (relógio
  monotônico de alta resolução, equivalente ao `chrono`/`nanoTime`).
- **Entradas idênticas** entre linguagens: geradas uma vez com *seed* fixa e lidas pelos dois
  programas → comparação justa.
- **Protocolo:** mede-se **somente** a função de busca (sem I/O); 3 rodadas de aquecimento
  descartadas; **30 rodadas** cronometradas por (linguagem, caso, tamanho). Reporta-se média e
  desvio-padrão.
- **Verificação justa:** as duas implementações delegam a comparação dos `m` bytes a um `memcmp`
  otimizado (em Python, via igualdade de fatias `T[i:i+m] == P`). Assim a diferença medida entre
  as linguagens reflete sobretudo o **overhead do interpretador** no laço de rolagem O(n), e não
  diferenças na verificação.
- **Tamanhos:** n ∈ {1000, 2000, 4000, 8000, 16000}, com m = n/2.
- **Isolamento:** medições com a máquina ociosa e programas em segundo plano fechados.

## 6. Resultados

### 6.1 Tabelas (média ± desvio-padrão, 30 rodadas)

#### Tempos — C (ms)

| Caso | n=1000 | n=2000 | n=4000 | n=8000 | n=16000 |
|---|---|---|---|---|---|
| melhor | 0.009 ± 0.000 | 0.022 ± 0.002 | 0.037 ± 0.000 | 0.075 ± 0.006 | 0.159 ± 0.046 |
| medio | 0.009 ± 0.001 | 0.019 ± 0.001 | 0.037 ± 0.001 | 0.074 ± 0.001 | 0.149 ± 0.008 |
| pior | 0.014 ± 0.010 | 0.044 ± 0.002 | 0.124 ± 0.002 | 0.422 ± 0.065 | 1.450 ± 0.083 |

#### Tempos — Python (ms)

| Caso | n=1000 | n=2000 | n=4000 | n=8000 | n=16000 |
|---|---|---|---|---|---|
| melhor | 0.157 ± 0.020 | 0.306 ± 0.052 | 0.625 ± 0.022 | 1.229 ± 0.061 | 2.602 ± 0.284 |
| medio | 0.162 ± 0.020 | 0.362 ± 0.092 | 0.614 ± 0.029 | 1.301 ± 0.259 | 2.622 ± 0.338 |
| pior | 0.233 ± 0.017 | 0.468 ± 0.008 | 1.046 ± 0.130 | 2.290 ± 0.216 | 5.633 ± 0.385 |

#### Speedup (quantas vezes C é mais rápido que Python)

| Caso | n=1000 | n=2000 | n=4000 | n=8000 | n=16000 |
|---|---|---|---|---|---|
| melhor | 17.2x | 13.9x | 17.1x | 16.4x | 16.4x |
| medio | 17.3x | 19.6x | 16.7x | 17.7x | 17.6x |
| pior | 16.1x | 10.7x | 8.4x | 5.4x | 3.9x |

### 6.2 Gráficos — medido × teórico

![Rabin-Karp em C](../figures/c_casos.png)

![Rabin-Karp em Python](../figures/python_casos.png)

Os pontos são os tempos medidos (com barras de desvio-padrão); o tracejado é a curva teórica
ajustada por mínimos quadrados (Θ(n) para melhor/médio; modelo `a·n + b·n²` para o pior caso). Em
**C**, o pior caso adere a uma parábola nítida: dobrando n de 4000→8000→16000, o tempo cresce
×3,4 / ×3,4 — próximo do ×4 esperado de Θ(n²). Melhor e médio são praticamente lineares e quase
coincidem (0,159 vs 0,149 ms em n=16000), confirmando a previsão "médio ≈ melhor".

### 6.3 Escala log-log

![C — log-log](../figures/c_loglog.png)

![Python — log-log](../figures/python_loglog.png)

Em escala log-log a inclinação da reta corresponde ao expoente da complexidade: ≈1 para
melhor/médio e ≈2 para o pior caso (em C, a reta do pior caso é visivelmente mais íngreme que as
demais).

### 6.4 Comparação entre linguagens

![Comparação — pior caso](../figures/comp_pior.png)

C é **~15–20× mais rápido** que Python nos casos melhor e médio (laço de rolagem em código nativo
vs bytecode interpretado). No pior caso, a vantagem **diminui** de 16× (n=1000) para 3,9×
(n=16000): como a verificação domina e ambas as linguagens usam `memcmp`, o tempo do C —
mais puramente quadrático — cresce mais rápido em termos relativos, aproximando-se do Python.

## 7. Discussão

A aderência dos pontos às curvas teóricas confirma a análise assintótica: melhor e médio crescem
linearmente e o pior caso, quadraticamente.

Um ponto sutil aparece no **pior caso do Python**: ele cresce ×~2,2 por duplicação de n — entre
linear (×2) e quadrático (×4). Isso ocorre porque o tempo do pior caso é a soma de **dois termos**:
um termo **linear** Θ(n) do laço de rolagem executado em bytecode interpretado (constante alta) e
um termo **quadrático** Θ(n²) da verificação via `memcmp` (constante baixa, em velocidade de C).
Nos tamanhos testados (n ≤ 16000) os dois termos são comparáveis, então a curva fica entre linear
e quadrática, aproximando-se de Θ(n²) à medida que n cresce — daí o modelo de ajuste `a·n + b·n²`.
Em **C**, ambos os termos são nativos e o termo quadrático domina mais cedo, produzindo a parábola
limpa observada.

A diferença de constante entre as linguagens (~15–20×) decorre do overhead do interpretador
Python no laço de rolagem; como a verificação usa `memcmp` nos dois lados, a comparação é justa e
isola esse efeito. O desvio-padrão é maior nos tamanhos pequenos (tempos da ordem de microssegundos,
próximos da resolução do relógio) e no pior caso do Python (alocação de fatias e coleta de lixo).

## 8. Reflexão final (classes de complexidade)

- **Rabin-Karp pertence à classe P?** Sim. A versão de decisão ("`P` ocorre em `T`?") é resolvida
  em tempo polinomial — pior caso O(n·m); com KMP, até O(n+m). Portanto a busca exata está em **P**
  (e, como P ⊆ NP, também em NP).
- **Existe uma versão NP?** A busca exata não tem uma versão "mais difícil" NP-completa, mas
  **generalizações são NP-difíceis**: o casamento de expressões regulares com *backreferences* é
  NP-completo; certos modelos de casamento aproximado ou com curingas também.
- **Problemas semelhantes NP-completos?** Sim: o **Shortest Common Superstring** (menor string que
  contém um conjunto de strings como subcadeias) é NP-difícil; e o **Subset Sum** — que aparece na
  própria lista de algoritmos deste trabalho — é NP-completo. Eles ilustram a fronteira entre os
  problemas de string tratáveis (como a busca exata, em P) e os intratáveis.

## 9. Conclusão

O Rabin-Karp confirma, empírica e teoricamente, complexidade Θ(n+m) nos casos melhor e médio e
Θ(n·m) no pior (com m=n/2, quadrático). As implementações em C e Python produzem resultados
idênticos (mesmas ocorrências em todos os casos) e os tempos medidos aderem às curvas teóricas,
validando a metodologia. C é ~15–20× mais rápido que Python nos casos lineares, com a vantagem se
reduzindo no pior caso por causa do peso da verificação. O caso médio coincidir com o melhor caso
é a principal força do algoritmo; o pior caso quadrático é sua principal limitação.

## 10. Referências

- CORMEN, T. H.; LEISERSON, C. E.; RIVEST, R. L.; STEIN, C. *Introduction to Algorithms* (CLRS),
  3ª ed. — Capítulo de String Matching (Seção 32.2, "The Rabin-Karp algorithm").
- KARP, R. M.; RABIN, M. O. *Efficient randomized pattern-matching algorithms*. IBM Journal of
  Research and Development, v. 31, n. 2, 1987.

## 11. Repositório

https://github.com/Artur-Antunes-1/Trabalho_Teoria
