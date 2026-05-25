# Prompts para gerar artefatos da apresentação — Rabin-Karp

Coletânea de **prompts prontos para copiar** e gerar imagens/diagramas para os slides, o
relatório e o GitHub. Dividido em **funcionais** (demonstram algo) e **artísticos** (estética).

> **Dica geral:** geradores de imagem (Midjourney, DALL·E, Flux, SD) erram texto e fórmulas.
> Para qualquer arte com **rótulos/fórmulas exatas**, gere o *fundo/estilo* pela IA e adicione o
> texto por cima no PowerPoint/Canva — ou use **Ideogram** (melhor com texto) — ou use os
> **diagramas Mermaid** prontos abaixo (texto 100% correto). Para arte sem texto, qualquer gerador serve.

---

## 0. Guia de estilo (use em todos os prompts para manter coesão com os slides)

- **Paleta:** fundo tinta quase-preto `#0A0D13`; acento primário **lima/chartreuse** `#C4F23F`;
  acento secundário **ciano elétrico** `#57D6E6`; texto/cinza off-white `#EAEEF5`.
- **Mood:** *dark technical editorial*, estética moderna de ciência da computação, alto contraste,
  minimalista e preciso, leve granulado (grain), grade sutil ao fundo, brilho neon discreto nos acentos.
- **Tipografia (quando houver texto):** grotesca geométrica + monoespaçada (estilo JetBrains Mono).
- **Proporções:** slides/fundos `16:9`; capa social do GitHub `1.91:1` (1280×640 px); ícones `1:1`.
- **Bloco de estilo reutilizável** (cole no fim dos prompts):
  > *dark technical editorial style, near-black #0A0D13 background, acid-lime #C4F23F and electric-cyan #57D6E6 accents, off-white text, subtle film grain, faint grid, soft neon glow, high contrast, minimal, clean, premium, 8k, sharp.*

---

## A. Artefatos FUNCIONAIS (demonstram algo)

### A1. Infográfico do *rolling hash* (janela deslizante) — o conceito-chave
Mostra o texto com uma janela de tamanho m deslizando e o hash sendo atualizado em O(1)
(sai o caractere da esquerda, entra o da direita).

**Ferramenta:** Ideogram (texto) ou Midjourney/DALL·E (gere o estilo, ponha rótulos por cima).
**Proporção:** 16:9.

```text
Horizontal infographic explaining a "rolling hash sliding window" over a string of monospace
characters. A long row of letters "a b r a c a d a b r a" rendered in a monospace font; a
rounded rectangular window of 4 characters is highlighted with a glowing acid-lime border,
sliding to the right. Two small callouts: one character leaving on the left (faded), one
entering on the right (bright cyan). A clean arrow shows the window moving →. Minimal labels.
dark technical editorial style, near-black #0A0D13 background, acid-lime #C4F23F and electric-cyan
#57D6E6 accents, off-white monospace text, subtle film grain, faint grid, soft neon glow, high
contrast, premium, sharp --ar 16:9
```
**Negativos:** `cluttered, photorealistic people, 3d render, gibberish dense paragraphs, watermark`.
**Dica:** se sair texto errado, gere sem letras (“abstract sliding window over a strip of glowing
cells”) e rotule no PowerPoint.

---

### A2. Fluxograma do algoritmo — **use Mermaid (texto exato)**
Cole em [mermaid.live](https://mermaid.live), no VS Code (extensão Mermaid) ou direto num `.md` do GitHub.

```mermaid
flowchart TD
    A(["Inicio: recebe T, P, base B, modulo Q"]) --> B{"m = 0 ou m > n ?"}
    B -- sim --> Z(["Retorna conjunto vazio"])
    B -- nao --> C["Pre-processa: high, hp = hash(P), ht = hash(T[0..m-1])"]
    C --> D["i = 0"]
    D --> E{"hp == ht ?"}
    E -- nao --> G{"i < n - m ?"}
    E -- sim --> F{"janela T[i..i+m-1] == P ?"}
    F -- sim --> H["Registra ocorrencia na posicao i"]
    F -- nao --> G
    H --> G
    G -- sim --> I["Rola o hash em O(1); i = i + 1"]
    I --> E
    G -- nao --> Z2(["Fim"])
```

**Versão artística (opcional, para um slide bonito):**
```text
Elegant vertical flowchart diagram of an algorithm, rounded nodes connected by thin glowing
lines, decision diamonds, minimal monospace labels, dark technical editorial style, near-black
#0A0D13 background, acid-lime #C4F23F nodes outlines and electric-cyan #57D6E6 connectors, soft
neon glow, premium, sharp --ar 4:5
```

---

### A3. Força bruta × Rabin-Karp (comparação visual)
Lado a lado: força bruta compara tudo (lento) vs RK compara hashes e só verifica no acerto.

**Ferramenta:** DALL·E / Midjourney (estilo) + rótulos por cima. **Proporção:** 16:9.
```text
Split-screen technical infographic comparing two string-search strategies. Left panel labeled
"Força bruta": a pattern compared character-by-character against every window of a text, many red
comparison lines, looks heavy and slow. Right panel labeled "Rabin-Karp": each window reduced to
a single number (hash) compared to the pattern's hash, only one window glowing lime as a real
match, looks light and fast. Monospace letters, minimal clean layout. dark technical editorial
style, near-black #0A0D13 background, acid-lime #C4F23F and electric-cyan #57D6E6 accents, subtle
grain, high contrast, premium --ar 16:9
```
**Negativos:** `gibberish text blocks, photoreal, clutter, watermark`.

---

### A4. Colisão / *spurious hit*
Dois trechos diferentes com o **mesmo hash** → por isso é preciso verificar caractere a caractere.
```text
Conceptual diagram of a hash collision: two different short strings of monospace characters both
pointing with arrows into the same number (a hash value) inside a glowing cyan circle, with a
warning spark and a small magnifier icon meaning "verify". dark technical editorial style,
near-black #0A0D13 background, acid-lime #C4F23F and electric-cyan #57D6E6 accents, soft neon
glow, minimal, premium --ar 16:9
```

---

### A5. Pior caso — toda janela bate
Texto `"aaaa…"` e padrão `"aaaa…"`: todas as janelas têm o mesmo hash e exigem verificação → Θ(n·m).
```text
Infographic of a worst-case scenario for string matching: a long strip made entirely of the
letter "a" in monospace, with EVERY sliding window highlighted by overlapping red-orange glowing
frames stacked along the strip, conveying that every position must be verified. A small badge
reads "Θ(n·m)". dark technical editorial style, near-black #0A0D13 background, warm red-orange
#FF6B5E danger accent over acid-lime base palette, subtle grain, high contrast, premium --ar 16:9
```

---

### A6. Curvas de complexidade estilizadas (Θ(n) × Θ(n²))
Versão “hero” bonita das curvas (você já tem as reais em `figures/` — esta é decorativa).
```text
Minimal stylized line chart on a dark background: two glowing curves rising from the origin — a
straight chartreuse line labeled "Θ(n)" and a steep cyan parabola labeled "Θ(n²)" — thin grid,
soft glow under the curves, monospace axis ticks. dark technical editorial style, near-black
#0A0D13 background, acid-lime #C4F23F and electric-cyan #57D6E6, premium, sharp --ar 16:9
```
**Dica:** para o relatório/defesa, **use os gráficos reais** de `figures/`; este serve para capa/abertura.

---

## B. Artefatos ARTÍSTICOS (estética / fundos / imagens)

### B1. Background do slide de TÍTULO (hero)
Fundo abstrato para colocar o título por cima (deixe o centro/esquerda mais “limpo” para o texto).
**Ferramenta:** Midjourney / Flux / DALL·E. **Proporção:** 16:9.
```text
Abstract dark technical background for a computer-science talk title slide. A wall of faint
monospace characters dissolving into particles on the right side, a single glowing acid-lime
scanning window sweeping across, thin cyan data lines, lots of negative space on the left for a
title, deep near-black #0A0D13 base, subtle film grain and faint grid, soft neon glow, cinematic,
premium, minimal --ar 16:9
```
**Negativos:** `text, words, letters as title, logos, people, watermark, busy center`.

---

### B2. Backgrounds de divisória/seção (mais sóbrios)
Para telas de transição entre seções; bem discretos, para não competir com o conteúdo.
```text
Very subtle abstract section-divider background, near-black #0A0D13, a faint diagonal field of
monospace glyphs barely visible, one thin glowing acid-lime line crossing diagonally, heavy
negative space, soft grain, minimal, premium --ar 16:9
```

---

### B3. Capa social do repositório GitHub (Open Graph)
Imagem de preview do repo (aparece quando o link é compartilhado). **1280×640 px (1.91:1).**
```text
GitHub social preview banner for a project titled "Rabin-Karp". Bold geometric grotesque title
area on the left over near-black #0A0D13, a glowing acid-lime sliding-window motif over a strip of
monospace letters on the right, small subtitle space, electric-cyan accent line, subtle grain,
premium, high contrast --ar 1.91:1
```
**Como usar:** GitHub → repo → Settings → *Social preview* → upload. (Adicione o texto “Rabin-Karp
· Teoria da Computação” por cima se a IA não acertar.)

---

### B4. Textura/padrão de fundo (sutil, reutilizável)
Para usar com baixa opacidade atrás de cards ou no relatório.
```text
Seamless subtle texture of faint monospace characters and a thin grid, "code rain" feeling but
very low contrast, near-black #0A0D13 with barely-there acid-lime specks, tileable, minimal,
grain --ar 1:1
```

---

### B5. Conjunto de ícones temáticos (linha, consistentes)
Ícones para usar nos slides/relatório, mesmo estilo de linha.
```text
A set of 4 minimal line icons in a single consistent style, acid-lime #C4F23F strokes on
transparent/dark background: (1) a magnifying glass over a row of characters, (2) a sliding
window bracket over text, (3) a fingerprint made of tiny characters (hash/fingerprint), (4) two
arrows rolling a window left-to-right. thin uniform stroke, rounded, modern, no fill, icon set
grid --ar 1:1
```
**Dica:** peça “transparent background” / PNG para sobrepor nos slides.

---

### B6. Ilustração hero conceitual (para abrir a apresentação ou a capa do PDF)
```text
Striking conceptual illustration: a glowing magnifying glass scanning a vast wall of monospace
text in the dark, one rectangular window under the lens glowing acid-lime as a "match found",
faint cyan hash numbers floating out of the lens, cinematic depth, near-black #0A0D13, subtle
grain, premium, minimal, high detail --ar 16:9
```
**Negativos:** `cartoonish, cluttered, gibberish paragraphs, watermark, low quality`.

---

## C. Como integrar nos slides

Os slides (`slides/index.html`, reveal.js) aceitam imagem de fundo por slide:

```html
<!-- fundo só nesse slide -->
<section data-background-image="../figures/hero.png" data-background-size="cover">
  ...
</section>

<!-- ou uma cor/gradiente -->
<section data-background-color="#0A0D13"> ... </section>
```

Salve as imagens em `figures/` (ou crie `slides/assets/`) e referencie com caminho relativo.
Para manter a legibilidade do texto sobre imagens, use um overlay escuro (ex.:
`data-background-color` + imagem com baixa opacidade, ou escureça a arte antes).
