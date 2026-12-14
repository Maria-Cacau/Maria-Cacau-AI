---
name: git-flow
description: The git flow of the Maria Cacau repositories (Maria-Cacau-App, Maria-Cacau-Actions and the modules to come) — branch names, PR title, PR body, labels, evidence, who merges. Use BEFORE any git or GitHub action in a Maria-Cacau repo, and when the user says "abre o PR", "cria a branch", "sobe isso", "confere o PR 105", "o título do PR tá certo?", "arruma as labels", "apaga as branches mergeadas", "open the PR", "check this PR", "fix the PR title". Decides the content here; hands the execution to the pr-operator agent (PRs) or the git-operator agent (branches, commits, cleanup).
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

## Who does what

| Step | Who |
|---|---|
| Decide title, body, labels, branch and base | **You** (main session), with the Docs pages above and the card/evidence in hand |
| Show the plan and get the user's ok | **You**. Nothing reaches GitHub before the ok |
| Create the branch, commit, push, delete merged branches | `git-operator` agent |
| Open the PR, edit title/body/labels, audit a PR | `pr-operator` agent, **as the Kings Agent** (`kings agent-token`): the PR author is `kings-agent[bot]`, so the user reviews and approves it |
| Create the evidence page | `evidence` skill + `evidence-writer` agent; the user approves the images before, and the page status after |
| Merge a PR | **Only after the user's explicit ok for that PR** (commits and pushes need no ok). `pr-operator` with `ACTION: merge`; it picks squash or merge commit by the base, as the Docs say. Then the main session closes the card by the board's rule |

The agents run on a small model: give them **every value resolved** (repo, numbers, exact title,
exact body, labels). They decide nothing and stop on anything unexpected.

## Flows

**Open a PR**
1. Resolve, following the Docs: repo, base, head branch, card, evidence link, title, body, labels.
2. Write the draft to a temp JSON (`title`, `body`, `labels`, `base`, `head`) and run
   `python3 "${CLAUDE_PLUGIN_ROOT}/skills/git-flow/scripts/check_pr.py" --repo <owner/repo> --draft <file>`. Fix every `FAIL`.
3. Show the user title, labels, base and the body. Wait for the ok.
4. Branch not created/pushed yet → `git-operator` (`create-branch`, then `commit-push`).
5. `pr-operator` with `ACTION: open` and the resolved values. It re-runs the check on the PR.

**Check / fix an existing PR** ("confere o PR 105")
1. `pr-operator` with `ACTION: audit`. It returns the script's lines.
2. Each `FAIL` → resolve the fix (a missing card or evidence is asked to the user), show it, and
   after the ok `pr-operator` with `ACTION: edit`.

**Open stacked PRs** (rule in the Docs, "PRs empilhados")
1. Open PR A as above (code only), from `feature/<x>`.
2. `git-operator` `create-branch` `feature/<x>-tests` from `feature/<x>`; add the tests there.
3. Open PR B as above with base `feature/<x>`, the same card, and "stacked on #<A>" in the Overview.
4. Merge only on the user's ok: B first, then A (snapshot bot commit on A → merge A into B first).

**Merge** (only after the user's ok for this PR)
1. `pr-operator` with `ACTION: merge`. It refuses when the `pre-merge` check is not green.
2. Close the card with the `board` skill of `kings-workspace` (`board.py set KTK-<n> status=<status>`). Which
   done status it takes is the rule of the board profile (`KINGS_BOARD`), shared by every project. The GitHub
   automation may have set another one: check and correct it.

**Sync a branch down the flow** (rule in the Docs, "Sync entre branches")
Open it like any PR with the values the Docs give; the check script accepts it with just the
`gitflow-sync` label.

**Clean merged branches**
`git-operator` with `ACTION: clean-merged` lists the branches whose PR was merged with the same
head commit; show the list, and after the ok run it again with `CONFIRM: yes`.
