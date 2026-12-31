# Maria-Cacau-AI

[![CI](https://img.shields.io/github/actions/workflow/status/Maria-Cacau/Maria-Cacau-AI/release.yml?branch=main&event=push&label=CI)](https://github.com/Maria-Cacau/Maria-Cacau-AI/actions/workflows/release.yml?query=branch%3Amain)
![Claude Code](https://img.shields.io/badge/Claude_Code-plugin-D97757?logo=claude&logoColor=white)
[![License](https://img.shields.io/badge/license-GPL--3.0-brightgreen)](./LICENSE)

Plugin do Claude Code para trabalhar nos repositórios da Maria Cacau: escreve código e testes, usa o app e entrega PRs
pelas regras do projeto.

<details>
<summary>Índice</summary>

- [Requisitos](#requisitos)
- [Instalar](#instalar)
- [Uso rápido](#uso-rápido)
- [Skills](#skills)
- [Documentação](#documentação)

</details>

## Requisitos

| Ferramenta | Para quê |
|---|---|
| [Claude Code](https://code.claude.com) | Rodar o plugin |
| Plugin `kings-workspace` do [KingsAI](https://github.com/Kings-Platform/KingsAI) | Cards, branches, PRs e evidências. Já está na instalação abaixo |

## Instalar

```bash
# KingsAI, por causa do plugin kings-workspace
claude plugin marketplace add Kings-Platform/KingsAI
claude plugin install kings-workspace@kingsai --scope user

# Este plugin
claude plugin marketplace add Maria-Cacau/Maria-Cacau-AI
claude plugin install maria-cacau@maria-cacau-ai --scope user
```

## Uso rápido

Dentro de um repositório da Maria Cacau, peça com as suas palavras, e a skill certa começa:

```text
confere o PR 105
```

## Skills

| Skill | O que faz |
|---|---|
| [code-delivery](plugins/maria-cacau/skills/code-delivery/SKILL.md) | Leva um card do plano ao PR mergeado |
| [python-standards](plugins/maria-cacau/skills/python-standards/SKILL.md) | Encontra as regras de Python que valem para a tarefa |
| [unit-tests](plugins/maria-cacau/skills/unit-tests/SKILL.md) | Escreve, revisa e entrega testes unitários em Python |
| [app-driver](plugins/maria-cacau/skills/app-driver/SKILL.md) | Usa o app como uma pessoa usaria |
| [evidence](plugins/maria-cacau/skills/evidence/SKILL.md) | Gera as imagens ou o GIF de um PR |
| [git-flow](plugins/maria-cacau/skills/git-flow/SKILL.md) | Aplica as regras de branch, título, texto e labels |
| [feature-map](plugins/maria-cacau/skills/feature-map/SKILL.md) | Documenta features e cenários de teste no Notion |
| [ci-rollout](plugins/maria-cacau/skills/ci-rollout/SKILL.md) | Leva uma mudança de CI a todos os repositórios |

## Documentação

> [!IMPORTANT]
> O [site](https://maria-cacau.github.io/Maria-Cacau-AI/) tem a documentação completa: cada skill e agente, e como um chama
> o outro.

- [Maria-Cacau-Docs](https://github.com/Maria-Cacau/Maria-Cacau-Docs): as regras que as skills seguem
- [Versões](RELEASES.md): o que mudou em cada uma

## Autor

<table>
    <tr>
        <td align="center">
            <a href="https://github.com/Gui25Reis">
                <img src="https://avatars1.githubusercontent.com/u/48360732" width="100px;" alt="Foto do Gui Reis no GitHub"/><br>
                <sub>
                    <b>Gui Reis</b>
                </sub>
            </a>
        </td>
    </tr>
</table>
