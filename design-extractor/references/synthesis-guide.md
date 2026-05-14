# Synthesis Guide — Writing the Design System Files

This is the part where the skill lives or dies. The extraction script gives you raw values; this guide is about how to turn those into documents that read like a designer wrote them, not a model.

## The single most important move: name the design language

Before writing anything else, look at the screenshots and the dominant colors/fonts and answer: **what would a sharp designer call this?**

Not "modern minimalism". Try things like:
- "Editorial Web3" — magazine typography meets crypto utility
- "有温度的克制" — restrained, but warm not cold
- "瑞士现代主义 × 暗色面板"
- "Brutalist serif + neon punctuation"
- "玻璃质感 + 软中性"
- "Document-first" — text is the interface

The name should pair an **aesthetic tradition** with a **specific move that distinguishes it**. Two beats, not one. "Minimalist" alone is empty; "minimalist with chromatic-aberration accents" tells you what to actually do.

Write the name in the Overview section of `design-system.md`. It anchors everything else.

## Deriving clean scales from messy values

`raw.json` will have noise — 47 different font sizes, 60 different spacing values. Your job is to find the *intended* scale.

### Color
1. Group all colors by perceptual similarity (cluster near-duplicates: `#0a0a0a` and `#0d0d0d` are the same intent).
2. Identify the anchors: the primary background, primary text, the 1-3 accent colors, the surface/elevated background.
3. Map to semantics: `bg`, `surface`, `text`, `text-muted`, `accent`, `accent-2`, `border`, `success/warn/danger` (only if used).
4. If the site has dark mode, output a paired light/dark palette using `light-dark()` syntax.
5. Always include hex AND a swatch reference. RGB is optional but nice.

### Type
1. Sort font sizes ascending. Look for the ratio (1.125, 1.2, 1.25, golden 1.618).
2. Pick 6-8 named steps: `2xs, xs, sm, base, lg, xl, 2xl, 3xl, 4xl…`
3. For each, record: size, line-height, weight, letter-spacing, font-family.
4. Note where each is used (h1, h2, body, caption, button) — this comes from the component samples.
5. If the family is variable, document the axes (wght, opsz, SERF, etc.).

### Spacing
1. Find the base unit — likely 4px, 5px, or 8px. The smallest commonly-used non-zero spacing tells you.
2. Build the scale as multiples: e.g., `0.5, 1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24` × base.
3. Don't list every observed value. The point is to find the rule.

### Radii, shadows, motion
- **Radii**: 3-5 steps usually (`sm, md, lg, full`). Note if any component uses asymmetric radii (top-only, etc.) — that's signature.
- **Shadows**: name them by elevation (`elev-1, elev-2`) and document the recipe (offset, blur, spread, color, opacity). Many tasteful sites use multi-layer shadows; preserve that.
- **Motion**: list signature transitions (`120ms cubic-bezier(.4,0,.2,1)`), then call out signature *moves* — text reveal on scroll, parallax, hover fill direction, magnetic cursor, etc. The vocabulary matters more than the durations.

## Anti-patterns — phrases that signal AI flavor

Avoid in any synthesis file. If you wrote one, replace it.

| Don't write | Do write |
|---|---|
| "modern and clean design" | "single-axis warm neutrals (#f9f9f0 ↔ #0f0e0b), zero saturation in body" |
| "elegant typography" | "Tiempos Headline 64/68 paired with Inter 16/24 — serif for nouns, sans for verbs" |
| "intuitive navigation" | "floating pill nav, 56px tall, blurs the content underneath at 12px" |
| "engaging animations" | "scroll-driven `clip-path: inset()` reveals on every section heading" |
| "sophisticated color palette" | "three accents — mint #6ee7b7, blue #60a5fa, coral #fda4af — used once each, never together" |
| "user-friendly experience" | (delete; design systems don't talk about the user, they talk about the system) |
| "cutting-edge" / "next-generation" | (delete) |
| "seamless integration" | (delete) |

## File-by-file rubric

### `tokens.json`
JSON, machine-readable. Group: `color`, `typography`, `spacing`, `radius`, `shadow`, `motion`, `breakpoints`. Use both **raw** (color-1, color-2…) and **semantic** (`bg`, `accent`) keys. Include a `meta` block with the named design language and source URL.

### `palette.md`
- Top: the named language and 2-sentence summary of the color philosophy ("warm neutrals on a single chromatic axis; saturation reserved for three rare accents").
- Table of every color with hex, RGB, semantic role, used-on examples.
- Light/dark pairing if applicable.
- Inline swatch via `<span style="background:#xxx; …">` is OK in markdown.

### `design-system.md`
Use this exact structure (deviate only if the site genuinely lacks a section):

```
# Design System Guide — <Site Name>

## 0. Overview
- Named design language (with a point of view)
- 4-5 keyword bullets describing the language
- Primary use case

## 1. Principles
3-5 numbered principles. Each is one sentence stating a concrete *move*, not a value. "类型驱动排版：用一款可变字体的两端切换风格，而不是混搭多款字体。"

## 2. Palette
(Reference palette.md for the full table; here just describe the philosophy.)

## 3. Typography
Family choice, axis usage, scale, line-height policy, letter-spacing rules, where each step is used.

## 4. Spacing & Grid
Base unit, scale, grid (columns, gutter, max-width), density read.

## 5. Radii
Scale + where each is used.

## 6. Shadows & Elevation
Recipes + when to use which.

## 7. Motion
Durations, easings, signature moves, restraint policy.

## 8. Iconography & Imagery
Icon style (line/fill/duotone, weight), image treatment (full-bleed, polaroid, masked), illustration if present.

## 9. Voice & Tone
Only if extractable from copy. Three observed traits + one example sentence per trait.

## 10. Do / Don't
6-10 paired rules that prevent off-brand drift. "Do: pair the serif with one of the three accents. Don't: tint body text with accent colors."
```

### `components.md`
For each archetypal component (nav, hero, primary button, secondary button, card, footer, input, badge — pick the 4-8 the site actually has), include:

```
### Primary button
**Anatomy**: <text + state description>
**Tokens**: bg=accent.coral, fg=neutral.0, radius=radius.full, padding=12px 28px, font=sans 14/20 medium
**HTML skeleton**:
\`\`\`html
<a class="btn btn-primary">Get started</a>
\`\`\`
**CSS**:
\`\`\`css
.btn-primary {
  background: var(--accent-coral);
  color: var(--text-on-accent);
  /* … */
}
\`\`\`
**States**: hover fills from right with neutral.0; focus shows 2px accent-2 outline.
**Notes**: only use once per page; pair with the secondary button below for the second action.
```

### `fonts-report.md`
- Each font-family: name, usage scope (headings/body/UI/code), weights/axes used, web-loading source if detectable from `site.css` (Google Fonts, Adobe Fonts, self-hosted woff2 path), license note if the foundry is identifiable.
- A short "fallback stack" recommendation if the user wants to substitute.

### `playground.html`
Use `assets/playground-template.html`. Replace the token placeholders with the real ones from `tokens.json`. The playground should render: full palette swatches with hex labels, type specimen at every scale step, primary + secondary button at all states, one card example, one nav example, motion demo if applicable. Self-contained — opens in a browser by double-click.

## Final pass before declaring done

Walk through every file and ask:
1. **Does every adjective have a number or name next to it?** If not, fix.
2. **Could a designer who's never seen the source site recreate the system from these files alone?** If not, what's missing — usually the components doc lacks state notes, or the design-system.md lacks the Do/Don't section.
3. **Did I name the design language with a point of view?** If you only wrote "minimalist", go back and add the second beat.
4. **Are the values from `raw.json` or did I invent them?** Spot-check 3 colors and 3 sizes against `raw/raw.json`.
