# Maria-Cacau-AI

![Claude Code](https://img.shields.io/badge/Claude_Code-plugin-D97757?logo=claude&logoColor=white)
[![License](https://img.shields.io/badge/license-GPL--3.0-brightgreen)](./LICENSE)

Claude Code plugin for working on the Maria Cacau repositories: writing code and tests, using the app, and
delivering pull requests by the project's rules.

<details>
<summary>Index</summary>

- [Requirements](#requirements)
- [Install](#install)
- [Quick usage](#quick-usage)
- [Skills](#skills)
- [Documentation](#documentation)

</details>

## Requirements

- [Claude Code](https://code.claude.com)
- The `kings-workspace` plugin of [KingsAI](https://github.com/Kings-Platform/KingsAI), for board cards, branches,
  pull requests and evidence pages. The install below includes it

## Install

```bash
# KingsAI, for the kings-workspace plugin
claude plugin marketplace add Kings-Platform/KingsAI
claude plugin install kings-workspace@kingsai --scope user

# This plugin
claude plugin marketplace add Maria-Cacau/Maria-Cacau-AI
claude plugin install maria-cacau@maria-cacau-ai --scope user
```

## Quick usage

Ask in your own words, inside a Maria Cacau repository, and the matching skill starts:

```text
confere o PR 105
```

## Skills

| Skill | What it does |
|---|---|
| [code-delivery](plugins/maria-cacau/skills/code-delivery/SKILL.md) | Takes a card from plan to merged pull request |
| [python-standards](plugins/maria-cacau/skills/python-standards/SKILL.md) | Finds the Python rules that apply to a task |
| [unit-tests](plugins/maria-cacau/skills/unit-tests/SKILL.md) | Writes, reviews and delivers Python unit tests |
| [app-driver](plugins/maria-cacau/skills/app-driver/SKILL.md) | Uses the desktop app as a person would |
| [evidence](plugins/maria-cacau/skills/evidence/SKILL.md) | Produces the images or GIF of a pull request |
| [git-flow](plugins/maria-cacau/skills/git-flow/SKILL.md) | Applies the branch, title, body and label rules |
| [feature-map](plugins/maria-cacau/skills/feature-map/SKILL.md) | Documents features and test scenarios in Notion |
| [ci-rollout](plugins/maria-cacau/skills/ci-rollout/SKILL.md) | Takes one CI change to every repository |

## Documentation

- [Maria-Cacau-Docs](https://github.com/Maria-Cacau/Maria-Cacau-Docs): the rules the skills follow, in Portuguese
- [Release notes](RELEASES.md): what changed in each version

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
