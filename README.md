# Agentic Project Workbench Unified (`APWU`)

[![CI](https://github.com/minseane/agentic-project-workbench-unified/actions/workflows/ci.yml/badge.svg)](https://github.com/minseane/agentic-project-workbench-unified/actions/workflows/ci.yml)
![Python 3.11–3.13](https://img.shields.io/badge/Python-3.11%E2%80%933.13%20stdlib-blue)
![Dependencies: Zero](https://img.shields.io/badge/Dependencies-Zero-brightgreen)
![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-orange)

**From human intent to real-world creation — safely, repeatably, and tailored to your level.**  
*Tiếng Việt: [docs/readme.vi.md](docs/readme.vi.md) · User Guide: [English](docs/user-guide.md) | [Tiếng Việt](docs/user-guide.vi.md)*

Most AI coding setups either dive straight into writing brittle code before agreeing on scope, drown you in developer jargon, or bloat your workspace with vendor-locked tools. **APWU** gives the AI assistants you already use (`Antigravity`, `Claude Code`, `Codex CLI`, `OpenCode`, `Cursor`, `VS Code`) a lightweight, deterministic harness with **zero external Python dependencies**.

```text
  Your Idea or Existing Folder
        │
        ▼  /apwu-new  (plain Q&A + Tool Discovery · ZERO disk writes yet)
  [ Gate 1: Approve Scope, Tools & Cloud Upload Rules ]
        │
        ▼  Isolated Project Workspace (own state, lessons, and communication style)
  [ Gate 2: Review Configured Workspace Before Build ]
        │
        ▼  Plan -> Build -> Blind QA  ──▶  Independent Final Product (zero Core lock-in)
                                          └─ Selective proven lessons feed back via CSE
```

## Why People Use APWU

| What You Care About | How APWU Delivers It |
|---|---|
| **Adapts to YOUR experience level** | Pick plain everyday language (`vibe`), practical engineering depth (`balanced`), or dense specs (`expert`) **separately for each project**. Your personal habits carry across projects while each workspace adapts as you grow — or switch adaptive leveling off anytime with `/level off`. |
| **Self-evolving without bloat (`CSE`)** | Verified lessons from real builds stay organized inside each project's registers and versioned workflow presets, so your harness gets sharper over time without turning into a slow prompt monster or overwriting local tweaks. |
| **Safe 2-gate start & privacy-first tools** | Bare `/apwu-new` stops and asks plainly before creating any file or running installs. During tool discovery, the assistant checks local utilities first and recommends external helpers — such as Opt-in **`NotebookLM CLI` (`nlm`)** for huge document sets — behind an explicit **Cloud Upload Gate**. |
| **Zero lock-in & portable everywhere** | Pure Python 3.11–3.13 standard library (`wb.py` / `workbench_core`), `95` verified open-source skills, `AGPL-3.0`, and identical behavior on Windows, macOS, and Linux. Layer-2 package names stay stable so existing scripts never break. |

## 1-Minute Quickstart

```bash
git clone https://github.com/minseane/agentic-project-workbench-unified.git
cd agentic-project-workbench-unified
python -B wb.py --json verify-core --portable
```

*(Use `python3` on macOS/Linux if `python` points elsewhere.)* Then open the folder in your AI assistant and trigger onboarding:

| Host ADE / CLI | Onboarding Trigger |
|---|---|
| **Antigravity IDE / OpenCode / Claude Code** | `/apwu-new` (or natural chat) |
| **Codex CLI** | `$apwu-new` (`/` is reserved for built-in CLI commands) or natural chat |
| **Cursor** | `@apwu-new` / `@docs/new-onboarding.md` (or `/apwu-new` if configured) or natural chat |
| **Universal (every ADE)** | Natural chat: *"Read `AGENTS.md` and `docs/new-onboarding.md`, start APWU onboarding"* |

> *"Read `AGENTS.md` and `docs/new-onboarding.md`. Help me start a new project with `/apwu-new` — ask me in plain words what I want to build, suggest safe default tools, and pause for my approval before writing any files."*

## What You Can Build With APWU

1. **Software Tools & CLIs (`software-tool`):** Scaffold clean Python/Node utilities, run regression checks, and verify outputs deterministically.
2. **Large-Document Research (`research`):** Read long PDFs, papers, or books in tracked batches with page-anchored evidence — with optional Opt-in `nlm` for cross-document synthesis when you explicitly approve cloud upload.
3. **Multi-Stage Domain Pipelines (`domain-workflow`):** Organize complex repeatable workflows with isolated project state, rules, and acceptance gates.
4. **Adopting an Existing Repo (`RECONFIGURE_EXISTING`):** Bring structure, lessons, and verification gates to a folder you already built without restarting from zero.

## Shipped & Verified (`v1.3.1`) vs Planned Roadmap

| Status | What Is Live Today |
|---|---|
| **Shipped & Verified (`v1.3.1`)** | Zero-dep `workbench_core` + `wb.py`, `95` verified OSS skills (`3` Core + `92` across `14` packs), `/apwu-new` 3-stage / 2-gate onboarding (`--bootstrap --approve-gate1 --pdp --comm-mode`), transparent `--host` detection, `5` clean starter templates wired to `_project/pdp.json` + `Communication Mode`, `3` deep `PDP`s + **5-family Tooling Ecosystem Matrix** ([presets/INDEX.md](presets/INDEX.md)), [docs/execution-rhythm.md](docs/execution-rhythm.md) (`Session/Wave/Stop`, `KV-Cache`, anti-omission checklist), 2-layer adaptive leveling, and `verify-core --portable` CI across Ubuntu, Windows, and macOS. |
| **Planned (Open Roadmap)** | Deeper community-tested `PDP`s for `desktop-web-app` & `automation`, additional verified OSS skill packs & ADE command projections, and field-driven refinements from real user projects. |

## Community & Contributing

**APWU is built to evolve through real-world community collaboration.** Because workflows, tools, and skill ecosystems grow fast across industries, outside contributions directly shape where the workbench goes next:
- **Share new workflow presets (`PDP`s):** Contribute repeatable lifecycles for data science, design, hardware, ops, or web/mobile apps.
- **Add verified tools & IDE projections:** Expand `SKILL.md` packs, `cli_registry` utilities, or adapters for new AI coding editors.
- **Test, translate & report friction:** Open issues when a prompt step feels noisy, a doc is unclear, or a Windows/macOS/Linux edge case bites.

See [docs/extension-guide.md](docs/extension-guide.md) and verify PRs with `python -B wb.py --json verify-core --portable`.

## Essential CLI Reference & Docs

| Command | What It Does |
|---|---|
| `python -B wb.py --json doctor` | Checks Python, active AI host, lint status, and QA fallback (uses 0 LLM tokens) |
| `python -B wb.py --json verify-core --portable` | Runs full portability verification (`lint -> validate -> doctor -> unittest`) |
| `python -B wb.py --json sync-capabilities --dry-run --include-utilities` | Previews detected IDE tools + optional utilities (`nlm`, `pandoc`, `rg`, `uv`, `ffmpeg`, `yt-dlp`) |
| `python -B wb.py --json route "<english keywords>"` | Finds matching active skills from the catalog |
| `python -B wb.py --json load <skill_id> --job <JOB.json>` | Loads a SHA-256 verified skill within `JOB` boundaries |

- **Guides & Architecture:** [user-guide.md](docs/user-guide.md) | [user-guide.vi.md](docs/user-guide.vi.md) · [new-onboarding.md](docs/new-onboarding.md) · [presets/INDEX.md](presets/INDEX.md) · [execution-rhythm.md](docs/execution-rhythm.md) · [communication-protocol.md](docs/communication-protocol.md) · [architecture.md](docs/architecture.md) · [extension-guide.md](docs/extension-guide.md) · [qa-funnel.md](docs/qa-funnel.md) · [AGENTS.md](AGENTS.md) · [CHANGELOG.md](CHANGELOG.md)

## Credits & Third-Party Skills (`92` Across `14` Packs)

Full attributions in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md); verbatim licenses sit inside `skills/third-party/*/`:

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
