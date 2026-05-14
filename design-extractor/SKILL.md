---
name: design-extractor
description: Extract a complete, opinionated design system from one or more reference websites the user wants to emulate. Use this whenever the user gives a URL (or a few URLs) and asks to capture, copy, study, replicate, or learn from its design — phrasings like "我想要这种感觉的网站", "提取这个网站的设计", "这个站是怎么做的", "把这几个站的风格总结一下", "做一个 design system 从这个 URL", "I like this site's vibe, extract it". Outputs a `design-extractor/` directory with real design tokens (colors, typography, spacing, motion), screenshots, component HTML skeletons, an interactive playground.html, and an opinionated written design language guide. After running, the user can later say "参考 design-extractor/ 的风格" and any model will read those files to design new pages with the same taste.
---

# Design Extractor

Pull the actual design language out of a reference site — not a generic "modern, clean, minimal" summary, but the specific colors, type scale, spatial rhythm, motion vocabulary, and the *opinionated name* for what makes it feel that way.

The goal is to produce artifacts that future-you (or future-Claude) can read to build new pages in the same taste, without ever needing to re-visit the source site.

## Why this matters

Most "AI-generated" design feels generic because the model invents plausible-sounding values instead of using real ones. This skill exists to flip that: extract real values first, then synthesize. The taste comes from naming what's actually there, not from inventing what sounds good.

Two failure modes to avoid:
- **Hallucinated tokens**: writing `#0066ff` because "tech sites use blue" when the site actually uses `#0a3d62`. Always pull from `raw.json`.
- **Mushy descriptions**: "elegant typography with good hierarchy". Useless. Replace with: "Season Serif variable, SERF axis 0→70 swaps sans↔serif within one family, 8 sizes from 2xs to 6xl on a 1.25 ratio."

## Workflow

1. **Confirm inputs** — the user gives one or more URLs. If multiple, ask whether they want each analyzed separately, or a single synthesis comparing them. Default to single-site if only one URL.

2. **Run the extractor** — for each URL:
   ```bash
   cd <project-or-cwd> && python <skill-path>/scripts/extract.py <url> --out design-extractor
   ```
   For multi-URL, pass `--out design-extractor/<site-slug>` per site, or `--multi` to put each under a subdirectory of one shared output.

   Run `python <skill-path>/scripts/extract.py --help` first if uncertain.

   The script writes into `design-extractor/raw/`:
   - `screenshots/` — desktop full + viewport, mobile full + viewport, hero crop
   - `raw.json` — every used color, font, size, weight, line-height, spacing value, radius, shadow, transition, plus archetypal component samples (nav, hero, button, card)
   - `html.html` + `site.css` — full DOM and concatenated stylesheets for reference
   - `meta.json` — URL, title, viewport, timestamp

3. **Read the raw outputs**, especially `raw.json`. Look at the screenshots yourself — the numbers don't capture vibe. Note things like: is the site dense or airy? Are accents bold or whispered? Is motion present and what kind?

4. **Synthesize the design system files** at the top of `design-extractor/` (next to `raw/`):

   | File | Content |
   |---|---|
   | `tokens.json` | Distilled scales: color (raw + semantic), typography (families + sizes + weights + line-heights), spacing scale, radii, shadows, motion (durations, easings) |
   | `palette.md` | Full palette with hex + RGB, semantic mapping (bg, surface, text, accent, border, etc.), light/dark pairing if applicable |
   | `design-system.md` | The full guide: 0. Overview (with a *named* design language), 1. Principles, 2. Palette, 3. Typography, 4. Spacing & Grid, 5. Radii, 6. Shadows & Elevation, 7. Motion, 8. Iconography & Imagery, 9. Voice & Tone (if extractable from copy), 10. Do / Don't |
   | `components.md` | 4-8 archetypal components (nav, hero, primary button, secondary button, card, footer, form input, badge — whichever the site has) with HTML skeleton + Tailwind/CSS that matches the tokens |
   | `fonts-report.md` | Every font-family found, where it's used, weights, axes if variable, web-loading source (Google Fonts URL, self-hosted woff2, etc.), license note if visible |
   | `playground.html` | Standalone HTML that imports the tokens and renders: full palette swatches, type scale specimen, button states, card example, motion demo. Use `assets/playground-template.html` as the base. |

5. **Print a summary** in the conversation, modeled on this shape:
   ```
   设计系统已生成至 design-extractor/

   <Site Name> 设计语言核心发现：
   • 设计语言名称：<a name with a point of view, e.g. "有温度的克制" / "刊物式 Web3">
   • 色板：<one-sentence summary with the 2-3 anchor hex values>
   • 字体：<family + the move that defines it>
   • 空间：<base unit + grid + density read>
   • 动效：<the signature motion, or "无动效，靠排版叙事">
   • 核心组件：<the 1-2 components that carry the brand>

   后续生成页面时说"参考 design-extractor/ 的设计风格"，我会自动读取这些文件。
   ```

## How to write the synthesis files (the part that decides whether output has taste)

Read [references/synthesis-guide.md](references/synthesis-guide.md) before writing `design-system.md` and `palette.md`. It covers:
- How to name the design language (the single most important move)
- How to derive a clean scale from messy real-world values
- How to write principles that are observations, not platitudes
- Anti-patterns: words and phrases that signal AI flavor

Short version of the rules:
- **Every claim cites a real value.** If you write "warm neutrals", the next sentence names the hex codes.
- **No empty adjectives.** Forbidden words unless paired with concrete evidence in the same sentence: modern, clean, minimal, elegant, sleek, sophisticated, intuitive, seamless, cutting-edge, beautiful.
- **Name moves, not vibes.** "Clip-path text reveal on scroll" beats "engaging animations". "Floating pill nav with backdrop-blur" beats "modern navigation".
- **Quantify density.** "5px base × 32-column grid, max-width 110rem, content density low" — actual numbers from `raw.json`.
- **Light/dark via `light-dark()`** if the site uses it; mention if it's a CSS-native semantic mapping or hand-authored two palettes.

## Multi-site comparison mode

When the user gives 2+ URLs and wants a comparison: run extractor for each into subdirs, then write one extra file `design-extractor/comparison.md` that:
1. Tabulates the key axes side by side (palette mood, type personality, density, motion presence, component vocabulary).
2. Names what they share (the common taste the user is reaching for).
3. Names what's distinct (so the user can pick).
4. Recommends a synthesis: "for your site, lean toward A's restraint + B's type system."

## Practical notes

- **Headless Chromium is fine for most sites.** If the site is heavy on scroll-driven animation, the extractor scrolls in steps and re-captures.
- **Sites that block scrapers**: the script identifies as a real browser via Playwright; if blocked, mention to the user — don't try to bypass.
- **Behind login**: not supported in v1. Tell the user.
- **Don't include the `raw/` directory in summary output to user** — it's reference material. Surface only the synthesized files.
- **The output directory is intentionally portable**: a designer or another model should be able to `cd` into it cold and understand the system from the files alone.
