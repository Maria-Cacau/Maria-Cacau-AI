---
name: unit-tests
description: Writes and delivers Python unit tests for a Maria Cacau repository end to end — one writer agent per front, an independent reviewer as the gate, the pull request and the merge. Use when the user says "faz os testes unitários", "testa essa regra", "cria teste unitário pra Meta", "unit tests for this class", "review these unit tests", or when a unit test card starts. Not for screen tests (automation), snapshots, or Swift.
---

# Unit tests

The rules of a test live in Maria-Cacau-Docs, [`code/testing.md`](https://github.com/Maria-Cacau/Maria-Cacau-Docs/blob/main/code/testing.md),
and the git rules in [`workflow/git.md`](https://github.com/Maria-Cacau/Maria-Cacau-Docs/blob/main/workflow/git.md).
Here is the order, and who does what.

| Step | Who |
|---|---|
| Scope, worktree, integration, decisions | This session |
| Writing | `unit-test-writer`, one per front, in parallel |
| Approving | `unit-test-reviewer`, with **no context** from the writer |
| PR and merge | `git-flow` skill |

## 1. Prepare

- One card and one branch `test/unit-<front>` per front, each in **its own worktree**
- The base (isolation, shared doubles, a model) comes first and alone: every front copies it
- `RUN` is one line with the isolation inside it: throwaway `HOME`, `MC_ENVIRONMENT=test`, no window. The
  real app folder has production credentials: no agent reads or writes it

## 2. Write

Give each writer the inputs of its page, with the rules of the front in plain words. Two fronts need the
same new double → it goes to the base, or one front waits for the other.

## 3. Review

Call the reviewer with the diff and the scope, **never** with the writer's report or your opinion.

- `CHANGES` → back to the writer with the findings, then a new review. Third refusal → stop and show the user
- `LESSONS` that serve any front → edit the writer's instructions in this plugin, so the next ones don't
  repeat it. One that changes the standard → propose it in Maria-Cacau-Docs

## 4. Deliver

A PR with **only unit tests**, approved by the reviewer and with every check green, is merged without the
user: they gave this permission. The PR body says the reviewer's verdict in one line. Then the card is closed
and the user gets a short summary.

The permission does **not** cover: app code in the diff, screen tests, snapshots, a red or pending check.

## 5. Bugs found

A test that shows a bug stays as an expected failure, with the reason. The bugs go together in one card, each
with an example the user can picture. The fix is another PR, approved by the user, that also removes the mark.
