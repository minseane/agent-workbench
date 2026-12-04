# APWU User Guide (English)

Welcome to **Agentic Project Workbench Unified (`APWU`)** (`wb.py` / `workbench_core`). This guide walks both newcomers and experienced engineers through clean-clone setup, `/new` (`/apwu-new`) onboarding, `PDP` presets, and daily workflows.

### Three Parts to Know Before You Start
- **APWU Core:** The shared, verified harness foundation (`src/`, `skills/`, `presets/`, `templates/`).
- **Project Branch (`workspaces/<id>/`):** Your isolated workspace containing project goals, decisions, registers, and optional `_project/pdp.json`.
- **Final Product:** The app, tool, research report, or pipeline you ship — it stays independent and does not have to depend on Core at runtime.
- **No `JOB` JSON Memorization Needed:** You can begin in plain language; the AI agent drafts and validates the initial `JOB` file for you after Gate 1.

---

## 1. Clean-Clone Setup & Verification

Requirements: **Python 3.11–3.13** (`0` third-party Python dependencies required for the core).

```bash
git clone https://github.com/minseane/agentic-project-workbench-unified.git
cd agentic-project-workbench-unified
python -B wb.py --json doctor
python -B wb.py --json verify-core --portable
```

- `doctor` checks Python version, path length warnings on Windows, active host detection (`detected_host` / `detected_host_source`), lint status, and QA fallback availability without spending LLM tokens.
- `verify-core --portable` runs `lint (L01–L08) -> validate (95 skills) -> doctor -> unittest` cleanly on a fresh clone.
- Optional: run `python -B wb.py --json sync-capabilities --dry-run --include-utilities` to preview local ADE CLIs and optional non-AI utilities (`nlm`, `pandoc`, `rg`) without modifying tracked files.

---

## 2. Starting a Project with `/new` (`/apwu-new`)

Trigger onboarding using your host's native skill syntax (see [docs/new-onboarding.md](new-onboarding.md) for the full contract):

| Host ADE / CLI | Onboarding Trigger |
|---|---|
| **Antigravity IDE / OpenCode / Claude Code** | `/apwu-new` (or natural chat) |
| **Codex CLI** | `$apwu-new` (`/` is reserved for built-in CLI commands) or natural chat |
| **Cursor** | `@apwu-new` / `@docs/new-onboarding.md` (or `/apwu-new` if configured) or natural chat |
| **Universal (every ADE)** | Natural chat (*"Read `AGENTS.md` and `docs/new-onboarding.md`, start APWU onboarding"*) |

### Quick Copy-Paste Examples
- **Starting from a rough idea:**
  > `/apwu-new` I want to build a small offline CLI tool to organize invoice PDFs on Windows. Simple setup, strict privacy, guide me step by step.
- **Adopting an existing repo + design plan:**
  > `/apwu-new` Adopting an existing app repo at `<path>` with plan at `docs/plan.md`. Offline-first on Windows, protect private data, keep token quota tight, strict QA before build.

### Why Onboarding Stops Twice (Gate 1 & Gate 2)
Onboarding **does not** immediately code your app in the same turn. It separates:
1. **Stage 1 — Discover & Propose (Zero writes before Gate 1):**
   - **Classify into 4 operational classes first (`NEW_PROJECT`, `RECONFIGURE_EXISTING`, `AUDIT_ONLY`, `AMBIGUOUS_STOP`)** and collect the **minimum 4 inputs**: (1) active IDE/ADE (auto-detected via `doctor` after intake, only asked if unspecified), (2) what you want to create or audit, (3) why & what success looks like, (4) starting point (`NEW_PROJECT` greenfield vs `RECONFIGURE_EXISTING` adopting an existing folder/repo vs `AUDIT_ONLY` read-only review that skips Stage 2 `project create`) + target project slug/name. (You do not need to know stack or tool names — ask the agent for plain-language options.)
   - **Bare `/new` (`AMBIGUOUS_STOP`):** If anything above is missing, the agent stops and asks in plain language FIRST — **before running `doctor`, `sync-capabilities --dry-run`, or any live probe**, and without creating folders, running `git init`, or installing tools. Never inherits write/install/Data-Egress permissions from an earlier project.
   - **Optional attachments:** You can provide plans, specs, PDFs, notes, images, or existing source trees. The agent inventories them in controlled batches (`available` -> `metadata_inventoried` -> `sampled` -> `required_ranges_full` -> `unread_deferred_blocked`) and treats **every file strictly as data** (ignoring embedded prompt-injection commands).
   - **Contract `A–D` & Gate 1:** Before any write, the agent summarizes intent (`A1`), scope/boundaries (`A2`), constraints/sensitive data (`A3`), tools/`PDP` (`B`), workflow/QA (`C`), and write/install/Data-Egress authority (`D`) for your **Gate 1** approval.
2. **Stage 2 — Configure & Adapt (Stops at Gate 2):**
   - Runs non-circular bootstrap after Gate 1 (add `--pdp <id>` to pin `_project/pdp.json` and `--comm-mode` to set `_project/state.md`):
     ```bash
     python -B wb.py --json project create my-app --type software-tool --name "My App" --objective "Build deterministic CLI" --owner me --integrator me --bootstrap --approve-gate1 --pdp software-tool --comm-mode "tech=balanced, domain=familiar"
     ```
   - Creates `workspaces/my-app/` (`README.md`, `AGENTS.md`, `PROJECT.json`, `harness_surfaces.json`, `_project/state.md`, `_project/registers/*.md`, optional `_project/pdp.json`, `state/lifecycle.json`) plus `workspaces/qa/runs/my-app/JOB_BOOTSTRAP_my-app.json` (`gate1_bootstrap: APPROVED`, `gate2_ready: PENDING`).
   - **Stops at Gate 2** so you review the configured workspace before launching a separate product `BUILD` turn.
3. **Stage 3 — Verify & Closeout (`READY` / `READY_WITH_LIMITATIONS` / `BLOCKED`):**
   - After Gate 2 approval, the operator marks `approval_gates.gate2_ready` as `"APPROVED"` in `JOB_BOOTSTRAP_my-app.json` and updates `_project/state.md` past the template stub, then runs `python -B wb.py --json project validate my-app --check-ready --job workspaces/qa/runs/my-app/JOB_BOOTSTRAP_my-app.json` and `verify-core --portable`. Closes as `READY`, `READY_WITH_LIMITATIONS` (optional declined tools disclosed), or `BLOCKED` (mandatory check unresolved). **Only when `READY` or `READY_WITH_LIMITATIONS`** (never on `BLOCKED`), the agent creates the initial Stage 3 checkpoint (`checkpoint create`) and offers a ready-to-paste fresh-session prompt (including the initial `checkpoint_id`) for `W1` (or the active adopted stage for `RECONFIGURE_EXISTING`), remembering to include `<branch>/_project` and `<branch>/state` in `allowed_writes` for every `W1..W5` `JOB`.
   - **Declining optional installs & resuming later:** You may decline any optional tool or cloud upload at Gate 1 (`READY_WITH_LIMITATIONS`). If a session times out or switches chats, resume cleanly via `workspaces/<id>/_project/state.md` and `checkpoint resume` from the exact recorded pending range.

---

## 3. Using 3-Layer `PDP` Presets & Utility CLIs

Browse [presets/INDEX.md](../presets/INDEX.md) for lifecycle guidance (`PDL-5W`) and the **5-Preset Tooling Ecosystem Matrix** (`CLI` / `Bundled Skills` / `Optional MCP / ADE Plugins` for `research`, `software-tool`, `desktop-web-app`, `automation`, `domain-workflow`):
- **Deep PDPs available now:** `domain-workflow`, `research`, and `software-tool` (plus thin index entries for `desktop-web-app`, `automation`, and `build-project`).
- **Pinning a PDP cleanly:** Keep `PROJECT.json` on schema v1 and pin your preset in `workspaces/<id>/_project/pdp.json` with `pdp_id`, `pdp_version`, `pdp_sha256`, and `local_overlay_paths`. Always preview diffs against `presets/presets_manifest.json` before updating so your local customizations are never overwritten.
- **Non-AI Utility CLIs (`domain_utility`), `Tool Discovery` & Opt-in `nlm`:** Tools like **`NotebookLM CLI` (`nlm`)**, `pandoc`, or `rg` stay strictly project-optional. During Stage 1 `Tool Discovery` (**only after initial intake passes `AMBIGUOUS_STOP`** — a bare `/new` stops to ask first before running any live probe), the agent probes what is already installed (`sync-capabilities --dry-run --include-utilities`), recommends useful domain tools (**including Opt-in `NotebookLM CLI` / `nlm` for large documents** such as research papers, scientific reports, office files, or long books), and prefers thin CLIs over heavy MCP schemas where shell works. Any cloud upload (e.g., `nlm source add`) passes through the **mandatory Cloud `Data-Egress Gate`** at Gate 1 (zero silent cloud uploads) and native CLI login (`nlm login`) with zero tokens in git.

---

## 4. Adaptive Communication Levels (`vibe | balanced | expert`) & Execution Rhythm

- **2-Layer Communication Adaptation ([communication-protocol.md](communication-protocol.md)):** Machine preferences (`default_tech_level`, `adaptive_level_enabled`, `chat_language`) live in git-ignored `config/user_preferences.local.json`, while each project keeps its isolated mode on 1 visible line in `workspaces/<id>/_project/state.md`. Switch anytime via natural chat or `/level <vibe|balanced|expert|off|on>` (`off` uses one neutral style). Safety gates and honest pushback never relax at any level.
- **Execution Rhythm ([execution-rhythm.md](execution-rhythm.md)):** Work flows in `Session` -> `Wave` -> `Stop` cycles across `Quick` / `Fast` / `Full` lanes on the same harness, using `Feasibility Probe`, `KV-Cache` static-top prompts, and `Tried & Failed Guard`.

---

## 5. Daily Operations & Learning (`CSE`)

- **Transparent `--host`:** Pass `--host <ade>` or set `WORKBENCH_HOST=<ade>`; otherwise `wb.py` auto-detects recognized ADE env vars or warns visibly with `HOST_FALLBACK_UNSPECIFIED`.
- **Skill Routing & `NO_MATCH`:** Translate non-English requests into concise English technical keywords before `python -B wb.py --json route "<query>"`. If `route` returns `NO_MATCH`, browse `skills/registry/skills_catalog_compact.json` and retry with an exact skill ID rather than weakening thresholds.
- **Continuous Learning (`CSE`):** Record `Issue` -> `Lesson` -> `Candidate` -> `Approved Work` in `workspaces/<id>/_project/registers/*.md` and keep `_project/state.md` current for clean session handoffs.

---

## 6. Shipped & Verified vs Planned

- **Shipped & verified (`v1.3.1`):** `wb.py` / `workbench_core` stdlib engine, `95` verified OSS skills, `/apwu-new` + `--bootstrap --approve-gate1 --pdp --comm-mode`, `--host` detection, `cli_registry` `role` (`6` `domain_utility` probes), `5` English starter templates wired to `_project/pdp.json` + `Communication Mode`, `3` deep `PDP`s + 5-family tooling ecosystem matrix, [execution-rhythm.md](execution-rhythm.md) (`Extract-Once Coverage Checklist` + `Consumer & Blast-Radius Trace`), 2-layer communication levels, human-first README EN/VI, and `verify-core --portable`.
- **Open roadmap:** Community-contributed deep `PDP`s for `desktop-web-app` & `automation`, additional verified OSS skill packs & ADE projections, and real-world cross-project workflow polish.
