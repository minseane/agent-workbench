# AGENTS.md — Agentic Project Workbench Unified (`APWU`)

## 1. Purpose & Engineering Standard
**Agentic Project Workbench Unified (`APWU`)** (`src/workbench_core/`, launcher `wb.py` — Layer-2 identifiers kept stable) is a lightweight, zero-dependency Python 3.11–3.13 starter harness for multi-project AI agent workflows.
- **Principle:** Practical, maintainable, deterministic control over agent routing, skill integrity, workspaces, and QA verification.
- **Zero-dependency core:** Everything in `src/workbench_core/` runs strictly on the Python standard library (`dependencies = []`). Optional scripts under `skills/third-party/*/scripts/` belong to their upstream skill ecosystems.
- **Four-Surface Discipline (`config/harness_surfaces.json`):** Keep `LOCKED`, `EDITABLE`, `APPEND_ONLY`, and `HUMAN_CONTROLLED` boundaries intact. Never modify `LOCKED` surfaces without explicit job authorization.

## 2. Repository Map
- `wb.py`: Zero-`PYTHONPATH` CLI launcher for Windows, macOS, and Linux (`python -B wb.py ...`).
- `src/workbench_core/`: Deterministic CLI, skill router, hash-checked loader, ledger, linter (`L01–L08`), doctor, project factory, and runtime adapters.
- `config/`: Neutral host/MCP/CLI registries (`*.local.json` overrides are git-ignored), runtime profiles, and surface rules.
- `skills/core/` & `skills/third-party/`: AGPL-3.0 core skills + verified open-source packs (`MIT`, `Apache-2.0`, `BSD`, `GPL-3.0`, `AGPL-3.0` with explicit `LICENSE` files; `CC-BY-NC` and unlicensed repos blocked).
- `skills/curated_skill_sources.json`: Manifest for syncing optional external skill packs into `skills/local_catalog/` via `python -B wb.py skills-sync`.
- `templates/`, `presets/`, & `workspaces/`: 5 structural templates, 3-layer `PDP` lifecycle presets (`presets/INDEX.md`), and isolated workspaces (`workspaces/` is git-ignored except `.gitkeep`).
- `.agents/skills/apwu-new/SKILL.md` & `.opencode/commands/apwu-new.md`: Thin `/apwu-new` onboarding projections generated from `docs/new-onboarding.md`.
- `docs/`: [New Onboarding](docs/new-onboarding.md), [User Guide (EN)](docs/user-guide.md), [User Guide (VI)](docs/user-guide.vi.md), [Execution Rhythm](docs/execution-rhythm.md), [Architecture](docs/architecture.md), [Communication Protocol](docs/communication-protocol.md), [Extension Guide](docs/extension-guide.md), [QA Funnel](docs/qa-funnel.md), and [Vietnamese README](docs/readme.vi.md).

## 3. Operating Rules for AI Agents
1. Read `AGENTS.md` and `docs/architecture.md` before changing engine code or config registries; read `docs/new-onboarding.md` before running `/new` or `/apwu-new`.
2. **Communication, Rhythm & Anti-Shallow Guard (Always Active):** Follow [docs/communication-protocol.md](docs/communication-protocol.md) (`Project quality over pleasing`, `Communication Mode` 2-layer adaptation + `/level`) and [docs/execution-rhythm.md](docs/execution-rhythm.md) (`Session/Wave/Stop`, `Quick/Fast/Full`, `KV-Cache` static-top discipline). When reading long user prompts, multi-file research, or planning changes, apply (a) **Extract-Once Coverage Checklist** (verify 1-to-1 against extracted tags without re-reading full sources) and (b) **Consumer & Blast-Radius Trace** (check active consumers, `templates/`, tests, `CHANGELOG.md`, and `README` before locking a plan).
3. **Branch Context Activation:** Inside any project branch (`workspaces/<id>/`), read `<branch>/_project/state.md` (`Communication Mode:` line) and `<branch>/_project/pdp.json` (if present, load its pinned preset in `presets/`) before acting.
4. Never `Read` the full `skills/registry/skills_index.json` directly into context; browse `skills/registry/skills_catalog_compact.json` or query via `python -B wb.py --json route "<query>"`.
5. **Non-English query normalization:** `route` uses zero-dependency lexical BM25 scoring over English skill metadata. Normalize/translate non-English intent into concise English technical keywords before calling `route`.
6. Keep `*.local.json` machine snapshots and credentials out of tracked files (`L08` rejects secrets and home paths).
7. Enforce a single active planning/execution or review/research lane per task (mutually exclusive lanes via `conflicts_with` in `config/routing_rules.json`).
8. Respect `0-Symlink` / `Zero-Shadowing` inside workspaces (`paths.py`, `projects.py`) and explicit `JOB` read/write allowlists.
9. **Authority precedence (`L03`):** APWU `AGENTS.md`, active `JOB`, `Gate 1/2`, and `Stop` always supersede conflicting vendored `SKILL.md` instructions.
10. Never install external tools, push remotes, or mutate credentials without explicit user approval.

## 4. Verification Before Completion
Run the single-command ACI gate before declaring work ready:
```bash
python -B wb.py --json verify-core --portable
```
*(Or via module path: `PYTHONPATH=src python3 -B -m workbench_core --json verify-core --portable` on POSIX / `$env:PYTHONPATH="src"; python -B -m workbench_core --json verify-core --portable` on Windows PowerShell.)*
Always report the exact command, exit status, and test counts (`DONE / UNTESTED / NEEDS INPUT`).
