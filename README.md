# Agentic Project Workbench Unified (`APWU`)

**From human intent to real-world creation.**  
*Đọc bản tiếng Việt: [docs/readme.vi.md](docs/readme.vi.md) · Hướng dẫn sử dụng chi tiết: [Tiếng Việt](docs/user-guide.vi.md) | [English](docs/user-guide.md)*

A zero-dependency Python 3.11–3.13 starter harness (`AGPL-3.0`) for **Agentic Project Workbench Unified (`APWU`)**: deterministic skill routing, SHA-256 verified skill loading, guided 2-gate project onboarding (`/new` / `/apwu-new`), 3-layer `PDP` lifecycle presets, isolated workspaces, and multi-runtime QA fallback.

> **Compatibility note:** Layer-1 documentation uses the unified **APWU** name, while Layer-2 technical identifiers (`workbench_core`, `wb.py`, `pyproject.toml`) stay unchanged so existing scripts and projects never break.
> - **APWU Core vs Project Branch vs Final Product:** **Core** (`src/`, `skills/`, `presets/`) is the reusable shared foundation; a **Project Branch** (`workspaces/<id>/`) is your isolated work site with project-local rules; your **Final Product** stays independent and can ship without carrying Core at runtime unless designed to do so.

## Clean-Clone Quickstart (2 Minutes)

`wb.py` injects `src/` automatically on Windows, macOS, and Linux (`python3` on POSIX if `python` is absent):

```bash
python -B wb.py --json doctor
python -B wb.py --json verify-core --portable
```

Or ask your AI agent inside this repo to start onboarding a project:

> Read `AGENTS.md` and `docs/new-onboarding.md`. Run `python -B wb.py --json doctor`, then walk me through `/apwu-new` (bare stop before Gate 1, full A–D intake, `--bootstrap --approve-gate1`, and stop at Gate 2).

## How `/new` (`/apwu-new`) & `PDP` Presets Work

1. **Guided 3-Stage / 2-Gate Onboarding ([docs/new-onboarding.md](docs/new-onboarding.md)):**
   - **Stage 1 (Discover & Propose):** Collects 4 quick items (detected IDE/ADE, idea, purpose/criteria, greenfield vs existing repo). Bare `/new` stops and asks plainly with **zero** disk writes or installs. You may attach specs, PDFs, or existing codebases; all attachments are treated strictly as **data** (untrusted-data handling to mitigate prompt injection) using tiered batch reading before **Gate 1**.
   - **Stage 2 (Configure & Adapt):** Runs non-circular `project create ... --bootstrap --approve-gate1` to create `workspaces/<id>/` + an initial `JOB` contract, then **stops at Gate 2** before starting product `BUILD`.
   - **Stage 3 (Verify & `READY`):** Validates manifest/lifecycle/gates and logs `CSE` lessons in `_project/registers/*.md`.
2. **3-Layer Lifecycle Presets ([presets/INDEX.md](presets/INDEX.md)):**
   - Separates `templates/` (structure), `presets/` (reusable `PDL-5W` guidance), and branch `_project/pdp.json` + local overlays so upstream updates preview cleanly without overwriting local rules.
   - Ships **3 deep PDPs** (`domain-workflow`, `research` with optional `nlm`/`pandoc`/`rg` Utility CLI & Gate 1 Data-Egress guard, `software-tool`) plus thin index entries for `desktop-web-app`, `automation`, and `build-project`.

## Shipped & Verified vs Planned

| Status | Scope |
|---|---|
| **Shipped & Verified** | Zero-dep stdlib `workbench_core` + `wb.py`, `95` verified OSS skills (`3` AGPL-3.0 core + `92` third-party across `14` packs), `verify-core` (`L01–L08`, `validate`, `doctor`, `unittest`), `/apwu-new` onboarding + non-circular `--bootstrap`, transparent `--host`, `cli_registry` `role` (`domain_utility`), `5` clean templates, `3` deep `PDP` presets, EN/VI user guides. |
| **Planned (Next)** | Real-world **Wave 3** multi-repo & independent-project pilots; optional public GitHub repo slug rename (`agent-workbench` -> `agentic-project-workbench-unified`) upon maintainer release confirmation. |

## Common CLI Commands

| Command | Purpose |
|---|---|
| `python -B wb.py --json doctor` | Zero-token environment, detected host, lint, catalog, and QA fallback check |
| `python -B wb.py --json verify-core --portable` | Portable gate (`lint -> validate -> doctor -> unittest`, clean-clone safe) |
| `python -B wb.py --json project create <id> --type <type> --name "<N>" --objective "<O>" --owner <me> --integrator <me> --bootstrap --approve-gate1 [--pdp <pdp_id>]` | Create an isolated branch workspace + initial `JOB` (and optional `_project/pdp.json`) after Gate 1 approval |
| `python -B wb.py --json route "<english query>"` | Route an English query to matching active skills (use compact catalog on `NO_MATCH`) |
| `python -B wb.py --json load <skill_id> --job <JOB.json>` | SHA-256 verified skill readback bounded by a `JOB` |
| `python -B wb.py --json sync-capabilities --dry-run --include-utilities` | Preview ADE + optional `domain_utility` CLI probes (`nlm`, `pandoc`, `rg`) |

## Documentation

- [docs/user-guide.md](docs/user-guide.md) | [docs/user-guide.vi.md](docs/user-guide.vi.md) — Human-first setup, `/new` walkthrough, PDP pinning, and daily workflows
- [docs/new-onboarding.md](docs/new-onboarding.md) — Canonical `/new` & `/apwu-new` specification
- [presets/INDEX.md](presets/INDEX.md) — 3-layer `PDP` presets (`domain-workflow`, `research`, `software-tool`) & `_project/pdp.json`
- [AGENTS.md](AGENTS.md) · [docs/architecture.md](docs/architecture.md) · [docs/extension-guide.md](docs/extension-guide.md) · [docs/qa-funnel.md](docs/qa-funnel.md) · [docs/communication-protocol.md](docs/communication-protocol.md)

## Credits & Third-Party Skills (`92` Across `14` Packs)

Full summaries in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md); verbatim upstream licenses inside `skills/third-party/*/`:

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

## License
GNU Affero General Public License v3.0 (`AGPL-3.0`) — see [LICENSE](LICENSE).
