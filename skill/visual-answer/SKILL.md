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

Three steps, in this order: **the text**, then **a form for every passage**, then **a theme**. A later step
never costs an earlier one: a form may shorten wording but keeps the reasoning, and a theme changes
neither words nor modules. The reader should finish each passage having learned something.

Request: `$ARGUMENTS`

## 1. What to work from

- **A request**: gather the real material for it (files, output, data, this session).
- **Nothing, or a pointer to something already written** (「這內容」, a file): that text is the material. With
  nothing, it is your last substantive reply. Skip progress notes, status lines,
  messages to other agents, and this skill's own delivery message. Words after the command narrow
  it (「只要第二段」). If there is no such reply, ask in one line what to turn into a page.

  The user asks for this because that reply was hard to take in, so reorganise it, don't
  transcribe it: what matters to them first, the rest where it is needed or folded. Keep every
  conclusion, number, caveat, source and open question, and keep what was a list or a table easy to
  scan. Add no new findings. A short gloss of a term, or arithmetic on the numbers given and
  marked as yours, is fine. If something was wrong, correct it, and say so
  on the page and in the terminal. Before you correct a figure, check that yours is about the same
  thing; if the material can't settle it, keep the original and leave your doubt for the terminal.

## 2. What the reader gets

1. Read `${CLAUDE_SKILL_DIR}/references/reader.local.md` (the user's profile; if missing, follow
   `references/setup.md` first). Settle three things: what this reader wants to learn or decide,
   the so-what, and what they won't care about.
2. If answering is the page's whole job, follow `references/form.md` instead of steps 3 to 5 here. Otherwise read
   `references/content.md` for what this kind of content must answer.
3. **Write the whole text first**, to `text.md` in a temporary folder, as you would explain it to this
   reader in chat. Pick the points that serve the three things above, then write them out:
   - Say why, and what follows from it. Each sentence should connect to the one before; a row of
     conclusions with the reasons left out reads as nonsense to someone who wasn't there.
   - Introduce a thing before using its name. Give the concrete case (「假設你只是想改其中一項」)
     beside the general rule.
   - A reader loses the thread where a word or a mark is used before it is defined, and where something
     changes without a stated cause.
   - Section headings are the questions this reader would ask, or plain names. A clipped claim
     (「混進一條，整份改不動」) is not a heading.
4. **Read it back.** For each section: what does it claim, why is that so, what does the reader gain?
   Where nothing is gained, cut. What you are unsure about goes in a closing 「可能有興趣」 fold, or
   becomes a one-line question in the terminal reply.
5. **If the text explains something this reader doesn't know yet, run the reader test** in
   `references/reader-test.md`: a fresh agent says it back from the text alone, and you rewrite what came
   back wrong. You can't find these places yourself. It takes about two minutes.

## 3. A form for every passage

Read `references/modules.md`: a kit of forms by what a passage does, pictures, things to operate, and
the themes. Work through `text.md` in order and give each passage its form. Density means what
the reader gets from a passage, not how much is on the screen: don't spread one thought over a
large picture, and don't stack boxes with nothing in them.

The reader came to read. Controls, copy buttons and big pictures are there when they help with
this content, not because the last page had them. Skip outside design guidance here; it asks for a
striking first screen and headline claims, which cost these pages their text. For an Artifact, the
hosting rules are in the `pages` topic of the claude-artifacts `guide` tool; ignore the design part it returns.

**A series** (repeat updates on one subject) keeps its theme and forms so pages can be compared; write
text and data from scratch, and check that no old date or number is left behind.

## 4. Build, check, look

1. Write one HTML file: `<html lang="zh-Hant" data-style="…">`, `<style id="va-base"></style>` before your own
   `<style>`, then `<header><div class="w">` with `h1` and an opening paragraph, and `<main class="w">` with one
   `<section>` per heading and a `<footer>` for sources. An Artifact also gets
   `<meta name="claude:search" content="…">` after the title: two plain sentences on what the page is. The build adds the module and theme CSS, fonts, code
   blocks and the light/dark button; your own CSS holds only what is special to this page.
2. A plain statistical chart can be drawn by `scripts/build-page.py` from Observable Plot code as static
   SVG (its header has the format). Mermaid in `<pre class="mermaid">` suits connections, ≤ ~15 nodes.
   Anything the reader can change, or whose labels need care, is hand-written HTML and SVG.
3. Run both, adding `--artifact` if it will be published as one:
   `uv run ${CLAUDE_SKILL_DIR}/scripts/build-page.py <file>`, then
   `uv run ${CLAUDE_SKILL_DIR}/scripts/check-page.py <file> --look <png in a temporary folder>`.
   Exit 2 means no usable browser, with the reason: replace charts with a table or hand-written
   SVG, skip the check, and tell the user why.
4. **Look at every picture it lists** (desktop, phone). Is anything covered, cramped or oddly empty?
   Can you tell rules, steps and warnings apart without reading? Compare with `text.md`: is a reason or
   caveat gone? If something can be operated, operate each state once in a browser
   (`scripts/pw_browser.py` has the launcher). Fix it all in one pass; look again only if that changed the layout.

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
  closing summary. Each fact once: text beside a chart or in a
  module adds to it.
- Write for someone who has forgotten the background. Explain a name or term in a few words the
  first time it matters, or leave it out. Don't expose field names, scores or error codes unless
  the reader must type them or they are the question.
- Judge, in the second person, in plain Taiwan Traditional Chinese (or the user's language).
  No 賦能、綜上所述、值得注意的是、進行優化.
- Leave out what the reader profile lists as unwanted, unless it is the very thing asked about.

## 7. Honesty

- No invented numbers; no real data, no chart. Illustrative values are marked 示意.
- Sources that contradict each other: say so once, where it matters, and how to settle it.
- Mark an inference once, lightly. If the headline itself is your reading of the data, one small
  line under it says what it rests on.
- A caveat sits beside the claim it affects. Method, source and date: one line at the end, unless
  the page is about a test or an evaluation, where how it was done is part of the answer.
- If part of the request couldn't be done, say so where it matters.
