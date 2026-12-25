# visual-answer

A Claude Code skill that turns an answer into a well-designed page — explanations, recaps,
diagnoses, comparisons and data reports — only when explicitly asked. It publishes a claude.ai
Artifact when that tool is available, and otherwise writes a self-contained HTML file
(default `~/visual-answer-pages/`, configurable in the reader profile), so it also works
without claude.ai.

It decides what the reader gets: the material, the reader, the order, honesty. How it looks is left
to the current Artifact design guidance, or to `skill/visual-answer/references/design.md` where that isn't available, so
the skill works in any agent. Scripts handle what is the same on every page: theme states,
Chinese typesetting, static charts, technical checks.

## Install

```bash
git clone https://github.com/jacky821122/visual-answer.git ~/visual-answer
ln -s ~/visual-answer/skill/visual-answer ~/.claude/skills/visual-answer
```

**If you are an agent doing this install:** after linking, ask the user in one line whether to
set up their reader profile now. If yes, follow `skill/visual-answer/references/setup.md` — a
light pass over their memory index and working directory, then a draft for them to approve.
If the install skips this step, the skill asks once on first use.

The profile lives in `references/reader.local.md` (git-ignored, read in preference to the
template `reader.md`). To create it by hand instead:

```bash
cp ~/visual-answer/skill/visual-answer/references/reader{,.local}.md
```

Use: `/visual-answer` alone turns the last reply into a page; `/visual-answer <topic>`, or ask "做成頁面 / 畫圖說明 / recap 成頁面".

## Layout

In `skill/visual-answer/`:

- `SKILL.md` — workflow, writing & honesty rules
- `references/` — `content.md` (what each kind of content must answer); `form.md` (fill-in pages);
  `reader.md` (reader-profile template; your own copy lives in `reader.local.md`);
  `setup.md` (profile bootstrap); `standalone.md` (HTML-file delivery);
  `design.md` and `frontend-design/` (design guidance for agents without the Artifact tools)
- `assets/` — `base.css` (correctness only, no look); `form.html` (working fill-in page)
- `scripts/` — `build-page.py` (base CSS, charts and diagrams to SVG), `check-page.py`

Acceptance testing used blind re-creations of real pages; those cases contain private data and
are not published.

## Credits

Ideas adapted (no code copied) from
[unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky (CC BY 4.0),
[impeccable](https://github.com/pbakaus/impeccable) (Apache-2.0),
[answer-me-with-html](https://github.com/QingYunA/answer-me-with-html) (MIT),
[visual-explainer](https://github.com/nicobailon/visual-explainer),
[html-artifacts](https://github.com/dogum/html-artifacts) and
[archify](https://github.com/tt-a1i/archify).

`skill/visual-answer/references/frontend-design/guide.md` is a copy of Anthropic's
[frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) skill,
Apache License 2.0 (`LICENSE.txt` beside it).

## License

MIT — see [LICENSE](LICENSE).
