# Contributing to Agent Workbench

Thanks for your interest in contributing. Keep pull requests focused, small, and dependency-free.

## Rules

1. **Zero external dependencies:** `src/workbench_core/` must remain pure Python 3.11–3.13 standard library.
2. **Permissive licenses only:** Any vendored skill or code must carry an explicit `MIT`, `Apache-2.0`, `BSD`, or `ISC` license with no `GPL`/`AGPL`/`CC-BY-NC` terms.
3. **No personal paths or secrets:** Never commit `*.local.json` files, home directory paths, or credentials.
4. **Tests required:** Add deterministic `unittest` coverage for behavior changes and verify:
   ```bash
   PYTHONPATH=src python3 -B -m workbench_core --json verify-core
   ```
5. Rebuild `skills/registry/skills_index.json` via `workbench_core build-registry` whenever skills under `skills/core/` or `skills/third-party/` change.
