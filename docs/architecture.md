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
| `skills_sync.py` | Stdlib-only downloader staging curated GitHub archives into git-ignored `skills/local_catalog/` (`STAGED_ONLY_NOT_AUTO_ROUTED`) |
| `router.py` & `workflow.py` | Lexical + trigger skill selection bounded by `Job` read/write allowlists (`models.py`); `build_oss` keeps static `CORE`/`GENERAL` scopes |
| `projects.py` & `orchestration.py` | Registry-backed branch creation under `workspaces/`, locked atomic state writes, hash-chained lifecycle & tasks |
| `host.py`, `runtimes.py`, `sync_capabilities.py` | Live-overlaid host inventory (`cli`/`mcp`/`plugin` + endpoint `identity_hash`), OS-aware probing, QA runtime fallback |
| `linter.py`, `doctor.py`, `cli.py` | Fast `L01–L08` checks (`--base-ref`, optional `private_leak_rules.json`), `doctor` diagnostics, unified `verify-core` gate |

## 2. Hard Invariants

1. **Zero external runtime dependencies:** Pure Python 3.11–3.13 standard library only (`dependencies = []`).
2. **AGPL-3.0 compatible vendored licenses only:** Every pack in `skills/third-party/` must include a verified `MIT`, `Apache-2.0`, `BSD`, `GPL-3.0`, or `AGPL-3.0` license file (`CC-BY-NC` and unlicensed repos are strictly rejected).
3. **Zero symlinks inside workspaces:** `safe_path()` and `confined()` reject symlinks, Windows junctions, and escapes.
4. **Fail-safe host & inventory separation:** Tracked `config/*.json` remain neutral (`runtime_profiles.json` defines invocation flags; `cli`/`mcp`/`plugin` registries capture host observations); local state stays in git-ignored `config/*.local.json`.
5. **Local vs CI locked-surface policy:** Default starter CI runs portable Tier 0 (`python -B wb.py --json verify-core --portable`, where `L07` visibly reports `SKIP`). `--check-diff --base-ref <base>` and `--allow-locked-job` are local developer/operator guardrails; independent PR enforcement requires branch protection plus trusted base policy outside the PR branch.
6. **Runtime & branch boundaries:** `TaskStore` leases serialize cooperative single-writer branch operations, and runtime timeout kills the immediate child subprocess cleanly within stdlib boundaries (not OS process-tree/cgroup isolation).
7. **Single QA gate:** Run `python -B wb.py --json verify-core` (or `--portable` for neutral baseline checks) after any code, config, or skill change.
