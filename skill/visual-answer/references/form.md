# form — the reader answers on the page

The reader has decisions to make, and a page is easier than answering in chat: several questions,
or questions that need context beside them. They fill it in, often on a phone, copy the result
and paste it back into the conversation. The page is done when the pasted text alone tells you
what they decided.

## Which questions belong
- **Only what the reader alone can decide**: preference, priority, risk they accept, facts only
  they know. If you or another agent could settle it from files, logs or a test, settle it and
  don't ask. If that leaves nothing, say so in the terminal instead of building the page.
- One question decides one thing. State what changes depending on the answer, in a line or two.
- Few enough to finish in one sitting. A long list of items to review usually means you should
  judge them all and ask only about the doubtful ones; show the rest as a folded list. Deleting,
  publishing or spending still needs their yes: group the clear cases into one question.
- **Every question has your suggested answer**, with the reason in the line under the question. On a
  matter of taste, or a fact only they know, still give your best guess and say it is a guess.
  Only a blind comparison goes without, because a suggestion would sway it: say so on the page
  and hide the fill button.

## How the reader answers
- **Every question has a free-text box, always visible** (「我想說的」). Options are your guesses, and
  often none fits exactly. Words alone are a full answer; words plus an option refine the option.
  Never hide the box behind an 「其他」 choice or make an option mandatory.
- **Nothing is chosen in advance.** Mark the suggestion with a 「建議」 label; a preselected option
  makes a skipped question look like consent. 「全部照建議填」, at the top of the page, lets the
  reader accept them all in one deliberate tap and then change the few they disagree with. It
  never overwrites an answer they already gave.
- Options are short and plain, and differ in what happens next.

## Build it
Start from `${CLAUDE_SKILL_DIR}/assets/form.html`, a working page:
1. Copy it. Replace the title, intro and questions; `data-form` gets a slug unique to this page.
   `<title>` heads the pasted text, so make it recognisable.
2. Each question is a `fieldset.q` with a `legend`. Inside: radios (pick one; same `name`),
   checkboxes (pick several), a number, text field or `select`, or nothing for a words-only
   question. `value` is what gets pasted back, so write it as the reader would say it.
   `data-rec` marks the suggestion: on the radio or checkbox, `data-rec="7"` on a number, or
   `data-rec="…"` on the `fieldset` of a words-only question. A question without one is logged as an
   error, which `check-page.py` reports. `data-unit` and `data-label` describe a number in the
   pasted text. A `select` starts with an empty-value option.
3. Keep the script block unchanged, and the ids and class names it uses. It adds the free-text
   boxes, saves progress on the device and across a republish (so don't add the restore script the
   Artifact guidance offers), lists unanswered questions, and copies the answers
   (if copying is blocked, it selects the text instead).
4. Restyle through the tokens to suit the subject. The questions are the highlight; keep one
   calm accent. A page that is only a form carries its own base CSS and skips `build-page.py`. Field text stays at 16px or more and tap targets at 48px.

Needs more than this (amounts that must add up to 100, ranking)? Add a second script for the
live check, and keep the answer in ordinary inputs so the copied text still includes it.

Delivery: a form needs JavaScript, and file previews on iPhone run none. If the reader will
use a phone, publish an Artifact; if only a file is possible, tell them to open it in a browser.
In the terminal reply, give the link and say to paste the copied answers back.

## A few decisions at the end of a page

This is for answers an agent will act on. If the reader acts on their own (what to buy, where to go),
give the recommendation and no form.

A page that explains something and then asks 「要我做哪幾項？」 should not make the reader type the
answer. Such a page is built like any other (base CSS, `build-page.py`); only its last section
answers. Use one of these, never both:

- **The choices stand alone**: take the `form`, `#fill`, `#out`, `#copy`, `#status` and the script from
  `assets/form.html`, restyled to the page. The sticky bar isn't needed.
- **The choices drive a picture or a total**: one set of controls, built by hand, that changes the
  picture and the reply together. It starts at your suggestion, because the reader sees what is
  ticked and nothing is agreed until they paste it. Give it a box for their own words and a copy
  button that selects the text when copying is blocked.

## When the answers come back
- The reader's own words win over the option they picked. If the two conflict, ask.
- 「（未答）」 is not consent. Go ahead with the rest, and ask in chat only about those that block you.
- Say in a line or two what you will now do, especially where their words changed your plan.

## Common mistakes
- Asking the reader to grade work an agent could check.
- One comment box at the bottom in place of one per question.
- Background the reader needs left in the chat; or a long report with questions buried under it.
