# Core Architecture Map

One-page guide to `agent-workbench` modules (`src/workbench_core/`), dependency flow, and safety invariants.

## 1. Layered Module Map

```text
cli.py / doctor.py  ->  workflow.py / orchestration.py / projects.py / ledger.py
                    ->  router.py / loader.py / catalog.py / skills_sync.py
                    ->  host.py / runtimes.py / sync_capabilities.py / linter.py
                    ->  layout.py / paths.py / models.py / frontmatter.py
```

| Module | Responsibility |
|---|---|
| `layout.py` | Detects OSS (`config/`, `skills/`, `workspaces/`) vs Core directory layouts (`detect_layout`, `discover_repo_root`) |
| `paths.py` | Safe relative POSIX paths, junction/symlink rejection (`is_junction`), SHA-256 `stable_read`, canonical JSON serialization |
| `catalog.py` & `loader.py` | Reproducible `skills_index.json` validation (`build_oss`, `validate_oss`), permissive license guard, hash-checked reads |
| `skills_sync.py` | Stdlib-only downloader extracting curated external GitHub archives into git-ignored `skills/local_catalog/` |
| `router.py` & `workflow.py` | Lexical + trigger skill selection bounded by `Job` read/write allowlists (`models.py`) |
| `projects.py` & `orchestration.py` | Registry-backed branch creation under `workspaces/`, locked atomic state writes, hash-chained lifecycle & tasks |
| `host.py`, `runtimes.py`, `sync_capabilities.py` | Read-only host capability inventory (`*.local.json` overrides), OS-aware CLI probing, QA runtime fallback |
| `linter.py`, `doctor.py`, `cli.py` | Fast `L01–L08` checks, read-only `doctor` diagnostics, unified `verify-core` gate |

## 2. Hard Invariants

1. **Zero external runtime dependencies:** Pure Python 3.11–3.13 standard library only (`dependencies = []`).
2. **Permissive vendored licenses only:** Every pack in `skills/third-party/` must include a verified `MIT` / `Apache-2.0` / `BSD` / `ISC` license file.
3. **Zero symlinks inside workspaces:** `safe_path()` and `confined()` reject symlinks, Windows junctions, and escapes.
4. **Fail-safe host separation:** Tracked `config/*.json` files remain neutral; machine snapshots stay in git-ignored `config/*.local.json`.
5. **Single QA gate:** Run `PYTHONPATH=src python3 -B -m workbench_core --json verify-core` after any code, config, or skill change.
