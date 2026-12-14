---
name: app-driver-trigger
description: app-driver fires when the user asks to try a change in the app itself.
tags: [trigger, app-driver]
runs: 1
max_turns: 6
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
---
Mudei a tela de Entregas. Usa o app e vê se a consulta continua funcionando, inclusive quando falta internet.
