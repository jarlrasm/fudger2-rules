# Fudger rules

Game system rules for Fudger, a virtual tabletop. The app lives in the sibling repo `/home/jarl/Development/fudger2`; this repo holds the rules it loads and is served as static files by nginx (`Dockerfile`, `nginx.conf`).

## Layout

- `systems/` — one folder per game system: `.frules` rules, CSS, built-in libraries (`.json`), play guides (`guide.md`), licences, icons and PDFs. Every system is registered in `systems/rules.json`. Name generators are in `systems/names/`. Everything here is served to the app as `/systems/...`.
- `tools/` — Python scripts that import open content into libraries and check them.
- `docs/` — documentation for people and agents working on the rules:
  - [docs/frules-reference.md](docs/frules-reference.md) — the frules language. A link to `systems/frules-reference.md`, which stays there because the app's rules REPL loads it from `/systems/` and the app's tests mount only `systems/`. Keep code paths, branches and tools out of it.
  - [docs/frules-internals.md](docs/frules-internals.md) — where the parser and interpreter live in the app repo, how to test, and the tools in this repo.

## Skills

Skills are task instructions in the open `SKILL.md` format: a folder with a `SKILL.md` whose front matter has a `name` and a `description` saying when to use it. They live in `.claude/skills/`, and `.agents/skills` links to the same folder for agents that look there.

| Skill | Use it when |
|---|---|
| [frules](.claude/skills/frules/SKILL.md) | Adding a game system, changing sheets, library types, formulas, dice rolls, extensions, name generators or wizards, or fixing a `.frules` parse error. |

Read the skill's `SKILL.md` before starting such a task, and the files it links to (`reference.md` and `internals.md` in the skill folder are links to the files above).
