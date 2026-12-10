# Maria-Cacau-AI — instruções pra IA

- **O que é e como instalar:** [README.md](README.md).
- **Decisões:** `docs/`, local e fora do git — o repo é público.

## Regras do repo

- Conteúdo dos plugins e README em **inglês**; textos que vão pro PR (título, corpo) seguem o padrão da Maria Cacau, em português.
- Aqui fica o que é **específico da Maria Cacau**. O que serve pra qualquer projeto vai pro KingsAI; quando uma regra daqui ganhar um segundo uso fora da Maria Cacau, extrair a parte genérica pra lá.
- Sem segredo nem token. IDs internos só quando forem necessários pra regra.
- Skill: a `description` é o gatilho — **quando** usar, com as frases que o usuário falaria.
- Agente em modelo pequeno (Haiku): roteiro fechado, valores todos resolvidos no prompt, `STATUS: OK|ERROR` na saída, nada de decidir conteúdo.
- Regra que dá pra checar vira código em `check_pr.py` (com teste); a skill descreve, o script é o contrato.

## Git

- Trunk-based: branch curta a partir do `main`, PR pra `main`.
- A IA faz commit, abre o PR e mergeia; o Gui revisa.
