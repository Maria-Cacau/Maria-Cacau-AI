---
name: python-standards
description: Where the Maria Cacau Python rules live and what to check before handing code over — architecture, conventions, naming and docstring language, tests, design system rules. Use before writing or reviewing Python in any Maria Cacau repository (Maria-Cacau-App, MC-DesignSystem, Maria-Cacau-Actions and the modules to come), and when the user says "segue o padrão", "cria uma feature nova", "isso tá no padrão?", "confere o padrão do código", "follow the standard", "is this code up to standard?".
---

# Maria Cacau Python standards

This skill is a **map**, not a copy: every rule has one home, in
[Maria-Cacau-Docs](https://github.com/Maria-Cacau/Maria-Cacau-Docs) or, for the design system, in its
[wiki](https://github.com/Maria-Cacau/MC-DesignSystem/wiki/Home). Read the page before deciding; when
a page and this skill disagree, the page wins and this skill is fixed.

Read a page with `gh api repos/Maria-Cacau/Maria-Cacau-Docs/contents/<path> -H "Accept: application/vnd.github.raw"`
(or from a local clone on `main`).

## Read before starting

| Task | Read | Then copy |
|---|---|---|
| Feature in the app | `architecture/clean-architecture/overview.md`, `code/conventions.md`; a screen, also `code/pyqt.md` | The neighbouring feature that solves the same problem |
| App infrastructure (storage, observability, network) | `architecture/clean-architecture/app-infrastructure.md`, `architecture/networking/overview.md` | The existing `core/` module |
| Local backend | `backend/overview.md`, `backend/local-integration.md`, `decisions/0011-backend-local.md` | An existing route file |
| Names, docstrings, comments | `code/language.md`, `decisions/0008-docstrings-pt-br.md` | — |
| Tests | `code/testing.md`, `decisions/0007-testes-pytest-qt.md` | The test of the neighbouring class (the `unit-tests` skill writes and reviews them) |
| Design system component | `code/conventions.md`, `code/pyqt.md`, `code/checklist.md`; Wiki: Home, Arquitetura, Componentes, Docstrings, Testes | The neighbouring component |
| Branches, PRs and evidence | `workflow/git.md`, `workflow/evidence.md` | — (the `git-flow` skill runs it) |

**The reference file wins.** When there is a neighbouring feature or component, the new code solves
the problem the way it does: same structure, same mechanisms, less code — never a more elaborate
mechanism the reference doesn't use.

## Check before handing over

Each item points to its home; open it when in doubt.

| Check | Home |
|---|---|
| Names in English; docstrings in pt-BR | `code/language.md` |
| Comment only for a non-obvious why, never tied to the session | `code/language.md` |
| A closed set of values is an enum, never a string; a variable is named by its purpose | `code/language.md` |
| Imports inside a package are relative; `__init__.py` is the public API | `code/conventions.md` |
| A component's helper files are in its `_internal/`, generic pieces in `shared/`; one subject per method | `code/conventions.md` |
| The slips that only a review used to catch: structure, tests, before pushing | `code/checklist.md` |
| In PyQt code: size, painting, keyboard, focus, search list | `code/pyqt.md` |
| Every user-visible text lives in `strings.py` | `code/conventions.md` |
| Layers only import what the dependency table allows | `architecture/clean-architecture/overview.md` |
| Tests mirror `src/`, one file per class, Given/When/Then | `code/testing.md` |
| DS types carry the `DS` prefix; colors only from the palette; images only through `DSImage` | DS wiki |
| Public DS widgets accept `identifier=` and have a story | DS wiki |

A rule that a tool can check (ruff, a test) is checked by the tool, not by reading: run it.
