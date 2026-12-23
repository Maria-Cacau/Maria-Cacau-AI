---
name: evidence
description: 'Produces the evidence of a Maria Cacau PR — renders the changed Qt widgets offscreen into images or a GIF, and says what its EVD page has in particular; the steps are in the pr-evidence skill of kings-workspace. Use when a code PR needs its evidence, and when the user says "gera a evidência", "cria a EVD", "faz o print do componente", "evidência do PR", "make the evidence for this PR", "put this screenshot in the PR". Real customer data never goes into an evidence page or a PR, not even when the user asks: the screenshot is redone with made-up data. Not for PRs with no evidence of its own (they take the `no-evidence` label; rule in Maria-Cacau-Docs, workflow/evidence.md).'
---

# Evidence of a Maria Cacau PR

The steps are the ones of the `pr-evidence` skill of `kings-workspace` (KingsAI): capture, look at every image,
publish the page directly, and the user reviews and approves it there. Here is how this app is captured and what
its pages have in particular.

## Render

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

## The page

- `title` in Portuguese: `<Component> — <what it shows>` (e.g. `DS Status Bar — rodapé com status`); the body too
- `item`: the `KTK-<n>` of the PR
- The link goes in the PR under `## Evidências`, as `[EVD-<n>](<link>)`
- The base, its columns and statuses are in the board profile (`KINGS_BOARD`). The user's **Aprovada** turns the
  PR's evidence check green; the check itself fills the `PR` column
