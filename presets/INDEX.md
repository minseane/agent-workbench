# APWU Process Definition Packages (`PDP` Presets Index)

> Lean `3-Layer` preset index for **Agentic Project Workbench Unified (`APWU`)**.
> Wave 2 ships **3 deep PDPs** for active consumers (`domain-workflow`, `research`, `software-tool`) and keeps remaining project families as thin index entries on top of the 5 existing structural templates to prevent preset bloat.

---

## 1. Three-Layer Ownership Separation

1. **`project_type` (Structural Template):** One of the 5 safe workspace skeletons under `templates/` (`domain-workflow`, `research`, `software-tool`, `desktop-web-app`, `automation`), creating `PROJECT.json` (schema v1), `AGENTS.md`, `README.md`, `harness_surfaces.json`, `_project/state.md`, and `_project/registers/*.md`.
2. **`PDP` (Reusable Lifecycle Knowledge):** Versioned, SHA-256-indexed lifecycle guidance (`domain-workflow.md`, `research.md`, `software-tool.md`) tracked in `presets_manifest.json`. Raw branch lessons are **never** injected straight into a PDP without `CSE` curation.
3. **`project-local overlay` (Branch Customizations):** Project-specific overrides, rules, and local extensions inside `<branch>/_project/` and `<branch>/AGENTS.md`. Never silently overwritten by upstream PDP updates.

---

## 2. Branch Pinning (`_project/pdp.json`) & 2-Way Update Preview

Keep `PROJECT.json` strictly on **schema v1** (`additionalProperties: false`). Branches that adopt a PDP pin it in `_project/pdp.json`:

```json
{
  "schema_version": 1,
  "pdp_id": "software-tool",
  "pdp_version": "1.0.0",
  "pdp_sha256": "<sha256-from-presets_manifest.json>",
  "base_project_type": "software-tool",
  "local_overlay_paths": [
    "AGENTS.md",
    "_project/registers/decisions.md"
  ],
  "last_reviewed_at": "2026-12-04"
}
```

### 2-Way Update Preview Protocol
Before updating a branch to a newer upstream PDP version:
1. Compare `_project/pdp.json` (`pdp_sha256`, `pdp_version`) against `presets_manifest.json`.
2. Preview the exact diff between the pinned PDP and the new upstream PDP, checking every path in `local_overlay_paths` for conflicts.
3. Apply approved lifecycle updates while **preserving all `local_overlay_paths` customizations**, then update `pdp_version`, `pdp_sha256`, and `last_reviewed_at` in `_project/pdp.json` and log the change in `_project/registers/changes.md`.

---

## 3. Preset Catalog (`3` Deep + `3` Thin Index)

| Family / Preset ID | Tier | Base `project_type` | File | Primary Use Case |
|---|---|---|---|---|
| `domain-workflow` | `DEEP` | `domain-workflow` | [domain-workflow.md](domain-workflow.md) | Multi-stage domain pipelines & adopting existing multi-repo production systems |
| `research` | `DEEP` | `research` | [research.md](research.md) | Evidence-first research, tiered batch reading, CLI-vs-MCP & optional `domain_utility` CLIs (`nlm`, `pandoc`, `rg`) |
| `software-tool` | `DEEP` | `software-tool` | [software-tool.md](software-tool.md) | CLIs, libraries, deterministic utilities & developer tooling |
| `desktop-web-app` | `THIN_INDEX` | `desktop-web-app` | — *(uses base template + `NEW_ONBOARDING.md`)* | Desktop/web UI apps; deepen only when an active pilot/consumer requires it |
| `automation` | `THIN_INDEX` | `automation` | — *(uses base template + `NEW_ONBOARDING.md`)* | Scheduled/event-driven jobs & scripts; deepen only when an active pilot/consumer requires it |
| `build-project` | `THIN_INDEX` | `software-tool` *(default; or `desktop-web-app`)* | — *(alias route to base template + `NEW_ONBOARDING.md`)* | General greenfield product build; defaults to `software-tool` unless `desktop-web-app` is chosen at Stage 1 |
