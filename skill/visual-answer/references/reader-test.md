# Reader test: let someone who didn't write it say it back

You know what you meant, so you can't see where your text doesn't say it. A fresh agent that gets only
the text can. In trials it found the passages a real reader had failed on, and a small model did this
better than a strong one: the strong one quietly supplied the intended meaning.

## When
The text explains something this reader doesn't know yet: a mechanism, a method, a chain of
reasoning, a worked example. Not for lists, status reports or a page they mostly look things up in.

## How
1. Make sure `text.md` holds everything the page will say, with each figure described in brackets: what is
   drawn, how each item is marked. Copy it alone to an empty folder under a neutral name.
2. Start one fresh agent on the smallest model you can choose, without this conversation. In a tool
   without subagents, use a new non-interactive session. If neither exists, do the task below
   yourself, sentence by sentence, and don't claim a reader test.
3. Give it this, and nothing about what you suspect:

```
Read only this file: <path>. It is the text of an explanation; brackets describe a picture you cannot
see. Open no other file and search nothing. You are the reader it was written for: <who, in a few words>,
new to this subject. If you know the subject, don't use that knowledge: take each sentence only as
written, plus what came before it.
For every section, in order, answer in <language>:
1. Say it back: what it claims and why, 2-4 sentences. For every figure or row: what each marking
   states, about what, and what made it differ from the one before.
2. Guesses: each place where the page doesn't say it and you had to guess, or where the words allow a
   second reading. Quote the words, give both readings, say which a first-time reader takes first.
   No matters of taste, no topics you would merely like to know more about.
End with at most 5 guesses that would stop a reader from following, worst first; none is a fine answer.
```

## What to do with the answer
- **Compare what it said back with what you meant.** Anything said back wrongly, reversed or as "I
  assume" is rewritten: define the word or mark where it first appears, or give the cause of the change.
- **Of the guesses, fix** contradictions, words with two readings, and steps with no stated cause.
  It will always list something, so a list is not a failure; leave out requests for more detail.
- One round. Its judgement is about the text, not the facts: check those yourself.
