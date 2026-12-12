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
| Open the PR, edit title/body/labels, audit a PR | `pr-operator` agent, **as the Kings Agent** (`kings agent-token`): the PR author is `kings-agent[bot]`, so the user reviews and approves it |
| Create the evidence page | `evidence` skill + `evidence-writer` agent; the user approves the images before, and the page status after |
| Merge a PR | **Only after the user's explicit ok for that PR** (commits and pushes need no ok). `pr-operator` with `ACTION: merge`, a merge commit (`--merge`). Then the main session moves the card to **Concluída** |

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
| `feature/<name>-tests` (or `fix/`, `refactor/`) | The tests of a stacked PR (see below) | `feature/<name>` | `feature/<name>` |
| `ci/<name>` | Workflows, CI, repo config | `main` | `main` |
| `release/X.Y.Z` | Opened by the release workflow | — | `main` |

- `<name>` is **kebab-case**, lowercase, short: `ds-badge-dot`, `pre-merge`. Design system work
  uses the `ds-` prefix.
- `develop/<name>` is impossible (ref conflict with `develop`): use `epic/<name>`.
- Merged branches are deleted automatically (repo setting). Leftovers: `git-operator` cleanup.

## Stacked PRs

A demand whose new tests and snapshots would bury the code in the diff is split in two PRs:

| PR | Branch | Base | Carries |
|---|---|---|---|
| A, the demand | `feature/<x>` (or `fix/`, `refactor/`) | its normal base (`develop` or `epic/<name>`) | The code, plus only the existing tests that had to change |
| B, the tests | `feature/<x>-tests`, created from `feature/<x>` | `feature/<x>` | New unit tests, UI stories and snapshot baselines |

- **When:** the new tests are a large share of the diff. Small changes stay in one PR.
- B uses the **same card** `KTK-<n>` as A, and its body says it is stacked on PR A (`#<A>`).
- **Merge order**, each after the user's ok: B into A (merge commit), then A into its base with the
  normal rules. The base never receives code without its tests.
- A accepted UI snapshot changes (bot commit on A's branch) → merge A's branch into B before merging
  B, otherwise B's snapshot check stays red.
- Draft does not skip CI: `ci` and `ui-snapshot` run on every `pull_request`.
- The script accepts a `feature/`, `fix/` or `refactor/` base only when the head is exactly `<base>-tests`.

## PR title

```text
[KTK-<n>] <Type> - <Area>: <text>
```

- `KTK-<n>`: the card on the Notion board. **Always present.** No card yet → ask the user; never
  invent one.
- `<Type>`: `Feature`, `Fix`, `CI`, `Docs` or `Refactor`.
- `<Area>`: optional, Title Case (`Design System`). CI PRs usually have none.
- `<text>`: in the repo's PR language (see below), lowercase start, no final period, what the PR delivers
  (`badge usa o DSDot`, `pre-merge com check de evidência`).

Examples: `[KTK-148] Feature - Design System: badge usa o DSDot`,
`[KTK-137] Fix - Design System: ponto e cantos do badge`, `[KTK-143] CI - pre-merge com check de evidência`.

**Release type** — only in repos whose `pre-merge.yml` passes `pr-title: true` (the future
modules): `[KTK-<n>][MINOR] <Type> - ...` with `MAJOR`, `MINOR`, `PATCH` or `NONE`. Maria-Cacau-App
has it **off**: never put the bracket there. The script reads the repo and tells which applies.

## PR language

Title text and body follow the repository, never a fixed language:

1. The repo's `CLAUDE.md` names the PR language → use it.
2. Otherwise, the language of most of its last merged PRs:
   `gh pr list -R <repo> --state merged -L 10 --json title -q '.[].title'`.

Today: Maria-Cacau-App and Maria-Cacau-Actions → Portuguese; Maria-Cacau-AI → English.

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
- Text in the repo's PR language. End with the Claude Code footer the session's attribution rules ask for.

## Labels

| Title type | Labels |
|---|---|
| Feature | `enhancement` |
| Fix | `bug` |
| Refactor | `enhancement` |
| Docs | `documentation` |
| CI | `CI-CD` (+ `no-evidence`, see below) |
| Sync (`main` → `develop`, `develop` → `epic/<name>`) | `gitflow-sync` (+ `no-evidence`) |

Plus `design-system` when the area is Design System. Labels that don't exist in the repo are
never created by the agents: tell the user.

## Evidence

- Every code PR links its evidence page (base **[Kings] Evidências** in Notion) under
  `## Evidências`, as `[EVD-<n>](<link>)`. The `pre-merge` check fails the PR until that evidence
  is **Aprovada**; the user approving it in Notion turns the check green within seconds.
- Label `no-evidence` only for **CI** and **Docs** PRs, which have nothing to show.
- The evidence is produced for the user, not by them: follow the `evidence` skill (images, the
  user's ok on them, then the page through `evidence-writer`). The user then reviews the PR and the
  evidence separately.
- Links between them:
  - PR → evidence: the `## Evidências` link, written by you.
  - Evidence → PR, `PR` (URL) column: filled by the `pre-merge` check itself on its first run.
  - Evidence → PR, `GitHub` relation column: the API cannot set it; the user does it by hand.
  - PR ↔ card: GitHub links them from the `[KTK-<n>]` of the title.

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

**Open stacked PRs** (see Stacked PRs)
1. Open PR A as above (code only), from `feature/<x>`.
2. `git-operator` `create-branch` `feature/<x>-tests` from `feature/<x>`; add the tests there.
3. Open PR B as above with base `feature/<x>`, the same card, and "stacked on #<A>" in the Overview.
4. Merge only on the user's ok: B first, then A (snapshot bot commit on A → merge A into B first).

**Merge** (only after the user's ok for this PR)
1. `pr-operator` with `ACTION: merge`. It refuses when the `pre-merge` check is not green.
2. Move the card to **Concluída** in Notion (the GitHub automation does not always do it):
   `ntn api v1/pages/<card id> -X PATCH -d '{"properties":{"Status":{"status":{"name":"Concluída"}}}}'`.

**Sync a branch down the flow** (`main` → `develop`, `develop` → `epic/<name>`)
A sync PR only pulls work already merged upstream: head is the upper branch itself, no card, title
`Sync - <head> → <base>: <what it brings>`, labels `gitflow-sync` and `no-evidence`. Merge it with a
**merge commit** (never squash), so the two branches keep a shared history and the next sync shows
only new commits. The check script accepts it with just the `gitflow-sync` label.

**Clean merged branches**
`git-operator` with `ACTION: clean-merged` lists the branches whose PR was merged with the same
head commit; show the list, and after the ok run it again with `CONFIRM: yes`.
