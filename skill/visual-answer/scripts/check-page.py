#!/usr/bin/env python3
# /// script
# dependencies = ["playwright==1.61.0"]
# ///
"""Render a standalone page and report layout/theme problems as text.

Usage: check-page.py PAGE.html [--look PNG] [--shots DIR] [--artifact]

Renders desktop (1280px) and phone (375px) widths in light and dark, then lists:
horizontal overflow, console/page errors, failed loads, Mermaid blocks that did
not render, a dark theme that changes nothing, low-contrast text, and loads that
break the standalone loading rules (allowed hosts, exact versions), and a fixed or sticky
bar that covers text at the end of the page. Technical checks only: how the
page looks is for you to judge from the pictures.
--look: write small pictures for you to look at once, the page cut into columns: PNG is the
desktop in light, and the same name ending in -phone is the phone in dark. A long page gets more
pictures, ending in -2 and -3; the last line of the output lists them all.
--artifact: the page is an Artifact source file; the host renders its Mermaid,
so unrendered Mermaid and standalone loading rules are not reported.
Exit 0 = clean, 1 = issues found, 2 = could not check; the reason is printed.
The first run downloads a browser for this skill (~110 MB). PLAYWRIGHT_CHROMIUM=<browser binary>
uses that browser instead.
"""
import argparse
import base64
import pathlib
import re
import sys
from urllib.parse import urlparse

from pw_browser import Unavailable, cache_home, chromium

VIEWPORTS = {"desktop": (1280, 900), "phone": (375, 800)}
LOOK = {"desktop": 8000, "phone": 8500}  # one picture holds this much; a longer page gets more pictures
SCRIPT_HOSTS = {"cdn.jsdelivr.net", "cdnjs.cloudflare.com"}
FONT_HOSTS = {"fonts.googleapis.com", "fonts.gstatic.com"}


def load_rule_problem(url):
    """Why a loaded URL breaks standalone.md's loading rules, or None."""
    u = urlparse(url)
    if u.scheme in ("file", "data", "blob", "about"):
        return None
    if u.hostname in FONT_HOSTS:
        return None
    if u.hostname not in SCRIPT_HOSTS:
        return "host not allowed"
    if not re.search(r"@\d+\.\d+\.\d+|/\d+\.\d+\.\d+/", u.path):
        return "no exact version"
    return None


def hard_coded(text):
    """Colours the page's own CSS and SVG write directly, not in a custom property."""
    text = re.sub(r'<style id="va-base">.*?</style>|<!--va-tail-->.*?<!--/va-tail-->|<!--va-chart-->.*?<!--/va-chart-->', "", text, flags=re.S)
    own = " ".join(re.findall(r"<style[^>]*>(.*?)</style>", text, re.S)) + ";" + ";".join(
        f"x:{v}" for v in re.findall(r'\b(?:fill|stroke|stop-color)="([^"]*)"', text)) + ";" + ";".join(re.findall(r'\bstyle="([^"]*)"', text))
    own = re.sub(r"/\*.*?\*/|--[\w-]+\s*:[^;}]*", "", own, flags=re.S)
    return sorted(set(re.findall(r"(?<=[:\s,(])(?:#[0-9a-fA-F]{3,8}\b|(?:rgb|hsl|oklch|oklab)a?\([^)]*\))", own)))


# Runs in the page: overflow offenders, Mermaid state, body colours, low-contrast text.
PROBE = """
() => {
  const vw = document.documentElement.clientWidth;
  const overflow = [];
  if (document.documentElement.scrollWidth > vw + 1) {
    for (const el of document.body.querySelectorAll('*')) {
      const r = el.getBoundingClientRect();
      if (r.right > vw + 1 && r.width > 0) {
        let p = el.parentElement, scrolls = false;
        while (p && p !== document.body) {
          const o = getComputedStyle(p).overflowX;
          if (o === 'auto' || o === 'scroll' || o === 'hidden') { scrolls = true; break; }
          p = p.parentElement;
        }
        if (!scrolls) overflow.push(el.tagName.toLowerCase() + (el.className ? '.' + String(el.className).split(' ')[0] : '') + ` (${Math.round(r.right)}px)`);
      }
      if (overflow.length >= 3) break;
    }
  }
  const mermaid = [...document.querySelectorAll('.mermaid')].map(b =>
    !b.querySelector('svg') ? 'not rendered' : (/syntax error/i.test(b.textContent) ? 'syntax error' : 'ok'));

  const cv = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  // Any CSS colour (oklch, color-mix, light-dark) to real sRGB, by painting one pixel.
  const rgba = c => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = '#000'; cv.fillStyle = c; cv.fillRect(0, 0, 1, 1);
    const d = cv.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const parse = rgba;
  const lum = ([r, g, b]) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const bgOf = el => { for (let e = el; e; e = e.parentElement) {
      const c = parse(getComputedStyle(e).backgroundColor); if (c[3] > 0.5) return c; }
    return [255, 255, 255]; };
  const low = [];
  // What is really painted behind a text: a sibling bar or an SVG shape is not an ancestor.
  const behind = el => {
    el.scrollIntoView({ block: 'center', inline: 'center' });
    const r = el.getBoundingClientRect();
    const stack = document.elementsFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    const at = stack.indexOf(el);
    if (at < 0) return null;
    for (const e of stack.slice(at + 1)) {
      const st = getComputedStyle(e), svg = e instanceof SVGElement && e.tagName !== 'svg';
      if (svg && /^(text|tspan|g)$/.test(e.tagName)) continue;
      if ((svg ? st.fill : '').startsWith('url') || st.backgroundImage !== 'none') return null;  // gradient or picture: judge by eye
      const c = svg ? (st.fill === 'none' ? [0, 0, 0, 0] : rgba(st.fill)) : rgba(st.backgroundColor);
      if (c[3] * (svg ? st.fillOpacity * st.opacity : 1) > 0.5) return c;
    }
    return bgOf(document.body);
  };
  const ratio = (x, y) => { const [a, b] = [lum(x), lum(y)]; return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05); };
  let checked = 0;
  for (const el of document.body.querySelectorAll('*')) {
    if (checked >= 500) break;
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!own || el.closest('.mermaid, .va-diagram, script, style')) continue;
    const st = getComputedStyle(el), svg = !!el.closest('svg');
    if (st.visibility === 'hidden' || st.display === 'none' || el.getClientRects().length === 0) continue;
    checked++;
    const ink = parse(svg ? st.fill : st.color);
    const large = parseFloat(st.fontSize) >= 24 || (parseFloat(st.fontSize) >= 18.66 && +st.fontWeight >= 700);
    let got = svg ? 0 : ratio(ink, bgOf(el));
    if (got < (large ? 3 : 4.5)) { const c = behind(el); if (!c) continue; got = ratio(ink, c); }
    if (got < (large ? 3 : 4.5)) low.push(`${el.tagName.toLowerCase()} "${el.textContent.trim().slice(0, 30)}" ${got.toFixed(2)}:1`);
  }
  scrollTo(0, 0);
  const shown = el => el.checkVisibility({ visibilityProperty: true, contentVisibilityAuto: false }) && el.getClientRects().length > 0 && !el.closest('details:not([open]) > :not(summary)');
  const own = el => [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
  const name = el => `"${el.textContent.trim().replace(/\\s+/g, ' ').slice(0, 24)}"`;
  const all = [...document.body.querySelectorAll('*')].filter(shown);
  const hints = [];
  const tiny = all.filter(el => {
    if (!own(el) || el.closest('.mermaid, .va-diagram, script, style, sup, sub')) return false;
    let px = parseFloat(getComputedStyle(el).fontSize);
    const svg = el.closest('svg');
    if (svg && svg.viewBox.baseVal && svg.viewBox.baseVal.width) px *= svg.getBoundingClientRect().width / svg.viewBox.baseVal.width;
    return px < 11.9;
  });
  if (tiny.length) hints.push(`${tiny.length} pieces of text under 12px, e.g. ${name(tiny[0])}`);
  // Labels that run into each other in the chart that is showing at this width.
  const clash = [];
  for (const svg of all.filter(el => el.tagName === 'svg' && !el.closest('.mermaid, .va-diagram'))) {
    const t = [...svg.querySelectorAll('text')].filter(x => shown(x) && x.textContent.trim()).slice(0, 80)
      .map(x => [x, x.getBoundingClientRect()]);
    for (let i = 0; i < t.length; i++) for (let j = i + 1; j < t.length; j++) {
      const [a, b] = [t[i][1], t[j][1]];
      if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 3 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 5)
        clash.push(`${name(t[i][0])} and ${name(t[j][0])}`);
    }
  }

  scrollTo(0, 1e7);
  const covered = [];
  for (const bar of all.filter(el => /fixed|sticky/.test(getComputedStyle(el).position))) {
    const b = bar.getBoundingClientRect();
    if (b.height > innerHeight / 2 || b.bottom < innerHeight / 2 || b.top > innerHeight) continue;
    const hit = all.find(el => own(el) && !bar.contains(el) && !el.contains(bar) && (r => r.bottom > b.top + 4 && r.top < b.bottom && r.right > b.left && r.left < b.right)(el.getBoundingClientRect()));
    if (hit) covered.push(name(hit));
  }
  scrollTo(0, 0);
  const undrawn = [...document.querySelectorAll('figure script[type="text/x-plot"]')].filter(s => !s.parentElement.querySelector('svg')).length;
  return { undrawn, hints, covered, clash, overflow, mermaid, bodyBg: getComputedStyle(document.body).backgroundColor,
           bodyFg: getComputedStyle(document.body).color, low: low.slice(0, 5), lowCount: low.length };
}
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--shots", help="write full-page screenshots to this folder")
    ap.add_argument("--look", metavar="PNG", help="write PNG (desktop, light) and PNG-phone (dark) to look at")
    ap.add_argument("--artifact", action="store_true", help="skip the Mermaid check (host renders it)")
    args = ap.parse_args()
    page_path = pathlib.Path(args.page).resolve()
    if not page_path.exists():
        print(f"ERROR: {page_path} not found")
        return 1
    shots = pathlib.Path(args.shots) if args.shots else None
    if shots:
        shots.mkdir(parents=True, exist_ok=True)

    hints, parts, pictures = {}, {}, []
    look = {}
    if args.look:
        png = pathlib.Path(args.look)
        look = {"desktop": png, "phone": png.with_name(png.stem + "-phone.png")}
    fixed = hard_coded(page_path.read_text(encoding="utf-8"))
    if fixed:
        hints["fixed"] = f"colours written outside a light-dark() token, which no theme can change: {', '.join(fixed[:6])}. Fine inside a picture that keeps its own colours; otherwise use var(--...)"
    found, colours = {}, {}  # message -> renders it appeared in
    with chromium(cache_home("visual-answer")) as browser:
        for scheme in ("light", "dark"):
            for name, (w, h) in VIEWPORTS.items():
                tag = f"{name}/{scheme}"
                issues = []
                ctx = browser.new_context(viewport={"width": w, "height": h}, color_scheme=scheme)
                page = ctx.new_page()
                errors, failed = [], []
                page.on("console", lambda m: m.type == "error" and errors.append(m.text))
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.on("requestfailed", lambda r: failed.append(r.url))
                page.on("request", lambda r: not args.artifact and load_rule_problem(r.url) and errors.append(
                    f"LOADRULE {load_rule_problem(r.url)}: {r.url}"))
                page.goto(page_path.as_uri(), wait_until="networkidle", timeout=20000)
                page.wait_for_timeout(800)  # let Mermaid finish
                r = page.evaluate(PROBE)
                colours[scheme] = (r["bodyBg"], r["bodyFg"])
                for h in r["hints"]:
                    hints.setdefault(re.sub(r"\d+", "#", h), h)
                if r["covered"]:
                    issues.append("a fixed or sticky bar covers text at the end of the page: " + ", ".join(r["covered"]))
                if r["undrawn"]:
                    issues.append(f"{r['undrawn']} chart(s) not drawn: run build-page.py and read its output")
                if r["clash"]:
                    issues.append(f"{len(r['clash'])} overlapping chart labels, e.g. " + "; ".join(r["clash"][:3]))
                if args.look and tag in ("desktop/light", "phone/dark"):
                    tall = page.evaluate("document.documentElement.scrollHeight")
                    # Fixed and sticky parts would be drawn across the middle of the long picture.
                    page.add_style_tag(content="#va-theme{display:none!important}")
                    page.evaluate("document.querySelectorAll('body *').forEach(e => { if (getComputedStyle(e).position === 'sticky') e.style.position = 'static' })")
                    for n, top in enumerate(range(0, max(1, min(tall, 3 * LOOK[name])), LOOK[name])):
                        part = min(LOOK[name], tall - top)
                        parts[name, n] = (part, page.screenshot(full_page=True, clip={"x": 0, "y": top, "width": w, "height": part}))
                    if tall > 3 * LOOK[name]:
                        hints["cut"] = f"the pictures stop at {3 * LOOK[name]} of {tall}px ({name})"
                if r["overflow"]:
                    issues.append(f"horizontal overflow from " + ", ".join(r["overflow"]))
                bad = [s for s in r["mermaid"] if s != "ok"]
                if bad and not args.artifact:
                    issues.append(f"{len(bad)}/{len(r['mermaid'])} Mermaid blocks {bad[0]}")
                if r["lowCount"]:
                    issues.append(f"{r['lowCount']} low-contrast text elements, e.g. " + "; ".join(r["low"]))
                for e in [e for e in errors if e.startswith("LOADRULE ")]:
                    issues.append("load rule: " + e[9:160])
                for e in [e for e in errors if not e.startswith("LOADRULE ")][:3]:
                    issues.append(f"console error: {e[:160]}")
                for u in failed[:3]:
                    issues.append(f"failed to load {u}")
                for i in issues:
                    found.setdefault(i, []).append(tag)
                if shots:
                    page.screenshot(path=str(shots / f"{name}-{scheme}.png"), full_page=True)
                ctx.close()

        for (name, n), (tall, png) in parts.items():
            # Columns side by side stay readable where one long strip would be shrunk to nothing.
            w = 760 if name == "desktop" else 375
            tall = tall * w / VIEWPORTS[name][0]
            col = 1300 if tall <= 5200 else 1700
            src = f"data:image/png;base64,{base64.b64encode(png).decode()}"
            count = max(1, -(-int(tall) // col))
            cols = "".join(f'<div style="width:{w}px;height:{min(col, int(tall))}px;background:url({src}) 0 -{i * col}px/{w}px auto no-repeat"></div>'
                           for i in range(count))
            sheet = browser.new_page(viewport={"width": count * (w + 10), "height": min(col, int(tall))})
            sheet.set_content(f'<body style="margin:0;display:flex;gap:10px;background:#777">{cols}')
            sheet.wait_for_timeout(150)
            out = look[name] if n == 0 else look[name].with_name(f"{look[name].stem}-{n + 1}.png")
            sheet.screenshot(path=out)
            pictures.append(out)
            sheet.close()

    # The same issue usually repeats across renders; print it once with where it appeared.
    issues = [f"[{'all' if len(t) == 4 else ', '.join(t)}] {m}" for m, t in found.items()]
    if colours.get("light") == colours.get("dark"):
        issues.append("dark theme: body colours identical to light — prefers-color-scheme not handled")
    if issues:
        print(f"ISSUES ({len(issues)}):")
        print("\n".join(f"- {i}" for i in issues))
    else:
        print("CLEAN: desktop+phone x light+dark — no overflow, errors, failed loads, Mermaid or contrast problems")
    if hints:
        print("NOTE:")
        print("\n".join(f"- {h}" for h in hints.values()))
    if args.look:
        print("look at: " + " ".join(str(p) for p in pictures))
    if shots:
        print(f"screenshots: {shots}")
    return 1 if issues else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Unavailable as e:
        print(f"NOT CHECKED: {e}")
        sys.exit(2)
