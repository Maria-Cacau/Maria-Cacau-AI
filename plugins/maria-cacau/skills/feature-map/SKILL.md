---
name: feature-map
description: Documents what the Maria Cacau app does and what must be built, in Notion, always in the same format — the living page of a feature (problem, rules, flow, screens), its test scenarios with the drawing of each path, and the board cards (prototype, design system, implementation, bug, study, task). Use BEFORE writing any of these in Notion, and when the user says "documenta a feature", "cria os cenários de teste", "cria o card", "quebra esse épico em cards", "atualiza a página de Produtos", "manda os cenários pro Notion", "create the card for this", "map this feature". Not for evidence pages (evidence skill) or PRs (git-flow skill).
---

# Feature map

Content is decided here, in a local JSON file. Writing it in Notion is mechanical and goes to the
`notion-operator` agent, which runs [`scripts/mc_notion.py`](scripts/mc_notion.py). Never build these
pages by hand or through the connector: it costs more and each page comes out different.

| What | Where | Lives for |
|---|---|---|
| **Feature** | `[MariaCacau] Features` | As long as the app has it. Only what is true today |
| **Test scenario** | `[MariaCacau] Cenários de teste` | With its feature |
| **Epic** | `[Kings] Features`, template Épico | One delivery. At the end its rules move to the feature |
| **Card** | `[Kings] Tasks` | One step of an epic, or a loose task |

## A feature and its scenarios

1. **The problem**, from the user: who suffers, and from what. Not from the code. Missing → ask
2. **The flow**, with the `user-flow` skill of KingsAI. The user approves it before any scenario
3. **The scenarios**, from the `scenario-analyst` agent, on purpose without the code. Give it one file
   with the problem, the rules and the screens. Then compare its list with the app: covered, missing
   test, or **the app doesn't do it**
4. Show the user one list, with the open questions. **Nothing goes to Notion before their ok**
5. Write `feature.json` ([format](references/formats.md)) and hand `push` to `notion-operator`

A new scenario enters as Proposto. Status and Ativo belong to the user; the script never changes them.
Scenarios test what the user does and what the screen shows, never the quality of the spreadsheet data.

## A card

1. Pick the kind: prototype, design system, implementation, bug, study or task. Screen work is three
   cards, in that order. An implementation that doesn't fit one reviewable PR is split by **something that
   can be seen working**, never by layer
2. Write `card.json` with the sections of that kind ([format](references/formats.md#cards))
3. **An open question blocks the card**: it goes in `questions`, and no agent starts it until the user
   answers. Never guess to fill a section; a section with nothing to say is left out
4. Show the user, then `card` through `notion-operator`

The script checks the sections and writes the body; the card itself is created by `board.py`, of the
`kings-workspace` plugin, which gives it the icon of its project's page and refuses an open card with the same title.

## Pictures

- **One large picture**, of the main screen, at the top of an epic, a prototype or an implementation card
- **The other states in toggles**, each with its table and its picture right below
- **Several pictures** side by side, always with a caption, always inside a toggle
- A design system card: one toggle per piece, with the picture, how it is used and how it behaves
- A card whose screen has a prototype shows the prototype. Never only a link to another card

## When something ends

Card done → its delivery table is filled (PR and evidence) **before** it is closed;
which done status it takes is the rule of the board profile (`KINGS_BOARD`). Epic done → the rules
that changed go to the feature page, in the same conversation.
