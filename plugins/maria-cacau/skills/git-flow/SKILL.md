---
name: git-flow
description: The git flow of the Maria Cacau repositories (Maria-Cacau-App, Maria-Cacau-Actions and the modules to come) — branch names, PR title, PR body, labels, evidence, who merges. Use BEFORE any git or GitHub action in a Maria-Cacau repo, and when the user says "abre o PR", "cria a branch", "sobe isso", "confere o PR 105", "o título do PR tá certo?", "arruma as labels", "apaga as branches mergeadas", "open the PR", "check this PR", "fix the PR title". Holds the values of these repositories; the steps are in the git-delivery skill of kings-workspace.
---

# Maria Cacau git flow

**The rules live in Maria-Cacau-Docs, never here.** Before deciding branch, base, title, body, labels,
evidence or the merge, read:

| Rule | Page |
|---|---|
| Branches, PR title, body, labels, stacked PRs, sync PRs, merge | [`workflow/git.md`](https://github.com/Maria-Cacau/Maria-Cacau-Docs/blob/main/workflow/git.md) |
| Evidence (EVD) and the `no-evidence` label | [`workflow/evidence.md`](https://github.com/Maria-Cacau/Maria-Cacau-Docs/blob/main/workflow/evidence.md) |

Read them with `gh api repos/Maria-Cacau/Maria-Cacau-Docs/contents/workflow/git.md -H "Accept: application/vnd.github.raw"`.
What the Docs say is the rule. [`scripts/check_pr.py`](scripts/check_pr.py) checks the mechanical part;
when it disagrees with the Docs, the script is fixed.

## The steps

They are the ones of the `git-delivery` skill of `kings-workspace` (KingsAI), with its agents `git-operator`
and `pr-operator`: branch, commit, PR opened directly for the user to review on GitHub, merge after the
approval. Values particular to these repositories:

| Value | Here |
|---|---|
| Who signs | The Kings Agent (`AGENT_OWNER: Maria-Cacau`) when the AI wrote all the code |
| Card | `KTK-<n>`. The work has one and you don't know which → ask, never invent |
| `CHECK` | `python3 "${CLAUDE_PLUGIN_ROOT}/skills/git-flow/scripts/check_pr.py" --repo <owner/repo> --pr <PR>`, with the path resolved |
| `METHOD` | `squash` when the base is `main`, `merge` in the others |
| Evidence | The [evidence](../evidence/SKILL.md) skill, before the PR is ready: the check waits for the EVD |

**Before opening**, write the draft to a temp JSON (`title`, `body`, `labels`, `base`, `head`) and run the
script with `--draft <file>` in place of `--pr`. Fix every `FAIL`.

**Audit** ("confere o PR 105"): `pr-operator` with `ACTION: audit` and the `CHECK` above; fix each `FAIL` with
`ACTION: edit`.

**Stacked PRs** (the Docs, "PRs empilhados"): A from `feature/<x>` with the code, B from `feature/<x>-tests`
with the new tests, same card, "stacked on #<A>" in the Overview. B goes in first, then A; a snapshot bot
commit on A → merge A into B before.

**Sync** (the Docs, "Sync entre branches"): the check accepts it with just the `gitflow-sync` label. Green →
merged without asking: the user gave this permission.

**After the merge**, the card is closed with the `board` skill, by the rule of the board profile (`KINGS_BOARD`).
The GitHub automation may have set another status: check and correct it.
