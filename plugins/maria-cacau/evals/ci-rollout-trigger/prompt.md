---
name: ci-rollout-trigger
description: A request to take one CI change to every Maria Cacau repository invokes the ci-rollout skill.
tags: [trigger, ci-rollout]
runs: 1
max_turns: 6
timeout_seconds: 120
allowed_tools: [Read, Glob, Grep, Skill]
---
Atualiza a CI de todos os repositórios da Maria Cacau: o pr.yml de todo mundo passa a usar o parâmetro novo pr-title, card KTK-999.
