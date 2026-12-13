# Formats of `feature.json` and `card.json`

Text in Brazilian Portuguese. `**bold**` works in every text. Picture paths are relative to the JSON.

## Feature

```json
{
  "card": "<page id of the board card, only for new scenarios>",
  "feature": {
    "name": "Produtos",
    "status": "No app",
    "pain": "quem sofre e com o quê, em uma ou duas frases",
    "how": "o que existe hoje, em poucas frases",
    "flow": "com-telas/flow.png",
    "screens": [{"image": "screens/1.png", "caption": "Ao abrir"}],
    "rules": ["uma regra por linha; vira R1, R2..."],
    "out_of_scope": ["..."],
    "decisions": [["Decisão", "Por quê", "13/12/2026"]],
    "questions": [{"question": "...?", "options": ["a", "b"], "owner": "Gui"}]
  },
  "scenarios": [{
    "id": "MCBDD-4",
    "title": "o que o cenário prova",
    "type": "Automation",
    "given": ["que ..."], "when": ["..."], "then": ["...", "..."],
    "note": "opcional", "test": "opcional: arquivo e nome do teste", "image": "cenarios/MCBDD-4.png"
  }]
}
```

Only `name` and `pain` are required in the feature. A new scenario has no `id`: the script creates the
page and writes the id back into the file. New rules go at the end: cards cite them by number.

## Cards

```json
{
  "title": "Meta v6 — Implementação no app", "type": "Task", "summary": "uma frase", "priority": "Média",
  "parent": "KTK-191",
  "why": "o que quem usa ganha", "done": "algo que dá para conferir",
  "context": "**Épico:** Tela Meta · **Etapa:** 3 de 3 · **Depende de:** KTK-193",
  "sections": [
    {"heading": "Protótipo", "image": "principal.png", "caption": "Estado principal",
     "toggles": [{"title": "Todos os estados", "gallery": [{"image": "a.png", "caption": "Inicial"}]}]},
    {"heading": "Peça 1 — Lista", "toggle": true, "image": "lista.png", "code": "DSDetailList(...)",
     "table": [["Opção", "Efeito"], ["status", "ícone antes do rótulo"]]}
  ],
  "questions": [],
  "delivery": [["PR", "Evidência"], ["", ""]]
}
```

A section or toggle takes `text`, `bullets`, `todo`, `table` (first row is the header), `code`, `image`
with `caption`, and `gallery`. `why_label` changes the label of the blue box (`O problema`, `A pergunta`).

| Kind | `type` | Sections, in order |
|---|---|---|
| Prototype | Task | O que a tela precisa resolver · Protótipo · Estados (one toggle each) · Medidas · O que falta no design system · Decisões |
| Design system | Task | O que já existe · one toggle per piece · Fora do escopo |
| Implementation | Task or Melhoria | Protótipo · Comportamento por estado · Contexto técnico · Cenários de teste (id and expected result) · Fora do escopo |
| Bug | Bug | Esperado × acontece · Como reproduzir · Causa |
| Study | Spike | O que já se sabe · Opções · Resposta · O que vira card |
| Task | any | O que fazer · Onde mexer · Fora do escopo |
