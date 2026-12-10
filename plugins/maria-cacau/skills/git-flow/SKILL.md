---
name: git-flow
description: The git flow of the Maria Cacau repositories (Maria-Cacau-App, Maria-Cacau-Actions and the modules to come) — branch names, PR title, PR body, labels, evidence, who merges. Use BEFORE any git or GitHub action in a Maria-Cacau repo, and when the user says "abre o PR", "cria a branch", "sobe isso", "confere o PR 105", "o título do PR tá certo?", "arruma as labels", "apaga as branches mergeadas", "open the PR", "check this PR", "fix the PR title". Decides the content here; hands the execution to the pr-operator agent (PRs) or the git-operator agent (branches, commits, cleanup).
---

# Maria Cacau git flow

Every rule below is checked by [`scripts/check_pr.py`](scripts/check_pr.py). When a rule here and
the script disagree, the script is the contract: fix this page or the script in the same PR.

## Who does what

| Step | Who |
|---|---|
| Decide title, body, labels, branch and base | **You** (main session), with this page and the card/evidence in hand |
| Show the plan and get the user's ok | **You**. Nothing reaches GitHub before the ok |
| Create the branch, commit, push, delete merged branches | `git-operator` agent |
| Open the PR, edit title/body/labels, audit a PR | `pr-operator` agent |
| Merge a PR | **Only the user**, or the agent when the user asks for that merge explicitly. A PR to `main` is never merged without the user |

The agents run on a small model: give them **every value resolved** (repo, numbers, exact title,
exact body, labels). They decide nothing and stop on anything unexpected.

## Branches

| Branch | What it is | Created from | PR goes to |
|---|---|---|---|
| `main` | Production | — | — |
| `develop` | Integration | `main` | `main` (release) |
| `epic/<name>` | A larger stream of work (e.g. `epic/design-system`) | `develop` | `develop` |
| `feature/<name>` | New behaviour | the base it will go back to (`develop` or an `epic/<name>`) | that base |
| `fix/<name>` | Bug fix | same as feature | that base |
| `refactor/<name>`, `docs/<name>` | No behaviour change / docs only | same as feature | that base |
| `ci/<name>` | Workflows, CI, repo config | `main` | `main` |
| `release/X.Y.Z` | Opened by the release workflow | — | `main` |

- `<name>` is **kebab-case**, lowercase, short: `ds-badge-dot`, `pre-merge`. Design system work
  uses the `ds-` prefix.
- `develop/<name>` is impossible (ref conflict with `develop`): use `epic/<name>`.
- Merged branches are deleted automatically (repo setting). Leftovers: `git-operator` cleanup.

## PR title

```text
[KTK-<n>] <Type> - <Area>: <text>
```

- `KTK-<n>`: the card on the Notion board. **Always present.** No card yet → ask the user; never
  invent one.
- `<Type>`: `Feature`, `Fix`, `CI`, `Docs` or `Refactor`.
- `<Area>`: optional, Title Case (`Design System`). CI PRs usually have none.
- `<text>`: Portuguese, lowercase start, no final period, what the PR delivers
  (`badge usa o DSDot`, `pre-merge com check de evidência`).

Examples: `[KTK-148] Feature - Design System: badge usa o DSDot`,
`[KTK-137] Fix - Design System: ponto e cantos do badge`, `[KTK-143] CI - pre-merge com check de evidência`.

**Release type** — only in repos whose `pre-merge.yml` passes `pr-title: true` (the future
modules): `[KTK-<n>][MINOR] <Type> - ...` with `MAJOR`, `MINOR`, `PATCH` or `NONE`. Maria-Cacau-App
has it **off**: never put the bracket there. The script reads the repo and tells which applies.

## PR body

Use the repo's `.github/pull_request_template.md`, filled — never an empty heading or a leftover
`<!-- -->` instruction as the only content:

```markdown
## Infos

| Tipo | Link |
|---|---|
| Card | [KTK-148](<card link>) |

## Overview

<1-3 sentences: what changes and why>

## Ajustes feitos

- <one bullet per change>

## Evidências

[EVD-16](<evidence link>)
```

- `Card` must be the **same** `KTK-<n>` as the title. No `closes`, no status column.
- `## Como testar` and `## Notas para o review` are optional: add only with real content.
- Text in Portuguese. End with the Claude Code footer the session's attribution rules ask for.

## Labels

| Title type | Labels |
|---|---|
| Feature | `enhancement` |
| Fix | `bug` |
| Refactor | `enhancement` |
| Docs | `documentation` |
| CI | `CI-CD` (+ `no-evidence`, see below) |

Plus `design-system` when the area is Design System. Labels that don't exist in the repo are
never created by the agents: tell the user.

## Evidence

- Every code PR links its evidence page (base **[Kings] Evidências** in Notion) under
  `## Evidências`, as `[EVD-<n>](<link>)`. The `pre-merge` check fails the PR until that evidence
  is **Aprovada**; approving it in Notion turns the check green within seconds.
- Label `no-evidence` only for **CI** and **Docs** PRs, which have nothing to show.
- The evidence page itself is created by the user (or with them); the agents only link it.

## Flows

**Open a PR**
1. Resolve: repo, base (table above), head branch, card, evidence link, title, body, labels.
2. Write the draft to a temp JSON (`title`, `body`, `labels`, `base`, `head`) and run
   `python3 "${CLAUDE_PLUGIN_ROOT}/skills/git-flow/scripts/check_pr.py" --repo <owner/repo> --draft <file>`. Fix every `FAIL`.
3. Show the user title, labels, base and the body. Wait for the ok.
4. Branch not created/pushed yet → `git-operator` (`create-branch`, then `commit-push`).
5. `pr-operator` with `ACTION: open` and the resolved values. It re-runs the check on the PR.

**Check / fix an existing PR** ("confere o PR 105")
1. `pr-operator` with `ACTION: audit`. It returns the script's lines.
2. Each `FAIL` → resolve the fix (a missing card or evidence is asked to the user), show it, and
   after the ok `pr-operator` with `ACTION: edit`.

**Clean merged branches**
`git-operator` with `ACTION: clean-merged` lists the branches whose PR was merged with the same
head commit; show the list, and after the ok run it again with `CONFIRM: yes`.
