#!/usr/bin/env python3
"""
Extract design tokens, screenshots, and component samples from a website.

Usage:
    python extract.py <url> [--out DIR] [--name NAME]

Writes into <out>/raw/:
    screenshots/   desktop & mobile, full + viewport + hero
    raw.json       all collected design values + component samples
    html.html      rendered DOM after networkidle
    site.css       concatenated stylesheets
    meta.json      url, title, timestamp, viewport
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright


# JS payload that runs inside the page to collect design data.
# Returns a dict of arrays/objects with raw values — synthesis happens later in Claude.
COLLECTOR_JS = r"""
() => {
  const seen = (key) => {
    const m = new Map();
    return {
      add: (k, sample) => {
        if (!k) return;
        const cur = m.get(k);
        if (cur) { cur.count++; if (cur.samples.length < 5 && sample) cur.samples.push(sample); }
        else m.set(k, { value: k, count: 1, samples: sample ? [sample] : [] });
      },
      list: () => Array.from(m.values()).sort((a,b) => b.count - a.count),
    };
  };

  const colors = seen();
  const bgColors = seen();
  const textColors = seen();
  const borderColors = seen();
  const fontFamilies = seen();
  const fontSizes = seen();
  const fontWeights = seen();
  const lineHeights = seen();
  const letterSpacings = seen();
  const radii = seen();
  const shadows = seen();
  const transitions = seen();
  const spacings = seen(); // padding + margin combined
  const gradients = seen();
  const backdropFilters = seen();
  const svgFills = seen();
  const svgStrokes = seen();

  const isVisible = (el) => {
    const r = el.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) return false;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return false;
    return true;
  };

  const sampleFor = (el) => {
    const tag = el.tagName.toLowerCase();
    const cls = (el.className && typeof el.className === 'string') ? el.className.slice(0, 60) : '';
    return cls ? `${tag}.${cls.replace(/\s+/g, '.')}` : tag;
  };

  const all = document.querySelectorAll('*');
  for (const el of all) {
    if (!isVisible(el)) continue;
    const cs = getComputedStyle(el);
    const s = sampleFor(el);

    const c = cs.color; if (c && c !== 'rgba(0, 0, 0, 0)') { colors.add(c, s); textColors.add(c, s); }
    const bg = cs.backgroundColor; if (bg && bg !== 'rgba(0, 0, 0, 0)') { colors.add(bg, s); bgColors.add(bg, s); }
    const bgImg = cs.backgroundImage;
    if (bgImg && bgImg !== 'none' && bgImg.includes('gradient')) gradients.add(bgImg.slice(0, 200), s);
    const bc = cs.borderColor; if (bc && bc !== 'rgba(0, 0, 0, 0)' && cs.borderStyle !== 'none') { colors.add(bc, s); borderColors.add(bc, s); }

    // SVG paint — illustrative / hand-drawn sites encode the main palette here, not in CSS color/bg.
    const fill = cs.fill; if (fill && fill !== 'rgba(0, 0, 0, 0)' && fill !== 'none') { svgFills.add(fill, s); colors.add(fill, s); }
    const stroke = cs.stroke; if (stroke && stroke !== 'rgba(0, 0, 0, 0)' && stroke !== 'none') { svgStrokes.add(stroke, s); colors.add(stroke, s); }

    fontFamilies.add(cs.fontFamily, s);
    fontSizes.add(cs.fontSize, s);
    fontWeights.add(cs.fontWeight, s);
    lineHeights.add(cs.lineHeight, s);
    if (cs.letterSpacing && cs.letterSpacing !== 'normal') letterSpacings.add(cs.letterSpacing, s);

    if (cs.borderRadius && cs.borderRadius !== '0px') radii.add(cs.borderRadius, s);
    if (cs.boxShadow && cs.boxShadow !== 'none') shadows.add(cs.boxShadow.slice(0, 200), s);
    if (cs.transition && cs.transition !== 'all 0s ease 0s' && cs.transition !== 'none 0s ease 0s') {
      transitions.add(cs.transition.slice(0, 200), s);
    }
    if (cs.backdropFilter && cs.backdropFilter !== 'none') backdropFilters.add(cs.backdropFilter, s);

    for (const prop of ['paddingTop','paddingRight','paddingBottom','paddingLeft','marginTop','marginRight','marginBottom','marginLeft','gap','rowGap','columnGap']) {
      const v = cs[prop];
      if (v && v !== '0px' && v !== 'normal') spacings.add(v);
    }
  }

  // Component sampling: try to identify archetypal components.
  const componentSample = (el) => {
    if (!el) return null;
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    return {
      selector: sampleFor(el),
      outerHTML: el.outerHTML.slice(0, 2000),
      box: { w: Math.round(r.width), h: Math.round(r.height) },
      styles: {
        background: cs.backgroundColor,
        backgroundImage: cs.backgroundImage !== 'none' ? cs.backgroundImage.slice(0, 200) : null,
        color: cs.color,
        fontFamily: cs.fontFamily,
        fontSize: cs.fontSize,
        fontWeight: cs.fontWeight,
        lineHeight: cs.lineHeight,
        letterSpacing: cs.letterSpacing,
        padding: cs.padding,
        margin: cs.margin,
        border: cs.border,
        borderRadius: cs.borderRadius,
        boxShadow: cs.boxShadow,
        transition: cs.transition,
        backdropFilter: cs.backdropFilter,
        display: cs.display,
        gap: cs.gap,
      }
    };
  };

  const findOne = (selectors) => {
    for (const sel of selectors) {
      const el = document.querySelector(sel);
      if (el && isVisible(el)) return el;
    }
    return null;
  };
  const findMany = (selectors, limit = 3) => {
    const out = [];
    for (const sel of selectors) {
      const els = document.querySelectorAll(sel);
      for (const el of els) {
        if (isVisible(el) && !out.includes(el)) {
          out.push(el);
          if (out.length >= limit) return out;
        }
      }
    }
    return out;
  };

  const components = {
    nav: componentSample(findOne(['header nav', 'nav[role="navigation"]', 'header', 'nav', '[class*="navbar" i]', '[class*="header" i]'])),
    hero: componentSample(findOne(['main section:first-of-type', '[class*="hero" i]', 'section:first-of-type', 'main > div:first-child'])),
    primaryButtons: findMany(['button', 'a[class*="btn" i]', 'a[class*="button" i]', '[role="button"]'], 5).map(componentSample),
    cards: findMany(['article', '[class*="card" i]', 'main section'], 4).map(componentSample),
    footer: componentSample(findOne(['footer', '[class*="footer" i]'])),
    h1: componentSample(findOne(['h1'])),
    h2: componentSample(findOne(['h2'])),
    bodyText: componentSample(findOne(['main p', 'article p', 'p'])),
  };

  // Document-level
  const docCS = getComputedStyle(document.documentElement);
  const bodyCS = getComputedStyle(document.body);
  const meta = {
    title: document.title,
    lang: document.documentElement.lang,
    bodyBackground: bodyCS.backgroundColor,
    bodyColor: bodyCS.color,
    bodyFont: bodyCS.fontFamily,
    rootFontSize: docCS.fontSize,
    colorScheme: docCS.colorScheme,
    viewport: { w: window.innerWidth, h: window.innerHeight, dpr: window.devicePixelRatio },
    documentHeight: document.documentElement.scrollHeight,
    customProperties: (() => {
      // grab CSS custom properties on :root
      const out = {};
      for (const sheet of document.styleSheets) {
        try {
          for (const rule of sheet.cssRules || []) {
            if (rule.selectorText === ':root' || rule.selectorText === 'html') {
              for (const prop of rule.style) {
                if (prop.startsWith('--')) out[prop] = rule.style.getPropertyValue(prop).trim();
              }
            }
          }
        } catch (e) { /* CORS */ }
      }
      return out;
    })(),
  };

  return {
    meta,
    colors: { all: colors.list(), bg: bgColors.list(), text: textColors.list(), border: borderColors.list(), svgFill: svgFills.list(), svgStroke: svgStrokes.list() },
    typography: {
      fontFamilies: fontFamilies.list(),
      fontSizes: fontSizes.list(),
      fontWeights: fontWeights.list(),
      lineHeights: lineHeights.list(),
      letterSpacings: letterSpacings.list(),
    },
    spacing: spacings.list(),
    radii: radii.list(),
    shadows: shadows.list(),
    transitions: transitions.list(),
    gradients: gradients.list(),
    backdropFilters: backdropFilters.list(),
    components,
  };
}
"""


def slugify(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s or "site"


def extract(url: str, out_dir: Path, name: Optional[str] = None) -> dict:
    raw_dir = out_dir / "raw"
    shots_dir = raw_dir / "screenshots"
    shots_dir.mkdir(parents=True, exist_ok=True)

    site_name = name or slugify(urlparse(url).netloc)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # --- Desktop pass ---
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        page = ctx.new_page()
        print(f"→ Loading {url} (desktop)…", file=sys.stderr)
        page.goto(url, wait_until="networkidle", timeout=60_000)
        try:
            page.wait_for_load_state("networkidle", timeout=10_000)
        except Exception:
            pass
        # Let fonts settle.
        page.evaluate("document.fonts && document.fonts.ready")
        page.wait_for_timeout(1200)

        page.screenshot(path=str(shots_dir / "desktop-viewport.png"), full_page=False)
        page.screenshot(path=str(shots_dir / "desktop-full.png"), full_page=True)

        # Hero crop (top 900px)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(200)
        page.screenshot(path=str(shots_dir / "desktop-hero.png"), full_page=False, clip={"x": 0, "y": 0, "width": 1440, "height": 900})

        # Mid-scroll capture (helps for scroll-driven sites)
        page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight * 0.5)")
        page.wait_for_timeout(600)
        page.screenshot(path=str(shots_dir / "desktop-midscroll.png"), full_page=False)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(400)

        # Collect data
        print("→ Collecting computed styles…", file=sys.stderr)
        data = page.evaluate(COLLECTOR_JS)

        # Save HTML + concatenated CSS
        html = page.content()
        (raw_dir / "html.html").write_text(html, encoding="utf-8")

        # Pull all stylesheets text where accessible
        css_text = page.evaluate(r"""
            async () => {
              const out = [];
              for (const sheet of document.styleSheets) {
                try {
                  if (sheet.href) {
                    const r = await fetch(sheet.href).then(r => r.text()).catch(() => null);
                    if (r) out.push(`/* ${sheet.href} */\n${r}`);
                  } else {
                    out.push(Array.from(sheet.cssRules || []).map(r => r.cssText).join('\n'));
                  }
                } catch (e) { /* skip */ }
              }
              return out.join('\n\n');
            }
        """)
        (raw_dir / "site.css").write_text(css_text or "", encoding="utf-8")

        ctx.close()

        # --- Mobile pass ---
        print("→ Loading mobile viewport…", file=sys.stderr)
        ctx_m = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                    user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
        page_m = ctx_m.new_page()
        try:
            page_m.goto(url, wait_until="networkidle", timeout=60_000)
            page_m.evaluate("document.fonts && document.fonts.ready")
            page_m.wait_for_timeout(1000)
            page_m.screenshot(path=str(shots_dir / "mobile-viewport.png"), full_page=False)
            page_m.screenshot(path=str(shots_dir / "mobile-full.png"), full_page=True)
        except Exception as e:
            print(f"  mobile pass failed: {e}", file=sys.stderr)
        ctx_m.close()

        browser.close()

    # Source-text color sweep — catches colors hidden in inline SVG fill/stroke
    # attributes, gradient stops, and other places that escape getComputedStyle().
    color_pattern = re.compile(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{8}|[0-9a-fA-F]{3})\b|rgb[a]?\([^)]+\)", re.I)
    src_text = (raw_dir / "html.html").read_text(encoding="utf-8", errors="ignore") + "\n" + \
               (raw_dir / "site.css").read_text(encoding="utf-8", errors="ignore")
    color_counts: dict = {}
    for m in color_pattern.finditer(src_text):
        v = m.group(0).lower()
        color_counts[v] = color_counts.get(v, 0) + 1
    # Filter near-transparent / pure black/white noise to the back; keep all
    src_colors = sorted(color_counts.items(), key=lambda kv: -kv[1])
    data["colors"]["inSource"] = [{"value": v, "count": c} for v, c in src_colors[:80]]

    # Save data
    meta = {
        "url": url,
        "site_name": site_name,
        "title": data["meta"].get("title"),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "viewport_desktop": "1440x900@2x",
        "viewport_mobile": "390x844@2x",
    }
    (raw_dir / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (raw_dir / "raw.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"✓ Wrote {raw_dir}", file=sys.stderr)
    return {"meta": meta, "raw_dir": str(raw_dir)}


def main() -> int:
    ap = argparse.ArgumentParser(description="Extract design tokens and screenshots from a website.")
    ap.add_argument("url", help="URL to analyze (include https://)")
    ap.add_argument("--out", default="design-extractor", help="Output directory (default: design-extractor)")
    ap.add_argument("--name", default=None, help="Override site name slug (default: from domain)")
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    try:
        result = extract(args.url, out, args.name)
    except Exception as e:
        print(f"✗ Extraction failed: {e}", file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
