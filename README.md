# Agent Workbench

*Read this in Vietnamese: [docs/readme.vi.md](docs/readme.vi.md)*

A zero-dependency Python 3.11–3.13 AI agent harness starter: deterministic skill routing, SHA-256 verified skill loading, isolated project branches, local/CI portability checks, and multi-runtime QA fallback.

## Features

- **Zero external dependencies:** Pure Python standard library (`dependencies = []`) running cleanly on Linux, macOS, and Windows.
- **Deterministic Skills & SHA-256 Loader:** Verified skill index (`skills/registry/skills_index.json`), license checks (`MIT` / `Apache-2.0`), and exact hash readback before execution.
- **4-Surface Safety (`config/harness_surfaces.json`):** Enforces `LOCKED`, `EDITABLE`, `APPEND_ONLY`, and `HUMAN_CONTROLLED` boundaries plus symlink/junction rejection.
- **Unified ACI Verification (`verify-core`):** Runs fast linter (`L01–L08`), registry & skill validation, read-only `doctor` diagnostics, and `unittest` in one fail-fast command.
- **Clean Local Overrides (`*.local.json`):** Keeps machine-specific `cli_registry.local.json`, `mcp_registry.local.json`, `plugin_registry.local.json`, and `runtime_profiles.local.json` git-ignored.
- **Curated External Sync (`skills-sync`):** Pulls optional external packs into git-ignored `skills/local_catalog/` without Git submodules.

## Quickstart

### Linux / macOS
```bash
PYTHONPATH=src python3 -B -m workbench_core --json doctor
PYTHONPATH=src python3 -B -m workbench_core --json verify-core
```

### Windows (PowerShell)
```powershell
$env:PYTHONPATH = "src"
python -B -m workbench_core --json doctor
python -B -m workbench_core --json verify-core
```

## Common CLI Commands

Run via `python3 -m workbench_core` (or `workbench-core` after installing the package):

| Command | Purpose |
|---|---|
| `python3 -m workbench_core --json doctor` | Zero-token environment, lint, catalog, and QA fallback check |
| `python3 -m workbench_core --json verify-core` | Run full gate: `lint -> validate -> doctor -> unittest` |
| `python3 -m workbench_core --json route "<query>"` | Route a task query to matching active skills |
| `python3 -m workbench_core --json validate` | Verify skill registry, SHA-256 checksums, and upstream licenses |
| `python3 -m workbench_core --json skills-sync --list` | List curated optional skill sources |
| `python3 -m workbench_core --json sync-capabilities --dry-run` | Preview host CLI/MCP probe results |

## Architecture & Docs

- [AGENTS.md](AGENTS.md) — Agent operating contract and verification workflow
- [docs/architecture.md](docs/architecture.md) — One-page module map and invariants
- [docs/extension-guide.md](docs/extension-guide.md) — How to add ADE adapters, templates, linters, and skill sources
- [docs/qa-funnel.md](docs/qa-funnel.md) — 3-tier verification and cross-model QA fallback policy
- [docs/communication-protocol.md](docs/communication-protocol.md) — Calibrated review & pushback guidelines

## Credits & Third-Party Skills

All 64 vendored third-party skills carry permissive upstream licenses (`MIT` or `Apache-2.0`). Full license texts live in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) and inside each pack under `skills/third-party/`:

| Pack | Count | License | Upstream Repository |
|---|---:|---|---|
| `obra-superpowers` | 14 | MIT | [obra/superpowers](https://github.com/obra/superpowers) |
| `mattpocock-skills` | 14 | MIT | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `everything-claude-code` | 20 | MIT | [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code) |
| `context-engineering-skills` | 11 | MIT | [muratcankoylan/Agent-Skills-for-Context-Engineering](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering) |
| `awesome-copilot` | 2 | MIT | [github/awesome-copilot](https://github.com/github/awesome-copilot) |
| `poka-yoke` | 1 | MIT | [rainmanjam/poka-yoke](https://github.com/rainmanjam/poka-yoke) |
| `anthropic-skills` | 2 | Apache-2.0 | [anthropics/skills](https://github.com/anthropics/skills) |

## Release Cadence

1. **Hotfix (`vX.Y.Z+1` — same day):** Runtime breakage, data loss, or security/leak fixes.
2. **Feature Release (`vX.Y+1.0` — after QA or 2–3 day batch):** Significant new capabilities or architecture upgrades.
3. **Maintenance (`vX.Y.Z+1` — weekly batch):** Docs, refactoring, and minor polish grouped into periodic GitHub Releases.

## License

MIT — see [LICENSE](LICENSE).
