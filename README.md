<div align="center">

# Agentic Project Workbench Unified (`APWU`)

**Turn any AI coding assistant into a safe, structured, zero-lock-in project workbench.**

*From rough idea or existing codebase to verified, standalone output — tailored to your experience level.*

[![CI](https://img.shields.io/github/actions/workflow/status/minseane/agentic-project-workbench-unified/ci.yml?style=flat-square&label=CI)](https://github.com/minseane/agentic-project-workbench-unified/actions/workflows/ci.yml)
![Python 3.11–3.13](https://img.shields.io/badge/Python-3.11%E2%80%933.13%20stdlib-3776AB?style=flat-square&logo=python&logoColor=white)
![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-2EA44F?style=flat-square)
![Bundled Skills: 95](https://img.shields.io/badge/Verified%20Skills-95%20OSS-6F42C1?style=flat-square)
![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-E05D44?style=flat-square)

[Why APWU](#-why-apwu) · [Features](#-key-features) · [Quick Start](#-quick-start-under-60-seconds) · [Works With](#-works-with-your-ai-tools) · [Presets](#-built-in-project-presets) · [CLI](#-essential-cli-commands) · [FAQ](#-faq) · [Tiếng Việt](docs/readme.vi.md)

</div>

---

## 💡 Why APWU?

AI coding assistants are fast, but on real multi-step projects they tend to fail in the same predictable ways: they start modifying files before agreeing on scope, lose track of decisions after a long conversation, grade their own code without independent review, drown non-specialists in jargon, or tie your finished app to a heavy vendor framework.

**APWU** solves this without asking you to switch editors, install a database, or pay for another orchestration platform. It gives the AI assistant you already use a **pure Python standard-library harness** (`wb.py` / `workbench_core`) that enforces clear gates, tracks verified state, routes the right open-source skills on demand, and keeps every finished project **100% standalone**.

| Everyday AI Coding Pain | How APWU Handles It |
| :--- | :--- |
| Jumps straight into editing files before you align on requirements | **2-Gate Onboarding (`/apwu-new`)** pauses for plain-language scope, tool, and cloud-upload approval before writing a single file |
| Speaks in dense jargon — or over-explains when you just want specs | **Adaptive Communication Level** (`vibe` / `balanced` / `expert`) tailored per project and switchable anytime with `/level` |
| Forgets decisions, mixes up projects, or silently drifts mid-build | **Isolated Workspaces + SHA-256 Checkpoints** with hash-chained ledgers, `JOB` read/write boundaries, and instant drift detection |
| Bloats the context window with dozens of loosely vetted prompts | **95 Curated OSS Skills + Local Router** using fast BM25 + negation-aware matching and SHA-256 tamper verification (`0` API calls) |
| Rubber-stamps its own bugs during self-review | **2-Tier Independent QA Funnel** runs deterministic Python gates (`0` tokens) before handing off to an independent read-only reviewer |
| Locks your finished software into a custom agent runtime | **Zero Product Lock-In** — your finished CLI, app, or research deliverable ships cleanly with zero dependency on APWU |

---

## ✨ Key Features

- **🛡️ Safe 2-Gate Project Onboarding (`/apwu-new`)**
  Starts with zero disk writes, zero installs, and zero network calls. Supports starting a **brand-new project**, adopting an **existing repository (`RECONFIGURE_EXISTING`)** without restarting from scratch, or running a strictly read-only **audit (`AUDIT_ONLY`)**. Verifies readiness with `project validate --check-ready` before build begins.
- **🎛️ Communication That Matches Your Level**
  Choose plain everyday wording (`vibe`), practical engineering depth (`balanced`), or concise technical specs (`expert`). Your baseline preference stays local (`user_preferences.local.json`), while each project tracks its own level in `_project/state.md` — or turn adaptive leveling off anytime with `/level off`.
- **⚙️ Deterministic, Zero-Dependency Core (`wb.py`)**
  Built entirely on the Python 3.11–3.13 standard library — no `pip install`, no virtual-env surprises, identical behavior on **Windows, macOS, and Linux**. Includes 8 fast structural & security lint gates (`L01–L08`) checking instruction budgets, stubs/debug leftovers, registry integrity, path confinement, and secret/PII leaks in under a second.
- **🧭 95 Verified Open-Source Skills + Local Smart Router**
  Bundles 3 core workflow skills and 92 audited community skills across 14 MIT, Apache-2.0, and AGPL-3.0 packs. `route` matches English intent locally (with negation handling so *"skip tests, only review code"* does the right thing), and `load` verifies SHA-256 hashes on both `SKILL.md` and pinned linked references.
- **🔄 Structured Execution Rhythm (`PDL-5W`) & Audited Recovery**
  Runs projects in disciplined `Session / Wave / Stop` cycles with `Quick / Fast / Full` lanes, atomic staging-before-integrate task promotion, audited `task recover`, and resumable checkpoints that flag unexpected file edits.
- **🔍 Independent Blind QA Funnel**
  Escalates cleanly from deterministic Python verification (`Tier 0`) to independent read-only review (`Tier 1/2`) across available CLIs (`Codex`, `Claude Code`), a fresh host subagent, or a guided fresh-session review checklist — never pretending an unverified check passed.
- **🔒 Privacy-First Tool Discovery & Local-Only State**
  Checks local tools first (`rg`, `uv`, `pandoc`, `ffmpeg`, `yt-dlp`) and keeps optional cloud helpers — such as Opt-in **`NotebookLM CLI` (`nlm`)** for large document collections — strictly behind an explicit **Cloud Data-Egress Gate**. Machine-specific snapshots and personal branches stay in git-ignored `*.local.json` files so tracked configs stay spotless.
- **🌱 Continuous Self-Evolution (`CSE`) Without Bloat**
  Captures real build lessons inside project-local registers (`_project/registers/`) and versioned workflow presets (`presets/`), keeping your harness sharper over time without turning into an unmaintainable mega-prompt.

---

## 🛠️ Works With Your AI Tools

APWU is host-agnostic. Open this repository in whichever AI coding environment you prefer and start onboarding using its native trigger:

| Host ADE / CLI | Onboarding Trigger | Fallback |
| :--- | :--- | :--- |
| **Antigravity IDE / OpenCode / Claude Code** | `/apwu-new` | Natural chat |
| **Codex CLI** | `$apwu-new` (`/` is reserved for built-in CLI commands) | Natural chat |
| **Cursor** | `@apwu-new` / `@docs/new-onboarding.md` (or `/apwu-new` if configured) | Natural chat |
| **Universal (every ADE)** | Natural chat: *"Read `AGENTS.md` and `docs/new-onboarding.md`, start APWU onboarding"* | — |

---

## 🚀 Quick Start (Under 60 Seconds)

### 1. Clone and run the zero-token health check

```bash
git clone https://github.com/minseane/agentic-project-workbench-unified.git
cd agentic-project-workbench-unified
python -B wb.py --json verify-core --portable
```

*(Use `python3` on macOS/Linux if `python` points elsewhere. Requires Python 3.11–3.13 — zero external packages needed.)*

### 2. Open the folder in your AI assistant and start a project

Invoke `/apwu-new` (or `$apwu-new` in Codex CLI / `@apwu-new` in Cursor), or paste this into chat:

> *"Read `AGENTS.md` and `docs/new-onboarding.md`. Help me start a new project with `/apwu-new` — ask me in plain words what I want to build, recommend safe default tools, and pause for my approval before writing any files."*

### 3. How a real session flows

```text
  Your Idea or Existing Folder
        │
        ▼  Stage 1: Plain Q&A + Local Tool Discovery (0 files written, 0 installs)
  [ Gate 1 ]  You review & approve Scope, Tools, and Cloud Data-Egress Rules
        │
        ▼  Stage 2: Atomic Workspace Scaffold + Scoped JOB Contract
  [ Gate 2 ]  You verify the workspace & confirm READY before build starts
        │
        ▼  Stage 3 → Execution: Plan -> Build -> Deterministic + Blind QA
  Independent Final Product (zero runtime dependency on APWU)
        └─ Proven lessons logged neatly via CSE registers & presets
```

---

## 📦 Built-In Project Presets

APWU includes 5 starter templates (`templates/`) paired with workflow presets (`presets/INDEX.md`) so you never start from a blank folder:

| Preset Family | Best For | What You Get Out of the Box |
| :--- | :--- | :--- |
| **`software-tool`** | CLIs, Python/Node utilities, libraries, developer tools | Deep `PDP`, scoped staging/deliverable layout, regression & standalone packaging workflow |
| **`research`** | Long PDFs, technical surveys, literature/book synthesis | Deep `PDP`, tracked batch reading states, source-anchored evidence, Opt-in `nlm` cloud gate |
| **`domain-workflow`** | Multi-stage repeatable pipelines (ops, localization, data) | Deep `PDP`, strict stage contracts, isolated branch rules, acceptance gates |
| **`desktop-web-app`** | Full-stack web apps, desktop tools, UI prototypes | Starter template + tooling matrix ready to customize with your stack |
| **`automation`** | Scheduled scripts, ETL jobs, local workflow glue | Starter template + idempotency/safety boundaries & utility CLI discovery |

Already have an existing repository? Choose **`RECONFIGURE_EXISTING`** during onboarding to wrap it with APWU's checkpoints, registers, and QA gates without throwing away your existing code or restarting from scratch.

---

## 📂 Repository Layout

```text
agentic-project-workbench-unified/
├── wb.py                     # Single portable CLI entry point (stdlib only)
├── AGENTS.md                 # Concise AI assistant contract (<= 120 lines)
├── CLAUDE.md                 # Thin Claude Code entry pointer
├── src/workbench_core/       # Core engine: router, loader, linter, projects, checkpoints, QA
├── skills/
│   ├── core/                 # 3 core APWU skills (router, onboarding, QA funnel)
│   ├── third-party/          # 92 audited OSS skills across 14 packs (verbatim licenses)
│   └── registry/             # skills_index.json (with SHA-256) & compact catalog
├── presets/                  # Workflow presets (PDPs) & tooling ecosystem matrix
├── templates/                # 5 starter project branch templates
├── config/                   # Neutral tracked defaults (+ git-ignored *.local.json)
├── docs/                     # EN/VI guides, onboarding spec, execution rhythm, architecture
├── workspaces/               # Your isolated local project branches (git-ignored)
└── tests/                    # Automated verification suite
```

---

## 💻 Essential CLI Commands

You rarely need to memorize CLI commands — your AI assistant calls them automatically — but every guardrail can also be run directly from your terminal:

| Command | Purpose |
| :--- | :--- |
| `python -B wb.py --json verify-core --portable` | Full portable verification (`lint -> validate -> doctor -> unittest`) |
| `python -B wb.py --json doctor` | Inspects Python, detected AI host, lint status, and QA fallback (`0` LLM tokens) |
| `python -B wb.py --json sync-capabilities --dry-run --include-utilities` | Previews detected AI CLIs and local utilities (`rg`, `uv`, `pandoc`, `ffmpeg`, `yt-dlp`, `nlm`) |
| `python -B wb.py --json route "<english keywords>"` | Finds matching skills locally using BM25 + negation awareness |
| `python -B wb.py --json load <skill_id> --job <JOB.json>` | Loads a SHA-256 verified skill + pinned references inside `JOB` scope |
| `python -B wb.py --json project validate <id> --check-ready --job <JOB.json>` | Verifies Gate 2 approval, preset pin, and updated state before starting build |

---

## 📚 Documentation

| Topic | Document |
| :--- | :--- |
| **Step-by-Step User Guide** | [English Guide](docs/user-guide.md) · [Hướng dẫn Tiếng Việt](docs/user-guide.vi.md) |
| **Onboarding Specification (`/apwu-new`)** | [docs/new-onboarding.md](docs/new-onboarding.md) |
| **Execution Rhythm (`Session/Wave/Stop`)** | [docs/execution-rhythm.md](docs/execution-rhythm.md) |
| **Communication Protocol & Levels** | [docs/communication-protocol.md](docs/communication-protocol.md) |
| **Presets & Tooling Matrix** | [presets/INDEX.md](presets/INDEX.md) |
| **Architecture & QA Funnel** | [docs/architecture.md](docs/architecture.md) · [docs/qa-funnel.md](docs/qa-funnel.md) |
| **Extending APWU & Changelog** | [docs/extension-guide.md](docs/extension-guide.md) · [CHANGELOG.md](CHANGELOG.md) |

---

## ❓ FAQ

<details>
<summary><strong>Does APWU lock my finished project to it?</strong></summary>

No. APWU is the **workbench** where you plan, build, and verify your project. Your final deliverable (Python tool, web app, script, or research report) runs completely standalone with zero dependency on `wb.py` or `workbench_core`.
</details>

<details>
<summary><strong>Do I need API keys, Docker, or <code>pip install</code> to use it?</strong></summary>

No. The entire engine uses only the Python 3.11–3.13 standard library. It works alongside whatever AI coding assistant subscription or CLI you already use.
</details>

<details>
<summary><strong>Will creating local test projects dirty the repository's Git history?</strong></summary>

No. New workspaces live under git-ignored `workspaces/`, and local project/machine metadata is saved to git-ignored `config/*.local.json` files while tracked seed configs remain clean.
</details>

<details>
<summary><strong>Can I use APWU on an existing codebase without starting over?</strong></summary>

Yes. During `/apwu-new`, tell your assistant you want to adopt an existing repository (`RECONFIGURE_EXISTING`). APWU binds the existing codebase into a clean control branch and resumes from your current stage instead of forcing an artificial restart.
</details>

---

## 🗺️ Roadmap

- **Available Today:** Full stdlib engine (`wb.py` / `workbench_core`), 2-gate `/apwu-new` onboarding with `--check-ready`, 95 verified open-source skills + negation-aware local router, 5 project templates, 3 deep workflow presets (`software-tool`, `research`, `domain-workflow`), 2-layer adaptive communication levels, audited task recovery, checkpoints with drift detection, and cross-platform CI (Linux, macOS, Windows).
- **Planned:** Deeper community-tested presets for `desktop-web-app` and `automation`, additional vetted open-source skill packs and IDE projections, and workflow ergonomics driven by real-world field feedback.

---

## 🤝 Community & Contributing

APWU grows through practical, field-tested improvements — not speculative bloat. Contributions are warmly welcome:

- **Contribute workflow presets (`PDP`s):** Share repeatable lifecycles for web/mobile apps, data science, DevOps, or hardware.
- **Expand skills & editor adapters:** Add audited open-source `SKILL.md` packs, utility CLI probes, or projections for additional AI IDEs.
- **Report friction & edge cases:** Open an issue whenever a prompt feels unclear, a guardrail misfires, or a Windows/macOS/Linux quirk gets in your way.

See [docs/extension-guide.md](docs/extension-guide.md) for guidelines, and verify your changes locally before opening a PR:

```bash
python -B wb.py --json verify-core --portable
```

---

## 🙏 Credits & License

APWU bundles **92 third-party open-source skills across 14 audited upstream repositories**. Full license texts are preserved verbatim under `skills/third-party/*/` and summarized in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

<details>
<summary>View all 14 bundled open-source skill packs (92 skills)</summary>

| Pack | Skills | License | Upstream Repository |
| :--- | ---: | :--- | :--- |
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

</details>

Licensed under the **GNU Affero General Public License v3.0 (`AGPL-3.0`)** — see [LICENSE](LICENSE).
