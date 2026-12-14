---
name: app-driver
description: Uses the Maria Cacau desktop app the way a person would, with no window on the user's screen — opens it, sees what is on it, clicks, types, reads, watches and replaces the backend requests, records GIFs and compares two versions. Use after any change to the app's behaviour or screens and before its PR, to reproduce a bug, to check real data, to explore a flow, and when the user says "testa no app", "usa o app", "mexe no app", "valida no app", "vê no app se funciona", "confere com os dados reais", "o que acontece se a planilha falhar?", "test it in the app", "drive the app".
---

# Use the app

`tools/driver`, in the Maria-Cacau-App repository, opens the app and takes commands. The app stays
open between them: look, decide, act, look again. There is no script and no fixed scenario — go
wherever the question takes you. Using it needs no permission from the user.

The driver's `README.md` is the reference for every command. [What is already known about the
app](references/app-facts.md) saves finding it out again: read it first, and add to it what you
discover that the screen doesn't tell.

## Start

From the root of an app worktree, with the environment of that version (`.[test]` installed):

```bash
python3 -m venv <scratchpad>/venv && <scratchpad>/venv/bin/pip install -q -e '.[test]'
<scratchpad>/venv/bin/python -m tools.driver open
```

Written `driver` below. `driver tree` lists what is visible with the id of each element; every other
command takes those ids. Finish with `driver close`.

## How to work

1. `tree`, act (`click`, `set`, `press`), read what the action answered: it says how many requests it
   caused, which ones failed and whether a dialog opened.
2. Read in text (`tree`, `read`). `shot` only when the look matters, and then open the image.
3. Check the data against its source: `requests`, then `request N`, and compare with the screen.
4. Force what doesn't happen on its own with `respond`: an error, an empty answer, a slow one
   (`--delay` with `click --no-wait`), or an edited one (`request N --save`, edit, `--body-file`).
5. Leave the happy path: wrong dates, empty fields, the same click twice, cancel, close and reopen.

What to bring back: what you did, what the app did, and what is wrong, with the request or the image
that shows it. An error you caused on purpose is not a finding.

`[sem id]` in `tree` is an interactive element with no identifier: the app needs one
(`maria_cacau/core/ids.py`). Report it, or add it when the change under way is yours.

## Real data

Made-up data is the default and answers almost everything. Use `driver open --real` when the question
is about the data itself, or when the user asks for it. It only reads: the sheet, the Meta and the
machine's files are never written, and the driver refuses to open when it can't guarantee that.

- Say in the chat that you are opening with real data, and why.
- What you see stays in the conversation with the user. **Never** in a PR, an evidence page, a
  commit, a card or a file inside a repository: names, phones, amounts, the sheet's name or its id.
- Prefer totals and counts to lists of customers, and delete any file you saved when you finish.
- Evidence is always recorded with made-up data.

## Evidence

| Need | Command |
|---|---|
| A flow | `record start flow.gif --caption "..."`, the commands, `record stop` |
| A screen | `shot screen.png` |
| Before and after | `open --session before --source <worktree of the base>` and `open --session after`; the same commands in both, `shot` each, then `compare` |
| Saving or choosing a file | `answer-file <path>` before the click |

The page itself follows the [evidence](../evidence/SKILL.md) skill.

## What it doesn't replace

The automated tests approve a PR; this is the person trying the app in dev. Something worth checking
every time becomes a test. A bug found goes back to the code, with the commands that show it.
