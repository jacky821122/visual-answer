---
name: visual-answer
description: >-
  Turn an answer into a well-designed page — a claude.ai Artifact, or a standalone HTML file
  where Artifacts aren't available — instead of a long terminal reply. `/visual-answer` alone
  turns the previous reply into a page. Also for explanations, write-ups, data, diagnosis,
  comparisons, recaps of what an agent did, and pages the user fills in to give their decisions
  back. Use ONLY when the user explicitly asks for it: invokes /visual-answer, or says things
  like "做成頁面", "用 HTML 回答", "畫圖說明", "視覺化", "做成 artifact 給我看", "給我 html 檔",
  "看不懂，畫出來", "做成頁面讓我填", "做一頁給我審核", "make it a page", "visualize this".
  Never use it on your own initiative for a normal reply.
argument-hint: "[topic, or empty to turn the last reply into a page]"
---

# visual-answer: answer with one page

This skill decides **what the reader gets**: the material, the reader, the order, honesty. The
current design guidance decides **how it looks**, and it gets full rein. Content chooses the form, so
there is no house layout and no list of parts to include or avoid.

Request: `$ARGUMENTS`

## 1. What to work from

- **A request**: gather the real material for it (files, output, data, this session).
- **Nothing**: the material is your last substantive reply. Skip progress notes, status lines,
  messages to other agents, and this skill's own delivery message. Words after the command narrow
  it (「只要第二段」). If there is no such reply, ask in one line what to turn into a page.

  The user asks for this because that reply was hard to take in, so reorganise it, don't
  transcribe it: what matters to them first, the rest where it is needed or folded. Keep every
  conclusion, number, caveat, source and open question, and keep what was a list or a table easy to
  scan. Add no new findings. A short gloss of a term, or arithmetic on the numbers given and
  marked as yours, is fine. If something was wrong, correct it, and say so
  on the page and in the terminal.

## 2. What the reader gets

1. Read `${CLAUDE_SKILL_DIR}/references/reader.local.md` (the user's profile; if missing, follow
   `references/setup.md` first). Settle three things: what this reader wants to learn or decide,
   the so-what, and what they won't care about.
2. If answering is the page's whole job, follow `references/form.md`. Otherwise read
   `references/content.md` for what this kind of content must answer. If the page ends by asking
   the reader for a decision, even one, let them answer there and copy it back: see "A few
   decisions at the end of a page" in `form.md`.
3. Settle the points and their order, as a short list and not as finished prose, so the page can be
   composed instead of poured into a column. Include only what serves the three things above. What
   you are unsure about goes in a closing 「可能有興趣」 fold, or becomes a one-line question in the
   terminal reply.
4. Mark which points are easier to see, compare or try than to read: a mechanism, a condition that
   can be switched off, a value that can move, options side by side, things to tick off. Do this for
   the whole page, not only the top.

## 3. Look

Read one source of design guidance and follow it fully, for composition, picture, type, colour and
interaction: the claude-artifacts `guide` (`pages` for the rules, `design` for the look; skip the
short Design part inside `pages`), or the Artifact tool's
`quickstart` (`intent: "other"`). Without either, the `frontend-design` skill; without that,
`references/standalone.md`. This skill adds only:

- The look comes from this subject. Ready-made looks in the guidance are a starting point to
  adapt: unrelated topics shouldn't come out as the same page, and related ones may.
- Interactive parts start in a state that already makes the point, so the page still works as a
  still picture. Nothing important hides behind hover.
- **A series** (repeat updates on one subject) keeps its look so pages can be compared. Copy the
  earlier page's `<style>` only; write the text and data from scratch, and check that no old date
  or number is left behind.

## 4. Build, check, look

1. Write one HTML file. Put `<style id="va-base"></style>` before your own `<style>`; the build
   fills it with resets, theme states and Chinese typesetting, and no look. Write colours as
   `light-dark(…, …)` tokens on `:root`.
2. Build charts and drawings by hand in HTML and SVG when the reader can change something or the
   labels need care. For a plain statistical chart, `scripts/build-page.py` can draw Observable Plot
   code as static SVG (its header has the format). Mermaid in `<pre class="mermaid">` suits
   connections, ≤ ~15 nodes.
3. Run both, adding `--artifact` if it will be published as one:
   `uv run ${CLAUDE_SKILL_DIR}/scripts/build-page.py <file>`, then
   `uv run ${CLAUDE_SKILL_DIR}/scripts/check-page.py <file> --look <png in a temporary folder>`.
   Exit 2 means no usable browser, with the reason: replace charts with a table or hand-written
   SVG, skip the check, and tell the user why.
4. **Look at the two pictures once** (desktop, phone). Is anything covered, cramped or oddly
   empty? Is the first thing you see the point? Does the lower half carry the same care as the
   top? Fix the listed issues and what you saw in one pass; look again only if that changed the
   layout.

## 5. Deliver

- **Artifact**, when a tool that publishes them exists and the user didn't ask for a file: the
  built-in Artifact tool, or the claude-artifacts server's `publish_files`. Always a plain HTML
  page, even if a Docs or Slides type is offered. The title is a short name for the subject.
- **HTML file** otherwise: `references/standalone.md` says where and how.
- **Terminal reply**: 1–3 lines with the takeaway and the link or path, plus at most one question
  about what you left out. Don't repeat the page.
- **Changes** go into the same file and the same link. If feedback sounds like a lasting
  preference, ask in one line whether to record it (「要記進讀者偏好嗎？」) and write it to
  `reader.local.md` only if they agree; never to `reader.md`, the shared template.

## 6. Writing

- Lead with what it means for the reader, end with what they should do or watch. No preamble, no
  closing summary. Each fact once: text beside a chart interprets it.
- Write for someone who has forgotten the background. Explain a name or term in a few words the
  first time it matters, or leave it out. Don't expose field names, scores or error codes unless
  the reader must type them or they are the question.
- Judge, in the second person, in plain Taiwan Traditional Chinese (or the user's language).
  Headings are as plain as the body. No 賦能、綜上所述、值得注意的是、進行優化.
- Leave out what the reader profile lists as unwanted, unless it is the very thing asked about.

## 7. Honesty

- No invented numbers; no real data, no chart. Illustrative values are marked 示意.
- Sources that contradict each other: say so once, where it matters, and how to settle it.
- Mark an inference once, lightly. If the headline itself is your reading of the data, one small
  line under it says what it rests on.
- A caveat sits beside the claim it affects. Method, source and date: one line at the end, unless
  the page is about a test or an evaluation, where how it was done is part of the answer.
- If part of the request couldn't be done, say so where it matters.
