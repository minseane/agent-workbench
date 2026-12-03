# Three-Tier QA Funnel

Never rely solely on unisolated self-review for non-trivial changes. Run verification strictly from cheapest deterministic checks upward:

## Tier 0 — Deterministic Python Gate (Mandatory, 0 Tokens)
Run before every commit or PR:
```bash
PYTHONPATH=src python3 -B -m workbench_core --json verify-core --portable
```
Executes in fail-fast order: `lint (L01–L08)` -> `validate` (skill SHA-256 & license checks) -> `doctor` -> `unittest`.

## Tier 1 — Fast Surface Sweep (Read-Only)
When changes span multiple modules, docs, or skills, run a lightweight read-only sweep over changed files to catch edge cases, missing assertions, or doc drift.

## Tier 2 — Blind Deep Review (Compact Context)
Send only the exact diff/target files (without builder rationale) to an independent model/CLI (`codex` or `claude-code` in read-only mode) or a fresh-context blind subagent if external CLIs are unavailable or out of quota.

- `OpenCodeCLIAdapter` intentionally refuses `write=False` read-only execution because its CLI cannot enforce a read-only sandbox flag; use `codex` or `claude-code` for read-only CLI runs.
- Runtime profiles and model aliases are operator-configurable via git-ignored `config/runtime_profiles.local.json`.
- `doctor` and `verify-core` report `"qa_evidence_status": "PLANNED_FROM_EXECUTABLE_PRESENCE"` because executable detection shows availability, not that a review already executed.
- Always record honest provenance (`CROSS_MODEL` vs `FRESH_CONTEXT_SAME_HOST`) in your QA receipt or PR summary.
