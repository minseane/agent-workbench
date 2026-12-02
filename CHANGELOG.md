# Changelog

All notable changes to `agent-workbench` are documented here.
Releases follow SemVer and a 3-tier cadence (same-day hotfix, QA-gated feature batch, weekly maintenance polish).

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
