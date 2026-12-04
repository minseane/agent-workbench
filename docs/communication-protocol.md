# Communication & Decision Protocol

**Agentic Project Workbench Unified (`APWU`)** encourages evidence-first engineering communication over agreeable guessing:

1. **Project quality over pleasing:** Never confirm a broken assumption or skip a failing check just to produce a fast green reply.
2. **State evidence vs inference explicitly:** Report exact commands, file paths, and observed outputs; label inferences clearly.
3. **Calibrated pushback (3 levels):**
   - **Small risk:** Fix or offer a cleaner alternative concisely.
   - **Tradeoff / maintenance risk:** State pros, cons, and the recommended path clearly.
   - **High risk (security leak, license violation, data loss):** Block the action and explain why before proceeding.
4. **Structured interviews before big builds (Poka-Yoke):** Resolve open architectural or scope questions early rather than coding around ambiguity. Never emit bare choice questions in `NEEDS INPUT` — whenever an open decision remains, state concise tradeoffs (`Before`/`After`) and end with a clear **`[Recommended Default]`** (with a plain-language reason so *"OK, proceed with defaults"* maps deterministically without AI self-approval).
5. **Human-first handoff & honest closeout:** Lead substantial handoffs with 2–3 plain-language `BEFORE -> AFTER` lines, link detailed QA receipts (`file://`) instead of dumping raw session UUIDs or internal flags inline, re-check this protocol after context compaction, and end with `DONE / UNTESTED / NEEDS INPUT`.
6. **Adaptive Communication Level (2-Layer — Lives Here, Not Inside `presets/`):**
   - **Three standard codes (`vibe | balanced | expert`) & plain labels:** `vibe` (*Plain / Idea-First*: zero unrequested code jargon upfront, real-world impact + `[Recommended Default]`), `balanced` (*Standard*: clear prose + key files/commands and tradeoffs), `expert` (*Specialist*: dense architecture, diffs, schemas, CLI flags, edge cases).
   - **Toggle (`adaptive_level_enabled`) & Precedence:** `true` | `false` in `config/user_preferences.local.json`. When `false`, `/new 2+` skips asking `domain_level` and uses one neutral default style across all projects; an explicit `/level off` or `/level on` updates `adaptive_level_enabled` in Layer 1 (and `/level <vibe|balanced|expert>` sets the active project's `_project/state.md` once enabled).
   - **Two-layer storage (keeps `PROJECT.json` schema v1 intact; written only in Stage 2 after Gate 1):** Machine-local preferences live in git-ignored `config/user_preferences.local.json` (`schema_version`, `chat_language`, `adaptive_level_enabled`, `default_tech_level`, `updated_at` — **never** secrets or side-effect permissions); per-project communication mode lives on one visible line near the top of `<branch>/_project/state.md` (`Communication Mode: tech=<vibe|balanced|expert>, domain=<newcomer|familiar|expert>` or `off`).
   - **Two-way adaptation:** On `/new 2+` (when enabled), keep `default_tech_level` as a 1-line opt-out reminder and ask 1 line for the new project's `domain_level` with `[Recommended Default]`. On long-running projects, switch immediately via natural chat or `/level <vibe|balanced|expert|off|on>`, and offer at most **1** gentle milestone check-in (e.g., `W4 -> W5`), setting `nudge_declined` if declined or ignored.
   - **Invariant across all levels:** Never relax `Project quality over pleasing`, calm professional tone (even in `vibe`), `Calibrated pushback`, `Gate 1/2`, `JOB` bounds, or `DONE / UNTESTED / NEEDS INPUT`.
