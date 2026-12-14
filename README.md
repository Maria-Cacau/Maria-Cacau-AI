# Maria-Cacau-AI

![Claude Code](https://img.shields.io/badge/Claude_Code-plugin-D97757)
![Language](https://img.shields.io/badge/language-Python-3776AB?logo=python&logoColor=white)
[![License](https://img.shields.io/badge/license-GPL--3.0-brightgreen)](./LICENSE)

</br>

Claude Code agents and skills for the Maria Cacau repositories. Generic, project-independent tools
live in [KingsAI](https://github.com/Kings-Platform/KingsAI); what only makes sense here (the git
flow, labels, evidence base, card prefix) lives in this marketplace.

#### Index

- [Plugins](#plugins)
- [Install](#install)
- [Validating](#validating)
- [CI and releases](#ci-and-releases)
- [Author](#author)

## Plugins

### maria-cacau

| Kind | Name | What it does |
|---|---|---|
| Skill | [git-flow](plugins/maria-cacau/skills/git-flow/SKILL.md) | The rules: branch names and bases, PR title (`[KTK-<n>] <Type> - <Area>: <text>`), PR body, labels, evidence, who merges. Decides the content and hands the execution to the agents |
| Skill | [evidence](plugins/maria-cacau/skills/evidence/SKILL.md) | Renders the changed Qt widgets offscreen (2x PNG, GIF, before/after diff), gets the user's ok, and has the EVD page created |
| Skill | [app-driver](plugins/maria-cacau/skills/app-driver/SKILL.md) | Uses the desktop app as a person would, through the driver of Maria-Cacau-App: try a change, reproduce a bug, check real data, record the evidence |
| Skill | [feature-map](plugins/maria-cacau/skills/feature-map/SKILL.md) | Features, test scenarios and board cards in Notion, always in the same format: what goes in each, how pictures are laid out, what blocks a card |
| Skill | [unit-tests](plugins/maria-cacau/skills/unit-tests/SKILL.md) | Python unit tests end to end: writers in parallel, an independent review as the gate, PR and merge |
| Skill | [python-standards](plugins/maria-cacau/skills/python-standards/SKILL.md) | Map of the Python rules in Maria-Cacau-Docs and the DS wiki: what to read per task, what to check before handing code over |
| Skill | [code-delivery](plugins/maria-cacau/skills/code-delivery/SKILL.md) | From approved card to merged PR: plan, worktree, subagent writing, checks, stacked PRs, evidence, wiki branch, merge |
| Agent | [pr-operator](plugins/maria-cacau/agents/pr-operator.md) | Opens, edits, audits or merges (after the user's ok) one PR with values already approved (Haiku) |
| Agent | [evidence-writer](plugins/maria-cacau/agents/evidence-writer.md) | Creates the EVD page from the "Evidência Maria Cacau" template with `ntn`, uploads the images, reads it back (Haiku) |
| Agent | [unit-test-writer](plugins/maria-cacau/agents/unit-test-writer.md) | Writes the unit tests of one front and proves each one by breaking the rule it covers (Sonnet) |
| Agent | [unit-test-reviewer](plugins/maria-cacau/agents/unit-test-reviewer.md) | Independent gate of unit test PRs: mutates the app code and refuses tests that don't notice (Sonnet) |
| Agent | [scenario-analyst](plugins/maria-cacau/agents/scenario-analyst.md) | Proposes test scenarios from the problem and the rules, without seeing the code (Sonnet) |
| Agent | [notion-operator](plugins/maria-cacau/agents/notion-operator.md) | Runs one command of `mc_notion.py` (Haiku) |
| Agent | [git-operator](plugins/maria-cacau/agents/git-operator.md) | Creates a branch from the right base, commits and pushes, or cleans branches already merged (Haiku) |
| Script | [evidence_capture.py](plugins/maria-cacau/skills/evidence/scripts/evidence_capture.py) | `capture`, `capture_gif`, `max_difference` for the evidence scripts (PyQt6, Pillow) |
| Script | [mc_notion.py](plugins/maria-cacau/skills/feature-map/scripts/mc_notion.py) | Writes features, scenarios and cards from JSON files with `ntn`; skips what did not change |
| Script | [check_pr.py](plugins/maria-cacau/skills/git-flow/scripts/check_pr.py) | Checks a PR, or a draft before opening it, against every rule; `OK`/`FAIL` per rule |

```bash
# Check an open PR
python3 plugins/maria-cacau/skills/git-flow/scripts/check_pr.py --repo Maria-Cacau/Maria-Cacau-App --pr 106
```

## Install

```bash
claude plugin marketplace add Maria-Cacau/Maria-Cacau-AI
claude plugin install maria-cacau@maria-cacau-ai --scope user
```

Board cards are created by the `kings-workspace` plugin of [KingsAI](https://github.com/Kings-Platform/KingsAI), which must be
installed too; everything else works without it.

```bash
claude plugin marketplace add Kings-Platform/KingsAI
claude plugin install kings-workspace@kingsai --scope user
```

## Validating

```bash
claude plugin validate .
claude plugin validate plugins/maria-cacau
python3 -m unittest discover -s tests

# Install in a throwaway config, so the real ~/.claude stays untouched
export CLAUDE_CONFIG_DIR="$(mktemp -d)"
claude plugin marketplace add ./
claude plugin install maria-cacau@maria-cacau-ai --scope user
claude plugin list
```

</br>

---

## CI and releases

- Every PR runs `claude plugin validate --strict`, the KingsActions `plugin-lint`, the tests in `tests/` and a workflow audit; the PR title carries the release type (`[MINOR] Title`, `MAJOR|MINOR|PATCH|NONE`, or the `no-version` label).
- On merge to `main`, each changed plugin gets its own release, tagged `x.y.z-<suffix>` (e.g. `1.0.1-mc`); one bot commit writes the `plugin.json` versions and `RELEASES.md`.
- The plugin eval (`eval.yml`) runs only by hand: it spends Claude subscription quota.

</br>

---

## Author

<table>
    <tr>
        <td align="center">
            <a href="https://github.com/Gui25Reis">
                <img src="https://avatars1.githubusercontent.com/u/48360732" width="100px;" alt="Gui Reis's profile picture at GitHub"/><br>
                <sub>
                    <b>Gui Reis</b>
                </sub>
            </a>
        </td>
    </tr>
</table>
