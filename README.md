# Agentic Project Workbench Unified (`APWU`)

**From human intent to real-world creation.**  
*Đọc bản tiếng Việt: [docs/readme.vi.md](docs/readme.vi.md) · User Guide: [English](docs/user-guide.md) | [Tiếng Việt](docs/user-guide.vi.md)*

Turn raw ideas or existing folders into real, verified products using the AI assistants you already have — **zero external Python dependencies**, `AGPL-3.0`, portable across Windows, macOS, and Linux.

| Why APWU? | What You Actually Get |
|---|---|
| **Adapts deeply to YOU (`2-Layer` Leveling)** | Choose `vibe` (plain everyday words), `balanced`, or `expert` per project (`_project/state.md`) while machine-local preferences stay in `config/user_preferences.local.json` — or toggle `adaptive_level_enabled` off anytime. |
| **Grows smarter without bloating Core (`CSE`)** | Captures verified lessons in `_project/registers/`, keeps reusable `PDP` presets separate from your local overrides (`_project/pdp.json`), and promotes shared rules only after proven multi-project reuse. |
| **Guided `/apwu-new` with 2 Safety Stops** | Never writes files or runs silent cloud uploads before **Gate 1**; configures your workspace + tools, then stops at **Gate 2** before product `BUILD`. |
| **Zero Vendor Lock-in & Clean Boundary** | Core (`src/`, `skills/`, `presets/`) stays modular; your **Project Branch** (`workspaces/<id>/`) isolates workspace rules; your **Final Product** ships independently. |

> **Compatibility note:** Layer-1 docs use **APWU**, while Layer-2 technical identifiers (`workbench_core`, `wb.py`, `pyproject.toml`) stay unchanged so existing scripts never break.

## 1-Minute Quickstart (Clean Clone)

`wb.py` injects `src/` automatically on Windows, macOS, and Linux (`python3` on POSIX if `python` is absent):

```bash
python -B wb.py --json doctor
python -B wb.py --json verify-core --portable
```

Then ask your AI assistant inside this folder:

> Read `AGENTS.md` and `docs/new-onboarding.md`. Run `python -B wb.py --json doctor`, walk me through `/apwu-new` (bare stop + Stage 1 Tool Discovery + `[Recommended Default]` before Gate 1, `--bootstrap --approve-gate1`, and stop at Gate 2).

## How `/new`, `PDP` Presets & Self-Evolution (`CSE`) Work

1. **Guided `/apwu-new` & Stage 1 `Tool Discovery` ([docs/new-onboarding.md](docs/new-onboarding.md)):** Collects 4 plain items (auto-detecting IDE via `doctor`), vets local + domain tools (recommending Opt-in `NotebookLM CLI` / `nlm` for large-document reading behind an explicit **Cloud Data-Egress Gate**), treats attachments strictly as data, and requires **Gate 1** + **Gate 2** before `BUILD`.
2. **3-Layer `PDP` Presets ([presets/INDEX.md](presets/INDEX.md)):** Ships `3` deep PDPs (`domain-workflow`, `research`, `software-tool`) + thin index entries (`desktop-web-app`, `automation`, `build-project`), pinned cleanly in `_project/pdp.json` with 2-way diff preview.
3. **Deep Personalization & Execution Rhythm ([docs/communication-protocol.md](docs/communication-protocol.md), [docs/execution-rhythm.md](docs/execution-rhythm.md)):** Pairs `Session` / `Wave` / `Stop` cadence (`Quick` / `Fast` / `Full` lanes, `KV-Cache` static-top discipline, `Tried & Failed Guard`) with per-project `vibe | balanced | expert` tone adaptation and `_project/registers/` `CSE` learning.

## Shipped & Verified vs Planned

| Status | Scope |
|---|---|
| **Shipped & Verified** | Zero-dep stdlib `workbench_core` + `wb.py`, `95` verified OSS skills (`3` core + `92` third-party across `14` packs), `verify-core` (`L01–L08`, `validate`, `doctor`, `unittest`), `/apwu-new` + `--bootstrap --approve-gate1 --pdp`, transparent `--host`, `cli_registry` `role` (`domain_utility`), `5` templates, `3` deep `PDP`s, EN/VI user guides, execution rhythm spec, and 2-layer communication levels. |
| **Planned (Next)** | Public GitHub repository slug transition (`agent-workbench` -> `agentic-project-workbench-unified`) and next release tag upon maintainer confirmation. |

## Common CLI Commands & Documentation

| Command | Purpose |
|---|---|
| `python -B wb.py --json doctor` | Zero-token environment, detected host, lint, and QA fallback check |
| `python -B wb.py --json verify-core --portable` | Portable gate (`lint -> validate -> doctor -> unittest`, clean-clone safe) |
| `python -B wb.py --json sync-capabilities --dry-run --include-utilities` | Preview ADE + optional `domain_utility` CLIs (`nlm`, `pandoc`, `rg`) |
| `python -B wb.py --json project create <id> --type <type> --name "<N>" --objective "<O>" --owner <me> --integrator <me> --bootstrap --approve-gate1 [--pdp <pdp_id>]` | Create isolated branch workspace + initial `JOB` + optional `_project/pdp.json` after Gate 1 |
| `python -B wb.py --json route "<english query>"` | Route an English query to matching active skills |
| `python -B wb.py --json load <skill_id> --job <JOB.json>` | SHA-256 verified skill readback bounded by a `JOB` |

- **Guides & Specs:** [user-guide.md](docs/user-guide.md) | [user-guide.vi.md](docs/user-guide.vi.md) · [new-onboarding.md](docs/new-onboarding.md) · [presets/INDEX.md](presets/INDEX.md) · [execution-rhythm.md](docs/execution-rhythm.md) · [communication-protocol.md](docs/communication-protocol.md) · [architecture.md](docs/architecture.md) · [extension-guide.md](docs/extension-guide.md) · [qa-funnel.md](docs/qa-funnel.md) · [AGENTS.md](AGENTS.md)

## Community & Contributing

Contributions are warmly welcomed — APWU is built to evolve with real-world feedback! Helpful ways to contribute include new domain `PDP` presets, verified OSS skill integrations, ADE adapters/projections, real workflow bug reports, and documentation/translation improvements. See [docs/extension-guide.md](docs/extension-guide.md) and open a focused PR or issue with clean tests (`python -B wb.py --json verify-core --portable`).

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
