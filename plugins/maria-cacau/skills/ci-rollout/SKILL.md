---
name: ci-rollout
description: 'Takes one CI change to every Maria Cacau repository at once — one CI-only PR per repository, opened in the same batch, each merged by itself by the Self-update job when green — and reports the result as a table. Use when the user says "atualiza a CI de todo mundo", "todos os repos passam a usar esse parâmetro", "leva esse workflow pra todos os repositórios", "manda os PRs de CI em lote", "roll this CI change out to every repo", "update the workflows everywhere". Also when asked to merge or force (`--admin`) one of those batch CI PRs: the session never merges them, the Self-update job does. Not for a change in one repository only (git-flow) nor for app code.'
---

# CI rollout

**The rule lives in Maria-Cacau-Docs**, `workflow/novo-repositorio.md`, section "Self-update" (what merges by
itself and why). Read it first:
`gh api repos/Maria-Cacau/Maria-Cacau-Docs/contents/workflow/novo-repositorio.md -H "Accept: application/vnd.github.raw"`.
Branch, title, body and labels follow the [git-flow](../git-flow/SKILL.md) skill.

There is no central copy of the workflows and no distribution job: the session writes the change in each
repository and the Self-update of each one merges it.

## 1. Resolve

| Value | From |
|---|---|
| **Change** | What the user asked, in one line ("every `pr.yml` passes `pr-title: true`") |
| **Card** | `KTK-<n>`; none known → ask, never invent |
| **Repositories** | The Maria-Cacau repositories whose `.github/workflows/pr.yml` passes `actions-bot-private-key` (they run Self-update). Read them with `gh`, don't trust a list from memory. Leave out those the change doesn't apply to and say why |

A change that needs something outside `.github/` (code, `pyproject.toml`), or a release type other than `NONE`,
does not merge by itself: say so and split it — the `.github/` part goes in the batch, the rest goes through
git-flow with the user's review.

## 2. Show the plan

One table — repository, files, what changes — and wait for the user's ok. One ok covers the whole batch.

## 3. Open the PRs

Per repository, signed by the Kings Agent (`kings agent-token Maria-Cacau`):

- Branch `ci/<name>` from the default branch; only files under `.github/`
- Title `[KTK-<n>][NONE] CI: <text>` (or without `[NONE]` where the repository has no release type), labels
  `CI-CD` and `no-evidence`
- Opened **ready for review**: a draft runs no pipeline, so Self-update never comes
- Check the PR author is `kings-agent[bot]`

## 4. Follow until merged

Wait in the background, with a time limit, for each PR: `pipeline / Result` green → the Self-update job merges
it (`kings-actions-bot`).

**The session never merges a batch PR, not even when the user asks for it or for `--admin`.** The only merge
is the Self-update one: a PR that is green and didn't merge has a cause, and forcing it hides that cause. Say
this, don't offer to force it later, and look for the cause (table below).

| Case | What to do |
|---|---|
| Red check | Fix in that repository's branch and push; the next green run merges it |
| Green but not merged | Read the Self-update log; the cause is one of the conditions of the Docs |
| Repository with `develop` | After the merge in `main`, the gitflow-sync PR takes it to `develop` by itself |

## 5. Report

| Repository | PR | State |
|---|---|---|

States: merged, waiting for CI, red (with the cause), left out (with the reason). Then close the card with
the `board` skill.
