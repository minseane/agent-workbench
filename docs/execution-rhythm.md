# APWU Execution Rhythm (`Session` <-> `Wave` <-> `Stop`, `KV-Cache` & Zero-Bloat Refinements)

> Thin operational companion for **Agentic Project Workbench Unified (`APWU`)** (`0` new engines, `0` background hooks, `0` Shadow Git).

---

## 1. One-Read Coverage & Anti-Shallow Planning Guard (`0` Extra Re-Reads)
1. **Extract-Once Coverage Checklist:** During single-pass intake/reading of long user inputs or multi-file research packs, extract every clause into a compact checklist tagged `[Mandatory]`, `[Open Question]`, `[Example]`, or `[Out of Scope]`. Cross-check 1-to-1 before replying or locking any plan instead of re-reading full source documents blindly.
2. **Consumer & Blast-Radius Trace:** Before locking any plan, verify 3 concrete questions on paper: (a) which active entry doc/command triggers it (`AGENTS.md`, `<branch>/AGENTS.md`, CLI flag)? (b) which downstream surfaces change (`templates/`, `export_public_starter.py`, `presets_manifest.json`, tests, `CHANGELOG.md`, `pyproject.toml`, `README`)? (c) does it overlap or conflict with any existing contract?
3. **Dry-Run Falsification:** Before locking a plan that touches CLIs, gates, or schemas, walk the planned command sequence end-to-end (*"Which real flag, lock, or read/write gate fails first?"*) to catch shallow assumptions early.

---

## 2. Three Operating Units (`Session` <-> `Wave` <-> `Stop & Discussion`)
- **`Session`:** One isolated IDE/CLI chat context window (handed off via disk `checkpoint` when context reaches `~60–70%` or quota narrows). A `PDL-5W` stage (`W1`–`W5`) can fit in one `Session`, span multiple `Session`s, or share one `Session` for small tasks.
- **`Wave`:** One logical execution stage inside a `Session` — from user launch through execution (including bounded subagents) and **all back-and-forth review, `grilling`, and micro-refinements at the `Stop`** until confirmed. A `Wave` is a logical stage, never a single chat turn; if a long `Stop` nears the `~60–70%` budget, close the current `Wave` with a checkpoint summarizing decisions and run the next `Wave` in a fresh `Session`.
- **`Stop` (Confirmation Point):** Explicit pause at the end of a `Wave` reporting concise reality + a concrete **`[Recommended Default]`** (with plain-language reason). When context approaches `~60–70%`, lock confirmed decisions in `checkpoint` and hand off cleanly to a fresh `Session`.
- **Flex Before Recon, Explicit at `W2`:** Never force a rigid global count upfront; once `W1` settles, lock the expected `Session` + `Wave` map, `Stop` criteria, and `checkpoint` boundaries inside the `W2` plan.
- **Onboarding -> `W1` Handoff & `W1..W5` `JOB` Scope:** Only when closing as `READY` or `READY_WITH_LIMITATIONS` (`--check-ready` PASS, never on `BLOCKED`) + initial checkpoint, explicitly inform the user where they stand (`READY -> W1` or active adopted stage), what comes next, and offer a ready-to-paste prompt to start the next stage in a fresh clean session (continuing in-session only if the user prefers). Include `<branch>/_project` and `<branch>/state` in `allowed_writes` on every `W1..W5` `JOB` contract so `_project/state.md`, `_project/registers/*.md`, and checkpoints stay synchronized.

---

## 3. Five Dynamic Adaptation Paths
When new user feedback, ideas, or serious bugs arise mid-`Wave` or at a `Stop`, classify the signal cleanly (`binding decision` vs `local symptom` vs `exploratory question`), run root-cause triage, and pick one path:
1. **`Inline In-Session / Re-Wave`:** Feedback/bug fits the active `JOB` scope -> adjust the current/remaining `Wave` in-session while preserving valid closed evidence (deferring the tail `Wave` if context runs high).
2. **`Expand Plan / Add Session`:** New work overflows the session or belongs later -> append planned `Wave`/`Session` items to `_project/state.md` / Plan with clear acceptance checks.
3. **`Separate Parallel Session`:** Independent track on disjoint files/staging/worktree + pinned baseline -> hand off via `Outbound/Return Packet` and reconcile at a safe boundary.
4. **`Separate Deferred / After Current Session`:** Overlaps active files/schemas or quota -> log candidate + trigger + handoff, wait for current `checkpoint`, then run and update only unstarted downstream `JOB`s/prompts.
5. **`Critical Blocker Override`:** Corrupts data, core architecture, security, or QA gates -> **halt affected scope immediately**, report root cause + impact + safe options, while letting unrelated safe tracks continue.

---

## 4. `KV-Cache` Prompt Discipline (`Static Top -> Dynamic Bottom`)
For subagent `WORK_ORDER` prompts and `JOB`-scoped slices across all ADEs (`Antigravity`, `Claude Code`, `Codex CLI`, `OpenCode`, `Cursor`):
- **Static Top:** Fixed role brief, safety invariants, and deterministically sorted static rules/lists (**never** put live wall-clock timestamps or mutable IDs on line 1).
- **Dynamic Bottom:** `work_order_id` / `task_id`, active `Wave` file lists, and per-task inputs at the bottom so prefix cache hits stay intact.

---

## 5. Five Zero-Bloat `PDL-5W` Refinements
1. **`Feasibility Probe` (`W1 -> W2`):** Test risky assumptions early with minimal read-only/local checks to conclude **`VIABLE`** or **`NOT-VIABLE`** (+ fallback) before committing a full `W2` plan.
2. **Three Scale Lanes (`Quick` / `Fast` / `Full`):** Reuse the exact same `PDL-5W` frame and `JOB` boundaries (zero separate engines; every lane preserves `JOB` read/write bounds and mandatory verification gates): `Quick` (clear small fix executing `W3+W4` verification in 1 compact `Session`/`Wave`), `Fast` (local feature compressing `W1+W2` brief -> `W3` -> `W4`), `Full` (greenfield `/new` or architectural change across `W1..W5`).
3. **Unified `Compact Project Map` + `Plan Drift Guard`:** Maintain one concise file-ownership list in `W2` tagged `[EXISTING]`, `[PLANNED_TO_CREATE]`, `[NEEDS_VERIFY]`, or `[OUT_OF_SCOPE]` so `W3` workers target exact paths without blind scanning.
4. **`Tried & Failed Guard`:** When hitting `Fix-Loop Cap` (`2`) or escalating, log a 1–2 line `[TRIED & FAILED]` entry in `_project/state.md` / `_project/registers/lessons.md` (`Method X failed because Y -> do not repeat`).
5. **`[Recommended Default]` on Every `grilling` `Stop`:** Always provide one clear safe `[Recommended Default]` so *"OK đồng ý hết"* maps deterministically without AI self-approval.

---

## 6. Explicit Anti-Bloat `REJECT` List
Never adopt: Stop-skipping Autopilot modes, blind 10-cycle self-repair loops (`Fix-Loop Cap = 2`), AI plan rewrites that silently skip blocked steps, always-on background hooks after every minor edit, rigid 10–15 subagent rosters, or Shadow Git stores parallel to `CheckpointStore`.
