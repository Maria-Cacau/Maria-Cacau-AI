# Maria-Cacau-AI — instruções pra IA

- **O que é e como instalar:** [README.md](README.md).
- **Decisões:** `docs/`, local e fora do git — o repo é público.

## Regras do repo

- Conteúdo dos plugins e README em **inglês**. Idioma de PR: a regra da skill `git-flow` (o CLAUDE.md do repo manda; sem regra, o idioma dos últimos PRs mergeados). Neste repo, inglês.
- Aqui fica o que é **específico da Maria Cacau**. O que serve pra qualquer projeto vai pro KingsAI; quando uma regra daqui ganhar um segundo uso fora da Maria Cacau, extrair a parte genérica pra lá.
- Sem segredo nem token. IDs internos só quando forem necessários pra regra.
- Skill: a `description` é o gatilho — **quando** usar, com as frases que o usuário falaria.
- Agente em modelo pequeno (Haiku): roteiro fechado, valores todos resolvidos no prompt, `STATUS: OK|ERROR` na saída, nada de decidir conteúdo.
- Regra que dá pra checar vira código em `check_pr.py` (com teste); a skill descreve, o script é o contrato.

## Versionamento

- **Uma versão por plugin**, no `version` do `plugins/<nome>/.claude-plugin/plugin.json`, escrita pelo bot da release — não editar à mão. Tag `x.y.z-<sigla>` (ex.: `1.0.1-mc`): número primeiro, sigla no mapa `suffixes` do `release.yml`.
- O tipo vem do **título do PR**: `[KTK-1][MINOR] Título` (card opcional), `MAJOR|MINOR|PATCH|NONE`, ou label `no-version`. O merge é **squash** (o assunto do commit é o título).
- O `release.yml` (KingsActions `plugin-release`) versiona só os plugins que o push mudou: um **único** commit de bot na `main` com os `plugin.json` e o `RELEASES.md`, e uma release por plugin nesse commit.
- Cada plugin tem uma label com a sigla (`.github/labeler.yml`), colocada sozinha no PR.
- CI no PR: `claude plugin validate --strict`, `plugin-lint`, os testes de `tests/` e a auditoria dos workflows (zizmor).
- **Eval** (`eval.yml`): roda sozinho quando um PR que mexe no plugin sai de draft (e a cada push enquanto estiver pronto, ou com a label `run-eval`); também por disparo manual. Gasta a cota da assinatura Claude do Gui; a anotação *Eval usage* mostra tokens e o equivalente em US$.

## Git

- **PR sempre aberto como draft.** Só passa pra *ready for review* quando estiver tudo ok: sair do draft dispara o eval automático, que gasta a cota da assinatura do Gui (cerca de US$ 1,66 equivalente por rodada completa no KingsCareer). Cada push com o PR fora do draft roda de novo; pra rodar sem push, a label `run-eval`. Eval que falha deixa o PR vermelho (sem bloqueio de merge: o plano não tem proteção de branch).
- **Nunca mergear com check vermelho ou pendente**, eval incluído. O botão de merge fica liberado (sem proteção de branch), mas a regra é esperar a pipe terminar e tratar a falha: corrigir o código, corrigir o teste ou, se for problema da CI, corrigir a CI. Só então mergear.
- Trunk-based: branch curta a partir do `main`, PR pra `main`.
- A IA faz commit, abre o PR e mergeia; o Gui revisa.
