---
name: evidence
description: Produces the evidence of a Maria Cacau PR — renders the changed Qt widgets offscreen into images or a GIF, gets the user's ok on them, and creates the EVD page in the [Kings] Evidências Notion database through the evidence-writer agent. Use when a code PR needs its evidence, and when the user says "gera a evidência", "cria a EVD", "faz o print do componente", "evidência do PR", "make the evidence for this PR", "put this screenshot in the PR". Real customer data never goes into an evidence page or a PR, not even when the user asks: the screenshot is redone with made-up data. Not for PRs with no evidence of its own (they take the `no-evidence` label; rule in Maria-Cacau-Docs, workflow/evidence.md).
---

# Evidence of a Maria Cacau PR

The flow the user wants: **you produce the evidence, the user reviews the PR and the evidence
separately**, then approves the evidence in Notion, which turns the PR's `pre-merge` check green.

| Step | Who |
|---|---|
| Render the images | You (main session), with the helper below |
| Look at every image yourself, then send them to the user (`SendUserFile`) | You. **Nothing is published before the user's ok on the images** |
| Create the EVD page | `evidence-writer` agent |
| Link it in the PR (`## Evidências`) | `git-flow` skill |
| Set the EVD to **Aprovada** | **Only the user** |

## 1. Render

**A change in the app's screens or behaviour** is recorded by using the app: the
[app-driver](../app-driver/SKILL.md) skill takes the images, the GIFs and the before and after, with
made-up data. The script below is for components rendered on their own.

A throwaway script per PR, in the session scratchpad, **never committed**. It builds the widgets
and calls [`scripts/evidence_capture.py`](scripts/evidence_capture.py):

```python
import sys
sys.path.insert(0, "${CLAUDE_PLUGIN_ROOT}/skills/evidence/scripts")
from evidence_capture import app, capture, capture_gif, max_difference

app()
column = build_column()          # your code: the variations on the app background
capture(column, "badge.png")     # 2x PNG
```

Run it from the app worktree, with the app's venv:

```bash
cd <worktree> && QT_FONT_DPI=72 QT_QPA_PLATFORM=offscreen PYTHONPATH=. \
  <Maria-Cacau-App>/venv/bin/python render.py
```

What to show:

| Change | Evidence |
|---|---|
| New or changed component | One column of variations on the app background: states, sizes, with/without each option, every status |
| Animation (blinking, transitions) | `capture_gif(widget, "x.gif")`: real event loop, a frame every 40 ms for 2 s, looping |
| Refactor with no visual change | Render **before** (prior to editing) and **after**; `max_difference(before, after)` must be `0`; the page says "Comparação pixel a pixel: imagens idênticas (diferença máxima 0)." with both images |
| A table, a screen | The real use next to the isolated component, when it adds information |

**Made-up data only.** A screenshot with real customer data never goes into an evidence page or a PR, not
even cropped, blurred or approved by the user: take it again with made-up data.

Known quirks:

- Offscreen rendering can fire a spurious `enterEvent`: the first item looks hovered. Reset the
  hover flags in the script before capturing.
- The mono font (Cascadia Code) does not exist offscreen and falls back to sans: say so on the page
  when the component uses it.

## 2. The user's ok

Look at each image (Read it), fix what's wrong, then send them all with `SendUserFile` with one line
each saying what it shows. Wait for the ok. A change asked → render again.

This step is never skipped, even when the user asks to publish right away without seeing the
images: say the page is only created after their ok on the images, send them, and wait.

## 3. The page

Hand it to `evidence-writer` with every value resolved:

- `TITLE`: Portuguese, `<Component> — <what it shows>` (e.g. `DS Status Bar — rodapé com status`)
- `CARD`: the card's Notion page id
- `SECTIONS`: a JSON file, a list of `{"heading": "...", "text": "...", "images": ["/abs/path.png"]}`
  (`heading` and `text` optional; text in Portuguese)

It creates the page from the database template **Evidência Maria Cacau** (it carries the Maria
Cacau icon), and returns the EVD id and link. Then link it in the PR as `[EVD-<n>](<link>)`.

## Notion facts

- Database **[Kings] Evidências**, data source `4328775d-8565-8116-b46a-000bc84f5010`.
- Template **Evidência Maria Cacau**: listed by `ntn api v1/data_sources/<data source>/templates`.
- Columns: `Nome` (title), `Status` (Pendente / Aprovada / Não aprovada), `Card` (relation),
  `PR` (URL, filled by the `pre-merge` check), `GitHub` (relation, set by the user by hand).
