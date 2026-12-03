# AGENTS.md — Agent Workbench

## 1. Purpose & Engineering Standard
`agent-workbench` is a lightweight, zero-dependency Python 3.11–3.13 starter harness for multi-project AI agent workflows (`src/workbench_core/`).
- **Principle:** Practical, maintainable, deterministic control over agent routing, skill integrity, workspaces, and QA verification.
- **Zero-dependency core:** Everything in `src/workbench_core/` runs strictly on the Python standard library (`dependencies = []`). Optional scripts under `skills/third-party/*/scripts/` belong to their upstream skill ecosystems.
- **Four-Surface Discipline (`config/harness_surfaces.json`):** Keep `LOCKED`, `EDITABLE`, `APPEND_ONLY`, and `HUMAN_CONTROLLED` boundaries intact. Never modify `LOCKED` surfaces without explicit job authorization.

## 2. Repository Map
- `wb.py`: Zero-`PYTHONPATH` CLI launcher for Windows, macOS, and Linux (`python wb.py ...`).
- `src/workbench_core/`: Deterministic CLI, skill router, hash-checked loader, ledger, linter (`L01–L08`), doctor, project factory, and runtime adapters.
- `config/`: Neutral host/MCP/CLI registries (`*.local.json` overrides are git-ignored), runtime profiles, and surface rules.
- `skills/core/` & `skills/third-party/`: AGPL-3.0 core skills + verified open-source packs (`MIT`, `Apache-2.0`, `BSD`, `GPL-3.0`, `AGPL-3.0` with explicit `LICENSE` files; `CC-BY-NC` and unlicensed repos blocked).
- `skills/curated_skill_sources.json`: Manifest for syncing optional external skill packs into `skills/local_catalog/` via `python wb.py skills-sync`.
- `templates/` & `workspaces/`: Isolated project branch scaffolding (`workspaces/` is git-ignored except `.gitkeep`, so subprojects inside `workspaces/<id>/` may run independent `git init`).
- `docs/`: [Architecture](docs/architecture.md), [Communication Protocol](docs/communication-protocol.md), [Extension Guide](docs/extension-guide.md), [QA Funnel](docs/qa-funnel.md), and [Vietnamese Guide](docs/readme.vi.md).

## 3. Operating Rules for AI Agents
1. Read `AGENTS.md` and `docs/architecture.md` before changing engine code or config registries.
2. Never `Read` the full `skills/registry/skills_index.json` directly into context; browse `skills/registry/skills_catalog_compact.json` or query via `python wb.py --json route "<query>"`.
3. **Non-English query normalization:** `route` uses zero-dependency lexical BM25 scoring over English skill metadata. Whenever the user writes in another language (for example Vietnamese), normalize/translate the task intent into concise English technical keywords before calling `python wb.py --json route "<english keywords>"`.
4. Keep `*.local.json` machine snapshots and credentials out of tracked files (`L08` rejects secrets and home paths).
5. Enforce a single active planning/execution or review/research lane per task (mutually exclusive lanes via `conflicts_with` in `config/routing_rules.json`).
6. Respect `0-Symlink` / `Zero-Shadowing` inside workspaces (`paths.py`, `projects.py`) and explicit `JOB` read/write allowlists.
7. Never install external tools, push remotes, or mutate credentials without explicit user approval.

## 4. Verification Before Completion
Run the single-command ACI gate before declaring work ready:
```bash
python -B wb.py --json verify-core --portable
```
*(Or via module path: `PYTHONPATH=src python3 -B -m workbench_core --json verify-core --portable` on POSIX / `$env:PYTHONPATH="src"; python -B -m workbench_core --json verify-core --portable` on Windows PowerShell.)*
Always report the exact command, exit status, and test counts (`DONE / UNTESTED / NEEDS INPUT`).
