---
name: code-delivery
description: How code gets from an approved card to a merged PR in a Maria Cacau repository — plan, worktree, writing through a subagent, checks in the main session, stacked PRs, evidence, wiki changes and merge. Use when starting the code of a card (feature, fix, refactor) in Maria-Cacau-App, MC-DesignSystem or another Maria Cacau code repo, and when the user says "pode implementar", "faz o card", "entrega isso", "implementa o KTK-", "implement this card", "deliver this".
---

# Maria Cacau code delivery

The order is fixed; each step names the skill or page that owns its rules. Code rules come from the
`python-standards` skill; branches, titles and labels from `git-flow`; images from `evidence`.

## 1. Plan

- Read the card and the pages `python-standards` routes to.
- Write the plan in the chat — public API, files, PRs — and wait for the user's ok before the first
  edit. A visual decision is shown as an image (prototype next to today), never only described.

## 2. Worktree

- One git worktree per branch, created from the base the PR goes back to (`epic/<name>` or `develop`;
  see `decisions/0010-fluxo-de-branches.md` in Maria-Cacau-Docs).
- Tests run with the worktree's own `src` on the path (`PYTHONPATH=src`), after removing
  `__pycache__`; the count before the change is written down.

## 3. Write

- The code is written by a general-purpose subagent on a **closed brief**: worktree path, files,
  exact API, the reference file to copy, what not to do (no tests in PR A, no snapshot baselines).
- The subagent may commit; it never pushes.

## 4. Check in the main session

Always, without an extra agent:

- test count before and after, lint (ruff) clean;
- the diff read against `python-standards`;
- for a refactor, pixel comparison before/after with difference 0;
- the rendered widget looked at.

A reviewer subagent (larger model) runs **only** when the user asks, or for a concrete reason said out
loud (central component refactor, behaviour hard to test, very large diff). A blind auditor only when
the user asks.

## 5. PRs

- Through `git-flow`: commit, push and PR as the Kings Agent.
- When the new tests are a large part of the diff, two stacked PRs: **A** (code **and stories** — the
  coverage test requires a story for every public widget) on the base, **B** (unit tests) on A's
  branch. Snapshot baselines are generated only by the Windows CI, never locally; accepting them is
  the user's action on the PR.
- Merge order: B into A, then A into the base.
- The user tests on the PR itself (the CI and the evidence), not on a local build.

## 6. Evidence

Through the `evidence` skill: one EVD per PR, showing only the current state; the user approves it in
Notion.

## 7. Wiki (design system)

A change to the DS wiki goes on the wiki branch `pr-<PR number>` of `MC-DesignSystem.wiki.git`, never
on `master`. The `wiki-sync` workflow publishes it and deletes the branch when the PR is merged.

## 8. Merge and after

- Never with a red or pending check. With the user's approval and green checks, when only the Code
  Owner review is missing, the merge uses `--admin` (MC-DesignSystem).
- After the merge: the card on the board gets its delivery section and status; a dev release when
  another session waits for the change, and that session is told.
