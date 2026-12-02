# AGENTS.md — Agent Workbench

## 1. Purpose & Engineering Standard
`agent-workbench` is a lightweight, zero-dependency Python 3.11–3.13 starter harness for multi-project AI agent workflows (`src/workbench_core/`).
- **Principle:** Practical, maintainable, deterministic control over agent routing, skill integrity, workspaces, and QA verification.
- **Zero-dependency core:** Everything in `src/workbench_core/` runs strictly on the Python standard library (`dependencies = []`).
- **Four-Surface Discipline (`config/harness_surfaces.json`):** Keep `LOCKED`, `EDITABLE`, `APPEND_ONLY`, and `HUMAN_CONTROLLED` boundaries intact. Never modify `LOCKED` surfaces without explicit job authorization.

## 2. Repository Map
- `src/workbench_core/`: Deterministic CLI, skill router, hash-checked loader, ledger, linter (`L01–L08`), doctor, project factory, and runtime adapters.
- `config/`: Neutral host/MCP/CLI registries (`*.local.json` overrides are git-ignored), runtime profiles, and surface rules.
- `skills/core/` & `skills/third-party/`: MIT core skills + permissive third-party packs with verified `LICENSE` files.
- `skills/curated_skill_sources.json`: Manifest for syncing optional external skill packs into `skills/local_catalog/` via `workbench_core skills-sync`.
- `templates/` & `workspaces/`: Isolated project branch scaffolding (`workspaces/` is git-ignored except `.gitkeep`).
- `docs/`: [Architecture](docs/architecture.md), [Communication Protocol](docs/communication-protocol.md), [Extension Guide](docs/extension-guide.md), [QA Funnel](docs/qa-funnel.md), and [Vietnamese Guide](docs/readme.vi.md).

## 3. Operating Rules for AI Agents
1. Read `AGENTS.md` and `docs/architecture.md` before changing engine code or config registries.
2. Never `Read` the full `skills/registry/skills_index.json` directly into context; browse `skills/registry/skills_catalog_compact.json` or query via `python3 -m workbench_core --json route`.
3. Keep `*.local.json` machine snapshots and credentials out of tracked files (`L08` rejects secrets and home paths).
4. Enforce a single active planning/execution orchestrator per task (mutually exclusive lanes via `conflicts_with` in `config/routing_rules.json`).
5. Respect `0-Symlink` / `Zero-Shadowing` inside workspaces (`paths.py`, `projects.py`) and explicit `JOB` read/write allowlists.
6. Never install external tools, push remotes, or mutate credentials without explicit user approval.

## 4. Verification Before Completion
Run the single-command ACI gate before declaring work ready:
```bash
PYTHONPATH=src python3 -B -m workbench_core --json verify-core --portable
```
On Windows PowerShell:
```powershell
$env:PYTHONPATH = "src"; python -B -m workbench_core --json verify-core --portable
```
Always report the exact command, exit status, and test counts (`DONE / UNTESTED / NEEDS INPUT`).
