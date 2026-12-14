# Format of `feature.json`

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
