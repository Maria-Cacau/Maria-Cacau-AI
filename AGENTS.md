# Maria-Cacau-AI — instruções pra IA

- **O que é e como instalar:** [README.md](README.md).
- **Decisões:** `docs/`, local e fora do git — o repo é público.

## Regras do repo

- Conteúdo dos plugins em **inglês**; README em **português**. Idioma de PR: a regra do Maria-Cacau-Docs (`workflow/git.md`). Neste repo, inglês.
- Aqui fica o que é **específico da Maria Cacau**. O que serve pra qualquer projeto vai pro KingsAI; quando uma regra daqui ganhar um segundo uso fora da Maria Cacau, extrair a parte genérica pra lá.
- **Site de documentação:** https://maria-cacau.github.io/Maria-Cacau-AI/, gerado pelo Agents Atlas a cada release, só do conteúdo do repo. Sem release (PR `NONE`): rodar o `site-publish` à mão.
- Sem segredo nem token. IDs internos só quando forem necessários pra regra.
- Skill: a `description` é o gatilho — **quando** usar, com as frases que o usuário falaria.
- Agente em modelo pequeno (Haiku): roteiro fechado, valores todos resolvidos no prompt, `STATUS: OK|ERROR` na saída, nada de decidir conteúdo.
- Regra que dá pra checar vira código em `check_pr.py` (com teste); a regra mora no Maria-Cacau-Docs, o script a confere.

## Versionamento

- **Uma versão por plugin**, no `version` do `plugins/<nome>/.claude-plugin/plugin.json`, escrita pelo bot da release — não editar à mão. Tag `x.y.z-<sigla>` (ex.: `1.0.1-mc`): número primeiro, sigla no mapa `suffixes` do `release.yml`.
- O tipo vem do **título do PR**: `[KTK-1][MINOR] Título` (card opcional), `MAJOR|MINOR|PATCH|NONE`, ou label `no-version`. O merge é **squash** (o assunto do commit é o título).
- O `release.yml` (KingsActions `plugin-release`) versiona só os plugins que o push mudou: um **único** commit de bot na `main` com os `plugin.json` e o `RELEASES.md`, e uma release por plugin nesse commit.
- Cada plugin tem uma label com a sigla (`.github/labeler.yml`), colocada sozinha no PR.
- **CI no PR:** um workflow só, o `pr.yml`: `Verify` (título, validação, lint, testes, auditoria) → `Eval` → `Result`, o único check obrigatório. Depois do `Result`, o `Self-update` mergeia sozinho um PR do Kings Agent que só mexe em `.github/` e não pede release. Padrão em [KingsActions](https://github.com/Kings-Platform/KingsActions/blob/main/.github/workflows/README.md).
- **Eval:** roda no `pr.yml` quando o PR mexe no plugin e não está em draft, depois que o `Verify` passa. Pra repetir, "Re-run" do job; avulso, o `eval.yml` manual. Gasta a cota da assinatura Claude do Gui; a anotação *Eval usage* mostra tokens e o equivalente em US$.

## Validar

```bash
claude plugin validate .
claude plugin validate plugins/maria-cacau
python3 -m unittest discover -s tests

# Instala numa configuração descartável, sem tocar no ~/.claude
export CLAUDE_CONFIG_DIR="$(mktemp -d)"
claude plugin marketplace add ./
claude plugin install maria-cacau@maria-cacau-ai --scope user
claude plugin list
```

## Git

- **PR sempre aberto como draft.** Nenhum workflow automático roda em draft. Só passa pra *ready for review* quando estiver tudo ok: sair do draft inicia o pipeline e, se o PR mexe em plugin, o eval automático, que gasta a cota da assinatura do Gui (cerca de US$ 1,66 equivalente por rodada completa no KingsCareer). Cada push com o PR fora do draft roda de novo. Eval que falha deixa o `Result` vermelho e bloqueia o merge.
- **Nunca mergear com check vermelho ou pendente**, eval incluído. O `Result` trava o merge; a regra é esperar a pipe terminar e tratar a falha: corrigir o código, corrigir o teste ou, se for problema da CI, corrigir a CI. Só então mergear.
- Trunk-based: branch curta a partir do `main`, PR pra `main`.
- A IA faz commit, abre o PR e mergeia; o Gui revisa.
