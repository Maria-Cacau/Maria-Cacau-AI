---
name: code-delivery
description: How code gets from an approved card to a merged PR in a Maria Cacau repository — plan, worktree, writing through a subagent, checks in the main session, stacked PRs, evidence, wiki changes and merge. Use when starting the code of a card (feature, fix, refactor) in Maria-Cacau-App, MC-DesignSystem or another Maria Cacau code repo, and when the user says "pode implementar", "faz o card", "entrega isso", "implementa o KTK-", "implement this card", "deliver this".
---

# Maria Cacau code delivery

The order is fixed; each step names the skill or page that owns its rules: code in `python-standards`,
branches, PRs and merge in `git-flow`, trying the app in `app-driver`, unit tests in `unit-tests`,
images in `evidence`. When a page of Maria-Cacau-Docs and this skill disagree, the page wins.

## 1. Plan

- Read the card and the pages `python-standards` routes to.
- Write the plan in the chat — public API, files, PRs — and wait for the user's ok before the first
  edit. A visual decision is shown as an image (prototype next to today), never only described.

## 2. Worktree

- One git worktree per branch, created from the base the PR goes back to (`workflow/git.md` in
  Maria-Cacau-Docs). A feature that needs several PRs gets its own `epic/<name>`.
- Tests run with the worktree's own `src` on the path (`PYTHONPATH=src`), after removing
  `__pycache__`; the count before the change is written down.

## 3. Write

- The code is written by a general-purpose subagent on a **closed brief**: worktree path, files,
  exact API, the reference file to copy, what not to do (no new tests in PR A, no snapshot baselines),
  and `code/checklist.md` of Maria-Cacau-Docs, read by the writer before handing over.
- The subagent may commit; it never pushes.

## 4. Check in the main session

Always, without an extra agent:

- test count before and after, lint (ruff) clean;
- the diff read against `python-standards`;
- for a refactor, pixel comparison before/after with difference 0;
- the rendered widget looked at.
- in Maria-Cacau-App, the change used in the app through `app-driver`, before the PR.

A lesson from a review that serves other code becomes a rule in Maria-Cacau-Docs, on the page of its subject
(`code/conventions.md`, `code/pyqt.md`, `code/testing.md`), through a PR.

A reviewer subagent (larger model) runs **only** when the user asks, or for a concrete reason said out
loud (central component refactor, behaviour hard to test, very large diff). A blind auditor only when
the user asks.

## 5. PRs

- Through `git-flow`: commit, push and PR as the Kings Agent. The PR is sent to the user finished, with
  the checks green.
- When the new tests are a large part of the diff, two stacked PRs: **A** with the code, **B** with the
  new tests. What goes in each, the branches and the merge order are in `workflow/git.md`, "PRs empilhados".
- Snapshot baselines are generated only by the Windows CI, never locally; accepting them is the user's
  action on the PR.
- The user tests on the PR itself (the CI and the evidence), not on a local build.

## 6. Evidence

Through the `evidence` skill: one EVD per PR, showing only the current state; the user approves it in
Notion. A PR with nothing new to show takes `no-evidence` (`workflow/evidence.md`).

## 7. Wiki (design system)

A change to the DS wiki goes on the wiki branch `pr-<PR number>` of `MC-DesignSystem.wiki.git`, never
on `master`. The `wiki-sync` workflow publishes it and deletes the branch when the PR is merged.

## 8. Merge and after

- Never with a red or pending check, and only after the user approves that PR. The exceptions are the sync
  PRs and the PRs with only unit tests approved by the `unit-tests` reviewer.
- When the user authorizes it, for one PR or for a batch, the approval is recorded with the user's own
  account and the merge follows the normal flow, with every check green. Never `--admin`: it skips the
  branch protection, the required checks included.
- `develop` reaches `main` only through a `release/X.Y.Z` branch.
- After the merge, the card gets its delivery section and status.
