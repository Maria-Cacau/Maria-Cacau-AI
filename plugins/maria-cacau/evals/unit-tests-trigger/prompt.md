---
name: unit-tests-trigger
description: A request to write the unit tests of a rule invokes the unit-tests skill.
tags: [trigger, unit-tests]
runs: 1
max_turns: 6
timeout_seconds: 150
allowed_tools: [Read, Glob, Grep, Skill]
---
Faz os testes unitários da regra de desconto do app da Maria Cacau e já entrega o PR.
