---
name: qa-funnel
description: Execute the 3-tier verification and cross-model QA funnel (deterministic Tier 0 -> surface sweep Tier 1 -> blind deep review Tier 2) with honest provenance tracking. Use before shipping major changes, releases, or security-sensitive PRs.
license: AGPL-3.0
---

# QA Funnel

Never rely solely on unisolated self-review for non-trivial changes. Ascend the funnel in order:

1. **Tier 0 (Mandatory, 0 tokens):** Run `python3 -m workbench_core --json verify-core` (`lint -> validate -> doctor -> unittest`). Fix all failures before invoking any LLM reviewer.
2. **Tier 1 (Surface Sweep):** Run a fast read-only sweep over changed files to catch edge cases, missing tests, or doc drift.
3. **Tier 2 (Blind Deep Review):** Pass ONLY the exact target files/diff with zero builder rationale to a strong external CLI reviewer (`codex`, `claude-code`, or `opencode`) or a fresh-context blind subagent if external CLIs are unavailable.
4. Record honest provenance (`CROSS_MODEL` vs `FRESH_CONTEXT_SAME_HOST`) alongside exact command outputs.
