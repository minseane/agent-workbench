# Changelog

All notable changes to `agent-workbench` are documented here.
Releases follow SemVer and a 3-tier cadence (same-day hotfix, QA-gated feature batch, weekly maintenance polish).

## [1.2.0] - 2026-12-03

### Fixed
- **Runtime & Atomic File Hardening (`C01–C03`, `M02`, `M09`):**
  - Replaced hardcoded `"10_projects"` path checks in `runtimes.py` with `detect_layout(workspace).projects_dir` so `workspaces/` isolation and writer leases work in OSS layouts.
  - Enforced a unified deadline across `stdin`, `proc.wait()`, and `stdout`/`stderr` reader threads in `_run_streaming()`.
  - Hardened atomic writes (`sync_capabilities.py`, `catalog.py`) with `tempfile.mkstemp()` + `os.fsync()` + `os.replace()`.
  - Added preflight collision/hash checks before writing `.intent.json` and safe `samefile`/SHA-256 verification before cleanup in `orchestration.py` (`integrate()`).
- **Linter, Registry, Host, Sync, Ledger & Test Runner Hardening (`M01`, `M06`, `M08`, `M11–M15`, `M17`):**
  - Added `L07` `--base-ref <ref>` diff verification and `--portable` propagation across `lint` and `verify-core`, plus explicit `checks`/`skipped_checks` reporting.
  - Made `catalog.build_oss()` emit workspace-agnostic `["CORE", "GENERAL"]` scopes so local `workspaces/` never mutate tracked `skills_index.json`.
  - Connected `host.adapter(name, root=...)` to live local `cli`/`mcp`/`plugin` inventory overlays, and added sanitized MCP `identity_hash` checks in `sync_capabilities.py` so endpoint changes cannot inherit stale `VERIFIED` proof.
  - Required non-zero test execution (`tests_ran > 0`) in `verify-core` and `eval`, and explicit 180s timeout handling in `verify-core`'s test runner while pruning `.venv/`/`node_modules/`/`workspaces/`/`skills/local_catalog/` during recursive lint/test scans.
  - Narrowed `ledger.SENSITIVE` to credential assignments/tokens while tightening credential-store path checks and splitting orphan-workspace errors in `ProjectFactory.create()`.
  - Removed all private/internal repository identifiers from OSS `linter.py`, `host.py`, and `tests/test_starter.py`, moving optional domain/leak patterns to an opt-in `config/private_leak_rules.json` file.

### Added
- **Security & Routing Regression Suites (`RS-C04`, `RS-C10`):** Added skill/prompt non-execution, symlink/escape denial, labeled routing corpus (`tests/test_router_corpus.py`), and Batch A+B regression coverage across `tests/`.
- **Honest Staging & QA Provenance (`M03`, `m01–m04`):** `skills-sync` reports `"activation": "STAGED_ONLY_NOT_AUTO_ROUTED"`, `resolve_qa_runtime` reports `"evidence_status": "PLANNED_FROM_EXECUTABLE_PRESENCE"`, and docs reflect `AGPL-3.0` + exact CLI examples.

## [1.1.0] - 2026-12-03

### Changed
- **Root License & OSS Compliance Gate (`AGPL-3.0`):** Switched `agent-workbench` root `LICENSE`, `pyproject.toml`, and `skills/core/` to **GNU AGPL-3.0**, updating `catalog.verify_upstream_license` to verify explicit `MIT`, `Apache-2.0`, `BSD`, `GPL-3.0`, and `AGPL-3.0` packs while continuing to strictly block `CC-BY-NC` and repositories lacking a `LICENSE` file.

### Added
- **Zero-`PYTHONPATH` launcher (`wb.py`)** and PEP 517 `[build-system]` block in `pyproject.toml`, plus `WORKBENCH_ROOT` (strict validation) and `Path.cwd()` fallback in `layout.discover_repo_root()`.
- **Expanded OSS skill catalog to `95` canonical skills (`3` core `AGPL-3.0` + `92` third-party across `14` verified packs):**
  - Unlocked **`basic-memory`** (`7` `AGPL-3.0` memory skills) and **`tracecat-skills`** (`security-audit`, `AGPL-3.0`).
  - Added **`gstack`** (`5` `MIT` review/planning skills), **`tronghieu-agent-skills`** (`4` `MIT` analysis/writing skills), **`addyosmani-agent-skills`** (`4` `MIT` planning/architecture/security skills), **`osipchuk-agent-skills`** (`2` `MIT` ADR & steelmanning skills), **`openai-skills`** (`cli-creator`, `Apache-2.0`), **`anthropic-pdf`** (`Apache-2.0`), **`diagnosing-superpowers`** (`MIT`), **`grill-with-docs`** & **`wayfinder`** (`MIT`), and **`security-review`** (`MIT`).
- **Expanded stdlib unit test suite** (`tests/test_layout_and_paths.py`, `tests/test_router_and_loader.py`, `tests/test_ledger_and_projects.py`, `tests/test_runtimes_and_sync.py`) alongside updated `tests/test_starter.py`.
- **1-Minute AI Agent onboarding & non-English routing guidance** across `README.md`, `docs/readme.vi.md`, `AGENTS.md`, and `skills/core/workbench-router/SKILL.md`.
- **Windows `MAX_PATH` (>120 char) early warning** in `doctor`, `stdin=subprocess.DEVNULL` + `GIT_TERMINAL_PROMPT=0` across subprocesses, and friendly `build-registry` hints on OSS checksum drift.
- Symmetric `conflicts_with` lane mutexes for `code-review` <-> `requesting-code-review`, `research` <-> `deep-research`, and `security-audit` <-> `security-review`.
- Added `macos-latest` to the GitHub Actions CI matrix (`ubuntu-latest`, `macos-latest`, `windows-latest` x Python `3.11–3.13`).

### Removed
- Removed the 157-byte Claude-only alias stub `grill-me` (replaced cleanly by `grilling` and `grill-with-docs`).

## [1.0.0] - 2026-12-03

### Added
- Zero-dependency Python 3.11–3.13 `workbench_core` engine under `src/workbench_core/`.
- Deterministic Skills & compact catalog (`skills_catalog_compact.json` < 25 KB alongside SHA-256 `skills_index.json`) plus planning/execution lane mutex rules (`conflicts_with`).
- Clean OSS layout abstraction (`layout.py`) supporting project scaffolding (`templates/`, `workspaces/`), SHA-256 skill validation, and 4-surface enforcement (`config/harness_surfaces.json`).
- Unified ACI verification gate (`verify-core`: `lint -> validate -> doctor -> unittest`).
- Zero-token diagnostics (`doctor`) with external CLI failure classification and QA fallback chain.
- 3 original MIT core skills (`workbench-router`, `qa-funnel`, `release-hygiene`) plus 64 curated permissive third-party skills across 7 upstream repositories.
- Stdlib-only `skills-sync` CLI for optional external packs into git-ignored `skills/local_catalog/`.
- GitHub Actions CI matrix across `ubuntu-latest` and `windows-latest` on Python 3.11, 3.12, and 3.13.
