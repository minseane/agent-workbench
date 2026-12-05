<div align="center">

# Agentic Project Workbench Unified (`APWU`)

**Turn any AI coding assistant into a disciplined, 5-phase project workbench with zero lock-in.**

*From rough idea or existing codebase to verified, standalone output — structured across `W1 -> W5` (`PDL-5W`), backed by 5 deep workflow presets, 95 audited OSS skills, independent blind QA, and safe two-way updates.*

[![CI](https://img.shields.io/github/actions/workflow/status/minseane/agentic-project-workbench-unified/ci.yml?style=flat-square&label=CI)](https://github.com/minseane/agentic-project-workbench-unified/actions/workflow/ci.yml)
![Python 3.11–3.13](https://img.shields.io/badge/Python-3.11%E2%80%933.13%20stdlib-3776AB?style=flat-square&logo=python&logoColor=white)
![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-2EA44F?style=flat-square)
![Bundled Skills: 95](https://img.shields.io/badge/Verified%20Skills-95%20OSS-6F42C1?style=flat-square)
![License: AGPL-3.0](https://img.shields.io/badge/License-AGPL--3.0-E05D44?style=flat-square)

[Why APWU](#-why-apwu) · [5-Phase Workflow](#-the-5-phase-workflow-pdl-5w) · [Features](#-key-features) · [Quick Start](#-quick-start-under-60-seconds) · [5 Presets](#-5-deep-project-presets) · [CLI](#-essential-cli-commands) · [Two-Way Updates](#-two-way-exchange-maintainer-and-users) · [FAQ](#-faq) · [Tiếng Việt](docs/readme.vi.md)

</div>

---

## 💡 Why APWU?

AI assistants write code quickly, yet on real multi-step projects they repeatedly stumble in the same ways: jumping straight into file edits before requirements are agreed on, performing shallow guesses over large repos or 100+ document collections, rewriting plans mid-build without re-review, grading their own bugs, overwhelming non-specialists with jargon, or coupling finished software to a proprietary framework.

**APWU** is not a chat UI, SaaS service, or vendor agent runtime. It is a **pure Python 3.11–3.13 standard-library engineering harness** (`wb.py` / `workbench_core`, `0` external packages) that wraps whichever AI IDE or CLI you already use. It separates every deliverable into isolated workspaces, enforces real on-disk checkpoints and `JOB` contracts, matches 95 audited open-source skills locally, guides every project through a proven **5-phase lifecycle (`PDL-5W`)**, and keeps your shipped product **100% independent**.

| Common AI Project Failure | How APWU Prevents It |
| :--- | :--- |
| Edits files before aligning on scope, tools, or cloud permissions | **Step 0 Triage + 2-Gate `/apwu-new`** pauses cleanly before any disk write and finalizes readiness atomically via `project ready` |
| Builds shallow guesses instead of locked architecture | **5-Phase `PDL-5W` + Plan Red-Team Gate (`project lock-plan`)** strips rationales, critiques the plan blindly, and locks plan SHA-256 before `W3` build |
| Skips deployment realities until after code is written | **Target Platform Research (`docs/publishing/INDEX.md`)** investigates GitHub, Web/SaaS, Mobile Stores, Desktop/CLI, or Enterprise rules early in `W1` |
| Mixes projects, overwrites local tweaks on updates, or drifts | **Isolated `workspaces/` + `2-Way Update Preview`** keeps user work/overrides git-ignored while diff-previewing preset updates cleanly |
| Grades its own code without independent verification | **3-Tier Blind QA Funnel** runs 0-token Python lint/unit gates (`Tier 0`) before independent read-only review (`Tier 1/2`) |
| Locks finished apps into the workbench harness | **Zero Runtime Lock-In** — shipped apps, CLIs, automations, and research briefs run standalone with no dependency on APWU |

---

## 🔄 The 5-Phase Workflow (`PDL-5W`)

Every APWU project follows five disciplined phases (`Session / Stop` loops with `Quick`, `Fast`, and `Full` lanes — see [docs/execution-rhythm.md](docs/execution-rhythm.md)):

| Phase | Core Purpose | Mandatory Checkpoints & Outputs |
| :--- | :--- | :--- |
| **W1 — Discovery & Platform Recon** | Gather ground truth, inventory 100+ sources with per-source reading ranges, probe local tools, and research target platform rules (GitHub, Web, Play Store, CLI, Science) | `research/00_onboarding_recon.md`, `Feasibility Probe`, `W1 Recon Closeout` |
| **W2 — Architecture & Plan Red-Team** | Lock module/data contracts, enforce Semantic Dependency Barriers, and run a blind `steelman-then-break` critique (`1-vs-2` planning turns) | `_project/plan_lock.json` via `project lock-plan` (`Plan Red-Team Gate`) |
| **W3 — Staged Build & Delegation** | Build isolated tasks inside `work/staging/` under scoped `JOB` rules (`Tier 1/2/3`), review screened improvement suggestions, and integrate atomically | Verified integration, immutable evidence hashes, checkpoints ([Execution Rhythm](docs/execution-rhythm.md)) |
| **W4 — Independent Verification & Sync** | Run deterministic Tier 0 gates, 3-Tier blind QA across models/CLIs, and 3-Surface doc verification (`README`, User Guides, `AGENTS.md`, `CHANGELOG`) | Verified build, `0` broken links, human-first README check |
| **W5 — Publishing, Updates & Living Ops** | Ship tagged releases + checksummed ZIPs, receive non-destructive upstream improvements, triage real bugs, and feed `CSE` fixes upstream | Annotated tags, SHA-256 ZIPs, `CSE` registers -> PRs |

---

## ✨ Key Features

- **🛡️ Safe Step 0 Onboarding (`/apwu-new`) & Atomic `project ready`**
  Starts with zero disk writes, zero installs, and zero cloud data uploads before Gate 1 approval (only optional read-only public/local checks run after initial intake passes Step 0). Classifies requests into `NEW_PROJECT`, `RECONFIGURE_EXISTING` (resume an existing repo from its real stage instead of restarting), `AUDIT_ONLY`, or `AMBIGUOUS_STOP` (bare `/new` stops to ask in plain words first), and locks Stage 3 atomically via `project ready`.
- **🎛️ Adaptive Communication (`vibe | balanced | expert`) & 7-Intent Clarity**
  Matches your preferred technical depth per project (`_project/state.md`) while remembering your baseline locally (`user_preferences.local.json`), switchable anytime via `/level` — plus strict 7-Intent turn formatting ([docs/communication-protocol.md](docs/communication-protocol.md)).
- **⚙️ Zero-Dependency Stdlib Engine (`wb.py`) + Neutral Runtime Policy**
  Runs on pure Python 3.11–3.13 across Windows, macOS, and Linux (`0` `pip install`), backed by 8 structural/security checks (`L01–L08`, including human-first README hygiene). Public `config/runtime_profiles.json` ships completely neutral (`[]` / `{}`); custom model/effort rules live cleanly in git-ignored `config/*.local.json`.
- **🧭 95 Audited Open-Source Skills + Negation-Aware Local Router**
  Includes 3 core workflow skills and 92 audited third-party skills across 14 packs (`MIT`, `Apache-2.0`, `BSD`, `GPL-3.0`, `AGPL-3.0`). `route` scores English keywords via BM25 + negation handling (`0` API calls), and `load` verifies SHA-256 hashes on every skill and reference file.
- **🔒 Dual Group `D` Cloud Gate, `nlm` Research & Web-AI Bridge**
  Discovers local tools first (`rg`, `uv`, `pandoc`, `ffmpeg`, `yt-dlp`) and gates any external upload — including Opt-in `NotebookLM CLI` (`nlm`) or bounded browser Web-AI packs (`pack-context` / `ingest-return`) — behind a fail-closed Dual Group `D` Data-Egress lock and `UNTRUSTED_EXTERNAL_RETURN` quarantine.
- **🌍 Cross-IDE Portable & Publishing-Ready**
  Works out of the box with Antigravity IDE (`/apwu-new`), OpenCode (`/apwu-new`), Claude Code (`/apwu-new`), Codex CLI (`$apwu-new`), Cursor (`@apwu-new`), or natural chat, and ships bilingual GitHub/platform publishing guides under [docs/publishing/INDEX.md](docs/publishing/INDEX.md).

---

## 🚀 Quick Start (Under 60 Seconds)

### 1. Clone and verify on a clean environment (`0` LLM tokens)

```bash
git clone https://github.com/minseane/agentic-project-workbench-unified.git
cd agentic-project-workbench-unified
python -B wb.py --json verify-core --portable
```

### 2. Start your first project in any AI IDE or CLI

| Host ADE / CLI | Onboarding Trigger | Fallback |
| :--- | :--- | :--- |
| **Antigravity IDE / OpenCode / Claude Code** | `/apwu-new` | Natural chat |
| **Codex CLI** | `$apwu-new` (`/` is reserved for built-in CLI commands) | Natural chat |
| **Cursor** | `@apwu-new` / `@docs/new-onboarding.md` (or `/apwu-new` if configured) | Natural chat |
| **Universal (every ADE)** | Natural chat (*"Read `AGENTS.md` and `docs/new-onboarding.md`, start APWU onboarding"*) | — |

Or paste this into chat:

> *"Read `AGENTS.md` and `docs/new-onboarding.md`. Help me start a project with `/apwu-new` — ask me in plain words what I want to build, propose safe tools, and pause for Gate 1 before writing any files."*

---

## 📦 5 Deep Project Presets

All 5 workspace templates (`templates/`) are paired with deep, SHA-256 verified Process Definition Packages (`presets/INDEX.md`) plus a `build-project` quick alias:

| Preset ID | Best For | Built-In Guardrails & Tooling |
| :--- | :--- | :--- |
| **`domain-workflow`** | Multi-stage ops, localization, publishing, adopting existing repos | `3-Layer` separation, strict branch contracts, semantic barrier, acceptance gates |
| **`research`** | Long PDFs, technical surveys, book/corpus synthesis (`50–300+` files) | Per-source reading range tracking, claim audit CSV, Opt-in `nlm` & Web-AI bridges |
| **`software-tool`** | CLIs, Python/Rust/Go/Node tools, developer libraries | `staging -> deliverables`, `v1 -> v2` immutable receipts, regression & blind QA |
| **`desktop-web-app`** | Full-stack web apps, SaaS, Tauri/Electron UIs | UI/API/schema contract locks, Playwright/`axe-core`/`LCP` & security gates |
| **`automation`** | Scheduled scripts, ETL jobs, office/data pipelines | SQLite idempotency locks, zero-write `--dry-run`, OS scheduler & alert checks |

---

## 🔁 Two-Way Exchange: Maintainer and Users

APWU is structured so maintainer updates and community improvements work smoothly in both directions ([Full Playbook](docs/publishing/github-publishing-and-community.md)):

- **Upstream `main` -> Users (Check & Upgrade Without Data Loss):** APWU makes zero silent network calls; run `python -B wb.py --json doctor --check-update` (or ask your AI assistant to check for updates) to detect `git_clone` vs `zip_extract` and get tailored steps. Git users run `git checkout main && git pull --ff-only origin main`, while ZIP users extract into a sibling folder and preserve the user-owned files listed in [UPGRADE.md](UPGRADE.md) (`workspaces/`, `config/*.local.json`, optional custom leak rules/tracked registry entries, and `skills/local_catalog/`), then run `verify-core --portable` + `_project/pdp.json` **`2-Way Update Preview`**.
- **Users -> Upstream (`CSE` -> Issues / PRs):** Log field bugs or new workflow patterns in `_project/registers/lessons.md`, submit reproducible Issues via `.github/ISSUE_TEMPLATE/`, or open PRs following [CONTRIBUTING.md](CONTRIBUTING.md) (`dependencies = []`, `verify-core --portable` PASS, and verified OSS licenses).

---

## 💻 Essential CLI Commands

| Command | Purpose |
| :--- | :--- |
| `python -B wb.py --json verify-core --portable` | Runs full deterministic gate (`lint -> validate -> doctor -> unittest`) |
| `python -B wb.py --json doctor [--check-update]` | Checks Python, detected host, lint health, QA fallback, and opt-in release updates (`0` tokens) |
| `python -B wb.py --json sync-capabilities --dry-run --include-utilities` | Previews detected AI CLIs and local utilities (`rg`, `uv`, `pandoc`, `ffmpeg`, `yt-dlp`, `nlm`) |
| `python -B wb.py --json route "<english keywords>"` | Finds matching OSS skills locally using BM25 + negation awareness |
| `python -B wb.py --json load <skill_id> --job <JOB.json>` | Loads SHA-256 verified skill + reference files within `JOB` scope |
| `python -B wb.py --json project ready <id> --job <JOB.json> --approve-gate2` | Atomically approves Gate 2, checks state/recon, writes checkpoint & receipt |
| `python -B wb.py --json project lock-plan <id> ... --approve-plan` | Locks reviewed plan SHA-256 (auto-enforced on `W3_BUILD`/`BUILD_W3` JOBs or `--require-plan-lock`) |
| `python -B wb.py --json pack-context --project <id> ...` / `ingest-return --project <id> ...` | Packs bounded Web-AI context ZIPs (Dual Group `D` lock) and quarantines returned findings |
| `python -B wb.py --json skills-sync --list` / `--source <id> --dry-run` | Lists curated external OSS skill sources or previews/stages `<id>` into `skills/local_catalog/` |

---

## 📚 Documentation & Roadmap

| Topic | Document |
| :--- | :--- |
| **User Guides (EN / VI)** | [user-guide.md](docs/user-guide.md) · [user-guide.vi.md](docs/user-guide.vi.md) |
| **GitHub Publishing, Platform Prep & 2-Way Sync** | [docs/publishing/INDEX.md](docs/publishing/INDEX.md) · [GitHub Playbook](docs/publishing/github-publishing-and-community.md) · [Hướng Dẫn VI](docs/publishing/two-way-exchange-guide.vi.md) |
| **Core Workflow Specs** | [new-onboarding.md](docs/new-onboarding.md) · [execution-rhythm.md](docs/execution-rhythm.md) · [communication-protocol.md](docs/communication-protocol.md) |
| **Architecture, Presets & QA** | [presets/INDEX.md](presets/INDEX.md) · [architecture.md](docs/architecture.md) · [qa-funnel.md](docs/qa-funnel.md) |
| **Community & Releases** | [UPGRADE.md](UPGRADE.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [extension-guide.md](docs/extension-guide.md) · [CHANGELOG.md](CHANGELOG.md) |

- **Available Today:** Full Python stdlib engine (`wb.py` / `workbench_core`), Step 0 `/apwu-new` + atomic `project ready`, 5-phase `PDL-5W` lifecycle, Plan Red-Team Gate (`project lock-plan`), `95` verified OSS skills + negation-aware router, `5` deep `PDP`s (`domain-workflow`, `research`, `software-tool`, `desktop-web-app`, `automation`), optional Web-AI bridge (`pack-context` / `ingest-return`), programmatic `nlm` research playbook, neutral config-driven runtimes, `7`-Intent adaptive communication, target-platform & GitHub two-way exchange guides, and 3-OS CI.
- **Planned:** Additional community-vetted OSS skill packs, projections for emerging AI IDEs, and workflow ergonomics shaped by community feedback.

---

## 🤝 Community & Contributing

Contributions that keep the workbench lean, portable, and dependency-free are always welcome! Read [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/extension-guide.md](docs/extension-guide.md), inspect [SECURITY.md](SECURITY.md) for reporting vulnerabilities, and run `python -B wb.py --json verify-core --portable` before opening a PR.

---

## ❓ FAQ

<details>
<summary><strong>Does APWU lock my finished software or report into this repository?</strong></summary>

No. APWU stays strictly at the workbench layer during design, build, and QA. Your shipped CLI, web app, mobile bundle, automation script, or research brief runs 100% standalone.
</details>

<details>
<summary><strong>Will pulling updates from <code>main</code> overwrite my local projects or settings?</strong></summary>

No. All personal workspaces live inside git-ignored `workspaces/`, and local machine settings stay in `config/*.local.json`. For pinned presets, `_project/pdp.json` uses a diff-based `2-Way Update Preview` so your local customizations stay intact.
</details>

<details>
<summary><strong>Do I need API keys, Docker, or <code>pip install</code>?</strong></summary>

No. Everything in `src/workbench_core/` runs strictly on the Python 3.11–3.13 standard library alongside whatever AI coding subscription or CLI you already use.
</details>

<details>
<summary><strong>Can I adopt an existing repository without starting over?</strong></summary>

Yes. Choose `RECONFIGURE_EXISTING` during `/apwu-new` to wrap your repository with checkpoints, `4-Surface` boundaries, and QA gates at your current development stage.
</details>

---

## 🙏 Credits & License

Bundles **92 third-party open-source skills across 14 audited upstream repositories** (`obra/superpowers`, `mattpocock/skills`, `affaan-m/everything-claude-code`, `muratcankoylan/Agent-Skills-for-Context-Engineering`, `garrytan/gstack`, `tronghieu/agent-skills`, `addyosmani/agent-skills`, `github/awesome-copilot`, `Osipchuk/agent-skills`, `rainmanjam/poka-yoke`, `anthropics/skills`, `openai/skills`, `basicmachines-co/basic-memory`, `TracecatHQ/tracecat`), with verbatim licenses preserved under `skills/third-party/*/` and [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

Licensed under the **GNU Affero General Public License v3.0 (`AGPL-3.0`)** — see [LICENSE](LICENSE).
