#!/usr/bin/env python3
# /// script
# dependencies = ["playwright==1.61.0"]
# ///
"""Do the mechanical part of a page, in place. Safe to run again after every edit.

Usage: build-page.py PAGE.html [--artifact]

1. CSS: fills <style id="va-base"></style> with assets/base.css, the modules and one theme.
   <html data-style="modern"> or "classic" picks the theme; "auto" takes the one not used last time
   and writes its name there; "none" gives the base only, for a page with a look of its own.
   Adds the fonts and, before </body>, the light/dark button and the copy script.
   <pre class="code" data-label="Where to run it">...</pre> becomes a block with line numbers and a copy button.
   Marks the clauses of Chinese headings, so a line breaks after punctuation where it can.
2. Charts: draws each chart below as inline SVG, so the page needs no chart library.
3. Diagrams: renders Mermaid to SVG (render-mermaid.py). --artifact skips this: the host does it.

A chart is Observable Plot code, kept in the page as its own source:

    <figure data-chart="What the chart shows, for screen readers">
      <script type="text/x-plot">
        const d = [{x: 1, y: 2}, {x: 2, y: 5}];
        return Plot.plot({width, height: 300, marks: [Plot.line(d, {x: "x", y: "y", stroke: "var(--accent)"})]});
      </script>
    </figure>

The code gets Plot, d3, width (px) and small (true on a phone), and returns one element. It is
drawn at phone, tablet and desktop width inside the page, so its fonts and CSS variables apply;
colours given as var(--name) follow the theme.
Exit 0 = done, 1 = something failed, 2 = no browser; the reason is printed.
"""
import argparse
import html
import importlib.util
import os
import pathlib
import re
import sys

from pw_browser import Unavailable, cache_home, chromium

HERE = pathlib.Path(__file__).resolve().parent
LIBS = ["https://cdn.jsdelivr.net/npm/d3@7.9.0/dist/d3.min.js",
        "https://cdn.jsdelivr.net/npm/@observablehq/plot@0.6.17/dist/plot.umd.min.js"]
BASE = re.compile(r'(<style id="va-base">).*?(</style>)', re.S)
CHART = re.compile(r'<figure\b[^>]*\bdata-chart\b[^>]*>.*?</figure>', re.S)
SOURCE = re.compile(r'<script type="text/x-plot">.*?</script>', re.S)
DRAWN = re.compile(r'\s*<!--va-chart-->.*?<!--/va-chart-->', re.S)
SIZES = (("s", 375), ("m", 720), ("l", 1280))  # matches the breakpoints in base.css

HEADING = re.compile(r"(<h([1-3])\b[^>]*>)([^<]*)(</h\2>)")
CLAUSE = re.compile(r"[^，。：；！？、]*[，。：；！？、]+[」』）]*|[^，。：；！？、]+")


def clauses(m):
    """Wrap each clause of a plain-text Chinese heading; one with markup inside is left alone."""
    text = m.group(3).strip()
    parts = CLAUSE.findall(text)
    if len(parts) < 2 or "".join(parts) != text or not re.search(r"[\u4e00-\u9fff]", m.group(3)):
        return m.group()
    return m.group(1) + "".join(f'<span class="va-c">{p}</span>' for p in parts) + m.group(4)


ROOT = re.compile(r"<html\b([^>]*)>")
STYLE = re.compile(r'\s*data-style="([^"]*)"')
TAIL = re.compile(r"<!--va-tail-->.*?<!--/va-tail-->\n?", re.S)
FONTS = re.compile(r"<!--va-fonts-->.*?<!--/va-fonts-->\n?", re.S)
CODE = re.compile(r'<pre class="code"([^>]*)>(.*?)</pre>', re.S)


def pick_style(asked):
    """The theme to use. auto alternates, remembered in a small file outside the skill."""
    themes = sorted(p.stem for p in (HERE.parent / "assets/themes").glob("*.css"))
    if asked in themes or asked == "none":
        return asked
    if asked not in ("", "auto"):
        sys.exit(f'data-style="{asked}" is not one of: {", ".join(themes)}, auto, none')
    memo = pathlib.Path(os.environ.get("XDG_STATE_HOME") or pathlib.Path.home() / ".local/state") / "visual-answer/last-style"
    try:
        last = memo.read_text().strip()
    except OSError:
        last = ""
    style = themes[(themes.index(last) + 1) % len(themes)] if last in themes else themes[-1]
    try:
        memo.parent.mkdir(parents=True, exist_ok=True)
        memo.write_text(style)
    except OSError:
        pass  # a read-only home only costs the rotation
    return style


def code_block(m):
    label = re.search(r'data-label="([^"]*)"', m.group(1))
    lines = html.unescape(re.sub(r"</?code[^>]*>", "", m.group(2))).strip("\n").split("\n")

    def words(line):  # a word stays whole when a long line wraps
        return "".join(f'<span class="cb-w">{html.escape(t)}</span>' if t.strip() else t for t in re.split(r"(\s+)", line)) or " "
    rows = "".join(f'<span class="cb-l">{words(x)}</span>' for x in lines)
    return (f'<figure class="code"><figcaption><span>{label.group(1) if label else ""}</span>'
            f'<button type="button" class="cb-copy">複製</button></figcaption><pre><code>{rows}</code></pre></figure>')


def dress(text):
    """Theme, fonts, code blocks, light/dark button. Returns the page and the CSS for va-base."""
    assets = HERE.parent / "assets"
    css = (assets / "base.css").read_text(encoding="utf-8")
    root = ROOT.search(text)
    if not root:
        return text, css, "no <html> tag"
    had = STYLE.search(root.group(1))
    style = pick_style(had.group(1) if had else "auto")
    attrs = STYLE.sub("", root.group(1)) + f' data-style="{style}"'
    text = text[:root.start()] + f"<html{attrs}>" + text[root.end():]
    text = TAIL.sub("", FONTS.sub("", text))
    if style != "none":
        theme = (assets / f"themes/{style}.css").read_text(encoding="utf-8")
        css = "@layer base,modules,theme;\n" + css + (assets / "modules.css").read_text(encoding="utf-8") + theme
        text = CODE.sub(code_block, text)
        fonts = re.findall(r"\S+:wght@[\d;]+", theme.split("*/")[0]) + ["JetBrains+Mono:wght@400;600"]
        link = "&".join("family=" + f for f in fonts)
        text = text.replace('<style id="va-base">', '<!--va-fonts--><link rel="preconnect" href="https://fonts.googleapis.com">'
                            f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{link}&display=swap"><!--/va-fonts-->\n<style id="va-base">', 1)
        tail = "<!--va-tail-->" + (assets / "tail.html").read_text(encoding="utf-8") + "<!--/va-tail-->\n"
        at = text.rfind("</body>")
        text = text[:at] + tail + text[at:] if at >= 0 else text + "\n" + tail
    return text, css, style


DRAW = """
([i, size]) => {
  const fig = document.querySelectorAll('figure[data-chart]:has(script[type="text/x-plot"])')[i];
  const code = fig.querySelector('script[type="text/x-plot"]').textContent;
  const width = Math.floor(fig.clientWidth);
  if (width < 200) throw new Error('the figure is only ' + width + 'px wide');
  const el = new Function('Plot', 'd3', 'width', 'small', code)(Plot, d3, width, size === 's');
  if (!(el instanceof Element)) throw new Error('the code did not return an element');
  fig.append(el);
  for (const svg of el.matches('svg') ? [el] : el.querySelectorAll('svg')) {
    if (svg.getAttribute('font-size') === '10') svg.setAttribute('font-size', '12');  // Plot's default is too small
    svg.setAttribute('role', 'img');
    svg.setAttribute('aria-label', fig.dataset.chart);
  }
  // The same chart is in the page once per size, so ids must differ between the copies.
  if (/ (?:d|[xyr]|[xy][12]|c[xy]|width|height|points|transform)="[^"]*NaN/.test(el.outerHTML)) { el.remove(); throw new Error('the drawing contains NaN; check the data and field names'); }
  const ids = [...el.querySelectorAll('[id]')].map(e => e.id);
  let out = el.outerHTML;
  el.remove();
  for (const id of ids) out = out.replaceAll(`id="${id}"`, `id="c${i}${size}-${id}"`).replaceAll(`#${id})`, `#c${i}${size}-${id})`).replaceAll(`href="#${id}"`, `href="#c${i}${size}-${id}"`);
  return out;
}
"""


def charts(path):
    text = path.read_text(encoding="utf-8")
    found = [m for m in CHART.finditer(text) if SOURCE.search(m.group())]
    if not found:
        print("charts: none")
        return 0
    # The drawn copies go before measuring, so an old chart cannot hold its figure open.
    path.write_text(DRAWN.sub("", text), encoding="utf-8")
    drawn, failed = {}, {}
    try:
        with chromium(cache_home("visual-answer")) as browser:
            for size, width in SIZES:
                page = browser.new_page(viewport={"width": width, "height": 900})
                page.goto(path.as_uri(), wait_until="load")
                page.evaluate("document.fonts.ready")
                try:
                    for lib in LIBS:
                        page.add_script_tag(url=lib)
                except Exception:
                    raise Unavailable("the chart library could not be downloaded from cdn.jsdelivr.net") from None
                total = len(found)
                for i in range(total):
                    try:
                        drawn.setdefault(i, []).append(f'<div class="va-{size}">{page.evaluate(DRAW, [i, size])}</div>')
                    except Exception as e:
                        failed[i] = str(e).splitlines()[0][:200]
                page.close()
    except BaseException:
        path.write_text(text, encoding="utf-8")
        raise

    index = iter(range(len(drawn) + len(failed) + 1))

    def fill(m):
        if not SOURCE.search(m.group()):  # a hand-drawn figure
            return m.group()
        i = next(index)
        if i in failed or i not in drawn:
            return m.group()
        svg = "<!--va-chart-->" + "".join(drawn[i]) + "<!--/va-chart-->"
        return SOURCE.sub(lambda s: s.group() + svg, m.group(), count=1)

    clean = path.read_text(encoding="utf-8")
    path.write_text(CHART.sub(fill, clean), encoding="utf-8")
    for i, why in failed.items():
        print(f"chart {i + 1}: failed: {why}")
    print(f"charts: drew {len(found) - len(failed)}/{len(found)}")
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page")
    ap.add_argument("--artifact", action="store_true", help="leave Mermaid to the Artifact host")
    args = ap.parse_args()
    path = pathlib.Path(args.page).resolve()
    text = path.read_text(encoding="utf-8")
    text, base, style = dress(text)
    text, n = BASE.subn(lambda m: f"{m.group(1)}\n{base}{m.group(2)}", text, count=1)
    if n:
        # Headings inside scripts and comments are not page text.
        chunks = re.split(r"(<script\b.*?</script>|<!--.*?-->)", text, flags=re.S)
        text = "".join(c if i % 2 else HEADING.sub(clauses, c) for i, c in enumerate(chunks))
        path.write_text(text, encoding="utf-8")
    marked = text.count('class="va-c"')
    if marked:
        print("headings: clauses are wrapped in <span class=\"va-c\">; when you edit one, match that markup")
    print(f"base CSS: added, style: {style}" if n else 'base CSS: MISSING, put <style id="va-base"></style> before your own <style>')
    bad = charts(path)
    if not args.artifact:
        spec = importlib.util.spec_from_file_location("render_mermaid", HERE / "render-mermaid.py")
        mermaid = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mermaid)
        bad |= mermaid.main([str(path)])
    return bad or (0 if n else 1)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Unavailable as e:
        print(f"NOT DRAWN: {e}\nReplace any chart with a table or hand-written SVG; the figure is empty as it is.")
        sys.exit(2)
