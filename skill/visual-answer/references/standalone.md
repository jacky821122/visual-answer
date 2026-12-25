# standalone — deliver a self-contained HTML file

Use when no tool in this session publishes Artifacts, or the user asks for a file.

## Delivery
- One `.html` file named `YYYY-MM-DD-<slug>.html`. Folder, first match wins: one the user names; the
  "HTML files go to" line in `reader.local.md`; `~/visual-answer-pages/`. Revisions overwrite it.
- Reply with the takeaway and the absolute path. Don't try to open a browser.
- iPhone file previews run no JavaScript and may be offline: the page must read fully without
  either. A page that needs scripts has to be opened in a browser; say so.

## What the file needs
- `<!doctype html>`, `<html lang="zh-Hant">` (or the page's language), `<meta charset="utf-8">`,
  `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">`, a
  `<title>`, and an explicit background and text colour on `body`.
- A side gutter of at least 16px and no sideways page scroll at 375px; a wide table scrolls in its
  own `.scroll` box.
- Everything inline. Allowed from outside: a Google Fonts stylesheet with a full fallback stack,
  and scripts from `cdn.jsdelivr.net/npm/` or `cdnjs.cloudflare.com` at an exact version.
- `build-page.py` also turns Mermaid blocks into SVG here. To redraw, edit the source kept inside
  the figure and run it again.

## Tables that grow
A run, item or day per row, or too wide for the column: `max-height:75vh; overflow:auto` on the
wrapper and a sticky header. A long notes column is clamped to two lines and opens on click of
that cell. A table of fixed length is shown whole.
