# Modules: a form for what each passage does

Go through the finished text passage by passage and ask what it does for the reader. Give it the form
that shows that, so the page can be scanned: a rule looks like a rule, a step like a step. This is a
kit to draw from, not a list to use up. Plain paragraphs carry the reasoning between the modules,
and a page where everything is a card has no emphasis left. When nothing here fits, build what does.

| The passage | Form | Markup |
|---|---|---|
| defines two or three things that recur | filled cards, one accent each, used for that thing all through the page | `.two` or `.three` > `.card.a` / `.b` / `.c` |
| says what passes from where to where | one-line path | `p.flow` > `span`, `i`, `span` |
| reasons in several steps to one conclusion | numbered cards, key sentence in `strong`, the why in a second `p`; for conditions that hold side by side, the same as `ul.chain` without numbers | `ol.chain` > `li` > `h3`, `p`, `p` |
| is a procedure or a sequence in time | line with dots | `ol.steps` > `li` > `h3`, `p` |
| is a rule that must not be broken | strongest box, once or twice a page | `aside.call.rule` > `h3`, `p` |
| warns, or says what to remember | tinted box, placed where it applies | `aside.call.warn` (`.call.good` for good news) |
| sets before against after, or two ways | pair of cards, the dropped one muted | `.two` > `.card.off`, `.card.a` |
| answers "is this broken?" or a common mistake | question, explanation, fix | `.qa` > `article` > `h3`, `p`, `p.do` |
| tells the reader which way to go by situation | situation small, answer large | `.two` > `.card.pick.a` > `p`, `h3`, `p` |
| introduces many items, each judged on its own | item entry, below | `.items` > `article.item` |
| compares options on the same few questions | table | `.tbl` > `table`, numbers in `td.num`; the reader can click a row to mark it. Good for positions, specs and results too. Add `.stack` when a column holds sentences, so a phone shows each row as a block (`data-l="價格"` labels a cell) |
| shows a structure, a mechanism or data | figure | `figure.fig` > `svg`, `figcaption` |
| is a command, config or code to copy | code block with line numbers and a copy button, made by the build | `<pre class="code" data-label="where to run it">` |
| few readers need | fold | `details` > `summary` |

Inside text: `strong` for the sentence that matters, `mark` for the one idea a section turns on,
`<b class="a">` for a thing that has an accent, `.no` / `.ok` for outcomes, `.chip` for a short status.

## Item entry
Dense and quick to scan: name, status and value on one line, then one passage of judgement, then
the good and the catch side by side when both exist. Leave a box out if there is nothing real to say.
```html
<article class="item"><!-- .top-pick for the ones you recommend first -->
  <img src="..." alt=""><!-- its own cover, if there is one -->
  <div class="top"><div><h3>名稱</h3><div class="chips"><span class="chip good">首次降到這個價</span><span class="chip">繁中，好評 95%</span></div></div>
    <p class="val"><b>$292</b>原價 $488</p></div>
  <p>What it is, why it suits this reader, and which edition to take.</p>
  <div class="pc"><p><b>好在哪</b>…</p><p class="bad"><b>要注意</b>…</p></div>
</article>
```
Many groups get a row of links at the top: `nav.jump` > `a[href="#group"]`.

## Pictures
- A thing with a picture of its own (a game or book cover, a product, a screen, a logo) is shown with
  that picture or with none. Never draw a stand-in for it. Fetch it, shrink it to the size shown and
  put it in the page as a `data:` URI; keep the page under about 3 MB.
- Draw what has no picture: structures, flows, mechanisms, data. Labels sit in place, and phone and
  desktop each get a drawing that reads at that width. Colours come from the theme (`var(--a)`,
  `var(--ab)` for its tint, `--s`, `--l`, `--ink`, `--mu`, `--no`, `--ok`), never as literal values. So don't
  name a colour or a shade in the text (「黑線」「深色格子」): it differs between light and dark.

## Something to operate
Good when trying it explains better than reading: a condition to switch, a value to move, a cause to
remove. Look for such a place in every explanation; skip it if the sentence already does the job.
- `form.demo`, with the controls and the result in one frame, both visible on a phone. Everything
  that changes the result sits before it.
- It starts in the state that makes the point, and the text around it stands without it.
- Fixed states need no script: put every result in `.outs` > `.out.bad` / `.out.good` and show one with
  `.demo:has(#x:checked) .r1{visibility:visible}`. The space is kept, so nothing jumps.
- Results side by side stay side by side on a phone when they are short numbers (`.nums` > `div` > label, `b`).
- A list to choose from: select all and clear, the total in view while ticking, no second list after the result.
- Copying an answer back belongs where an agent acts next. If the reader acts on their own, leave it out.

## Themes
`modern`: sans headings, a full-colour header, filled cards. `classic`: serif headings with a side bar,
warm ground, white cards with a coloured edge. The default is `auto`: the build
alternates, so pages in a row don't look alike. Name one only when the subject clearly calls for it (a
product or a live status: `modern`; a long explanation or a look back: `classic`), or when the page
belongs to a series. To give a page its own colour, set `--a` (and `--b`, `--c`) on `:root` as
`light-dark(…, …)`; tints follow. "換成書卷" from the user means changing `data-style` and building again.
A new theme is one file in `assets/themes/`: copy one, change tokens, type and borders, no layout.
