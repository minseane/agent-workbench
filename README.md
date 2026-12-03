# Agent Workbench

*Read this in Vietnamese: [docs/readme.vi.md](docs/readme.vi.md)*

A zero-dependency Python 3.11–3.13 AI agent harness starter (`AGPL-3.0`): deterministic skill routing, SHA-256 verified skill loading, isolated project workspaces, local/CI portability checks, and multi-runtime QA fallback.

## 1-Minute Start with Your AI Agent

Paste this prompt into Claude Code, Antigravity, Cursor, or Codex inside this repository:

> Read `AGENTS.md` and browse `skills/registry/skills_catalog_compact.json`. Run `python wb.py --json verify-core --portable`, route your task with `python wb.py --json route "<query>"`, and load verified skills with `python wb.py --json load <skill_id> --job <JOB.json>`.

## Features

- **Zero-dependency core:** Pure Python standard library inside `src/workbench_core/` (`dependencies = []`), running cleanly on Linux, macOS, and Windows. *(Optional helper scripts under `skills/third-party/*/scripts/` belong to their upstream ecosystems.)*
- **Deterministic Skills & SHA-256 Loader:** `3` core AGPL-3.0 skills + `92` verified OSS skills (`MIT`, `Apache-2.0`, `BSD`, `GPL-3.0`, `AGPL-3.0`), indexed in `skills/registry/skills_catalog_compact.json` (< 48 KB) with strict SHA-256 readback from `skills/registry/skills_index.json`. `CC-BY-NC` and unlicensed repos are strictly blocked from vendoring.
- **4-Surface Safety (`config/harness_surfaces.json`):** Separates `LOCKED`, `EDITABLE`, `APPEND_ONLY`, and `HUMAN_CONTROLLED` boundaries plus symlink/junction rejection (`L07` `--check-diff` is an optional local/operator check; starter CI runs `--portable` with visible `L07 SKIP`, so use branch protection for trusted PR enforcement).
- **Unified ACI Verification (`verify-core`):** Runs fast linter (`L01–L08`), registry & skill license validation, read-only `doctor` diagnostics, and `unittest` in one fail-fast command.
- **Clean Workspace & Local Isolation:** `workspaces/<project>/` is git-ignored so each subproject can safely run its own `git init`; machine overrides (`*.local.json`) remain untracked.
- **Curated External Sync (`skills-sync`):** Pulls optional external packs into git-ignored `skills/local_catalog/` using pure stdlib `urllib` + `zipfile` (no Git submodules).

## Quickstart

`wb.py` injects `src/` automatically across Windows, macOS, and Linux (no `PYTHONPATH` required; use `python3` on POSIX if needed, or run `pip install -e .` for `workbench-core`):

```bash
python -B wb.py --json doctor
python -B wb.py --json verify-core
```

## Common CLI Commands

| Command | Purpose |
|---|---|
| `python wb.py --json doctor` | Zero-token environment, path-length, lint, catalog, and QA fallback check |
| `python wb.py --json verify-core` | Run full gate: `lint -> validate -> doctor -> unittest` |
| `python wb.py --json route "<query>"` | Route an English technical query to matching active skills |
| `python wb.py --json load <skill_id> --job <JOB.json>` | Hash-verified readback of a selected skill bounded by a JOB |
| `python wb.py --json validate` | Verify skill registry, SHA-256 checksums, and OSS licenses |
| `python wb.py --json build-registry` | Rebuild `skills_index.json` & `skills_catalog_compact.json` after editing a skill |
| `python wb.py --json skills-sync --list` | List curated optional skill sources |
| `python wb.py --json sync-capabilities --dry-run` | Preview host CLI/MCP probe results |

## Architecture & Docs

- [AGENTS.md](AGENTS.md) — Agent operating contract and verification workflow
- [docs/architecture.md](docs/architecture.md) — One-page module map and invariants
- [docs/extension-guide.md](docs/extension-guide.md) — How to add ADE adapters, templates, linters, and skill sources
- [docs/qa-funnel.md](docs/qa-funnel.md) — 3-tier verification and cross-model QA fallback policy
- [docs/communication-protocol.md](docs/communication-protocol.md) — Calibrated review & pushback guidelines

## Credits & Third-Party Skills (`92` Across `14` Packs)

Pack summaries live in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md), and verbatim upstream license texts live inside each pack under `skills/third-party/`:

| Pack | Count | License | Upstream Repository |
|---|---:|---|---|
| `obra-superpowers` | 15 | MIT | [obra/superpowers](https://github.com/obra/superpowers) |
| `mattpocock-skills` | 15 | MIT | [mattpocock/skills](https://github.com/mattpocock/skills) |
| `everything-claude-code` | 21 | MIT | [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code) |
| `context-engineering-skills` | 11 | MIT | [muratcankoylan/Agent-Skills-for-Context-Engineering](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering) |
| `gstack` | 5 | MIT | [garrytan/gstack](https://github.com/garrytan/gstack) |
| `tronghieu-agent-skills` | 4 | MIT | [tronghieu/agent-skills](https://github.com/tronghieu/agent-skills) |
| `addyosmani-agent-skills` | 4 | MIT | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) |
| `awesome-copilot` | 2 | MIT | [github/awesome-copilot](https://github.com/github/awesome-copilot) |
| `osipchuk-agent-skills` | 2 | MIT | [Osipchuk/agent-skills](https://github.com/Osipchuk/agent-skills) |
| `poka-yoke` | 1 | MIT | [rainmanjam/poka-yoke](https://github.com/rainmanjam/poka-yoke) |
| `anthropic-skills` | 3 | Apache-2.0 | [anthropics/skills](https://github.com/anthropics/skills) |
| `openai-skills` | 1 | Apache-2.0 | [openai/skills](https://github.com/openai/skills) |
| `basic-memory` | 7 | AGPL-3.0 | [basicmachines-co/basic-memory](https://github.com/basicmachines-co/basic-memory) |
| `tracecat-skills` | 1 | AGPL-3.0 | [TracecatHQ/tracecat](https://github.com/TracecatHQ/tracecat) |

## Release Cadence

1. **Hotfix (`vX.Y.Z+1` — same day):** Runtime breakage, data loss, or security/leak fixes.
2. **Feature Release (`vX.Y+1.0` — after QA or 2–3 day batch):** Significant new capabilities or architecture upgrades.
3. **Maintenance (`vX.Y.Z+1` — weekly batch):** Docs, refactoring, and minor polish grouped into periodic GitHub Releases.

## License

GNU Affero General Public License v3.0 (`AGPL-3.0`) — see [LICENSE](LICENSE).
