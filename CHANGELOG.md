# Changelog

All notable changes to `agent-workbench` are documented here.
Releases follow SemVer and a 3-tier cadence (same-day hotfix, QA-gated feature batch, weekly maintenance polish).

## [Unreleased] - 2026-12-03

### Added
- **Zero-`PYTHONPATH` launcher (`wb.py`)** and PEP 517 `[build-system]` block in `pyproject.toml`, plus `WORKBENCH_ROOT` and `Path.cwd()` fallback in `layout.discover_repo_root()` for installed usage.
- **10 verified permissive skills** (`73` third-party + `3` core = `76` total across `9` packs): added `anthropic-pdf` (`Apache-2.0`), `diagnosing-superpowers`, `grill-with-docs`, `security-review`, `tronghieu-agent-skills` (`critical-thinking`, `deep-reader`, `diataxis-writer`, `problem-solver`), and `addyosmani-agent-skills` (`planning-and-task-breakdown`, `security-and-hardening`).
- **Expanded stdlib unit test suite** (`tests/test_layout_and_paths.py`, `tests/test_router_and_loader.py`, `tests/test_ledger_and_projects.py`, `tests/test_runtimes_and_sync.py`) alongside updated `tests/test_starter.py`.
- **1-Minute AI Agent onboarding & non-English routing guidance** across `README.md`, `docs/readme.vi.md`, `AGENTS.md`, and `skills/core/workbench-router/SKILL.md`.
- **Windows `MAX_PATH` (>120 char) early warning** in `doctor`, `stdin=subprocess.DEVNULL` + `GIT_TERMINAL_PROMPT=0` across probe/runner subprocesses, and friendly `build-registry` hints on OSS checksum drift in `catalog.validate_oss`.
- Symmetric `conflicts_with` lane mutexes for `code-review` <-> `requesting-code-review` and `research` <-> `deep-research`.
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
- 3 original MIT core skills (`workbench-router`, `qa-funnel`, `release-hygiene`) plus 64 curated permissive third-party skills (`MIT` / `Apache-2.0`) across 7 upstream repositories.
- Stdlib-only `skills-sync` CLI for optional external packs into git-ignored `skills/local_catalog/`.
- GitHub Actions CI matrix across `ubuntu-latest` and `windows-latest` on Python 3.11, 3.12, and 3.13.
