# APWU Process Definition Packages (`PDP` Presets Index)

> Lean `3-Layer` preset index for **Agentic Project Workbench Unified (`APWU`)**.
> All **5 primary project families** (`domain-workflow`, `research`, `software-tool`, `desktop-web-app`, `automation`) ship as **deep SHA-256 verified PDPs** (`~110–160` lines each), while `build-project` remains a `THIN_INDEX` routing alias on top of the 5 structural templates.

---

## 1. Three-Layer Ownership Separation

1. **`project_type` (Structural Template):** One of the 5 safe workspace skeletons under `templates/` (`domain-workflow`, `research`, `software-tool`, `desktop-web-app`, `automation`), creating `PROJECT.json` (schema v1), `AGENTS.md`, `README.md`, `harness_surfaces.json`, `_project/state.md`, `_project/registers/*.md`, and `research/00_onboarding_recon.md`.
2. **`PDP` (Reusable Lifecycle Knowledge):** Versioned, SHA-256-indexed lifecycle guidance (`domain-workflow.md`, `research.md`, `software-tool.md`, `desktop-web-app.md`, `automation.md`) tracked in `presets_manifest.json`. Raw branch lessons are **never** injected straight into a PDP without `CSE` curation.
3. **`project-local overlay` (Branch Customizations):** Project-specific overrides, rules, and local extensions inside `<branch>/_project/` and `<branch>/AGENTS.md`. Never silently overwritten by upstream PDP updates.

---

## 2. Branch Pinning (`_project/pdp.json`) & 2-Way Update Preview

Keep `PROJECT.json` strictly on **schema v1** (`additionalProperties: false`). Branches that adopt a PDP pin it in `_project/pdp.json`:

```json
{
  "schema_version": 1,
  "pdp_id": "software-tool",
  "pdp_version": "1.1.0",
  "pdp_sha256": "<sha256-from-presets_manifest.json>",
  "base_project_type": "software-tool",
  "local_overlay_paths": [
    "AGENTS.md",
    "_project/registers/decisions.md"
  ],
  "last_reviewed_at": "2026-12-05"
}
```

### 2-Way Update Preview Protocol
Before updating a branch to a newer upstream PDP version:
1. Compare `_project/pdp.json` (`pdp_sha256`, `pdp_version`) against `presets_manifest.json`.
2. Preview the exact diff between the pinned PDP and the new upstream PDP, checking every path in `local_overlay_paths` for conflicts.
3. Apply approved lifecycle updates while **preserving all `local_overlay_paths` customizations**, then update `pdp_version`, `pdp_sha256`, and `last_reviewed_at` in `_project/pdp.json` and log the change in `_project/registers/changes.md`.

---

## 3. Preset Catalog (`5` Deep + `1` Thin Index Alias)

| Family / Preset ID | Tier | Base `project_type` | File | Primary Use Case |
|---|---|---|---|---|
| `domain-workflow` | `DEEP` | `domain-workflow` | [domain-workflow.md](domain-workflow.md) | Multi-stage domain pipelines & adopting existing multi-repo production systems |
| `research` | `DEEP` | `research` | [research.md](research.md) | Evidence-first research, `100+` file range tracking, CLI-vs-MCP, Web-AI & Opt-in `nlm` |
| `software-tool` | `DEEP` | `software-tool` | [software-tool.md](software-tool.md) | CLIs, libraries, deterministic utilities & developer tooling |
| `desktop-web-app` | `DEEP` | `desktop-web-app` | [desktop-web-app.md](desktop-web-app.md) | Interactive web apps, PWAs, Tauri/Electron apps, Playwright/`axe-core`/`LCP` |
| `automation` | `DEEP` | `automation` | [automation.md](automation.md) | Scheduled jobs, ETL pipelines, SQLite idempotency locks & zero-write `--dry-run` |
| `build-project` | `THIN_INDEX` | `software-tool` *(default; or `desktop-web-app`)* | — *(alias route to base template + `NEW_ONBOARDING.md`)* | General greenfield product build; defaults to `software-tool` unless `desktop-web-app` is chosen at Stage 1 |

---

## 4. Preset Tooling Ecosystem Matrix (ADE + Non-ADE Domain Tools + Optional Bridges)

Probe local CLIs read-only with `--include-utilities` (`sync-capabilities --dry-run --include-utilities`). Verify every Non-ADE tool across `DOCUMENTED_FIT -> INSTALLED_LOCALLY -> SMOKE_TESTED_ON_SAMPLE`. Keep cloud tools (`nlm`, Web-AI `pack-context`, Workspace MCPs) strictly **Opt-In** behind **Dual Group `D` Data-Egress Lock**.

| Preset Family | Recommended Local / Non-ADE / Opt-In CLIs | Bundled APWU Skills (`route` -> `load`) | Optional MCP / Bridges |
|---|---|---|---|
| `research` | `Zotero`, `Jupyter`/`Quarto`, `NumPy`/`SciPy`, `ASE`/`RDKit`/`Pymatgen`, `pdfplumber`/OCR, `pandoc`, `rg`, `yt-dlp`, `ffmpeg`, Opt-in `nlm` | `deep-reader`, `research-ops`, `critical-thinking`, `anthropic-pdf`, `docs-sync-audit` | `markitdown`, `context7`, `basic-memory`, Web-AI `pack-context`/`ingest-return` |
| `software-tool` | `uv`/`build`, `pytest`, `Cargo`/`Go`/`.NET`, `sqlite3`, `docker`, `Blender`/`FreeCAD` CLI, `git`, `gh`, `rg` | `test-driven-development`, `codebase-design`, `cli-creator`, `poka-yoke`, `security-review`, `docs-sync-audit` | `github`, `context7`, `serena`, Web-AI `W4` blind audit pack |
| `desktop-web-app` | `node`, `npm`, `gh`, `docker`, Playwright + `axe-core`, Tauri/Electron probes | `design-review`, `devex-review`, `security-and-hardening`, `code-review`, `docs-sync-audit` | `playwright`, Chrome DevTools MCP (`LCP`, a11y, cookies), Web-AI UX/a11y pack |
| `automation` | OS schedulers (`schtasks`/`cron`/`systemd`), `DuckDB`/`Polars`, SQLite idempotency locks, `python`, `uv`, `gh`, `ffmpeg`, `pandoc` | `autonomous-agent-harness`, `plan-orchestrate`, `poka-yoke`, `verification-before-completion`, `docs-sync-audit` | Google Workspace (`gdrive`, `gsheets`, `gmail`, `gcalendar` + Data-Egress Gate), Web-AI failure-mode audit |
| `domain-workflow` | CAT/localization suites, Calibre/EPUB, LibreOffice/`pandoc`, `Blender`/`FreeCAD`, `SciPy`/`ASE`, `rg`, Opt-in `nlm` | `domain-modeling`, `eval-harness`, `module-regression`, `grilling`, `docs-sync-audit` | `basic-memory`, `markitdown`, Web-AI `pack-context`/`ingest-return` |

- **Distribution & Two-Way Community Guides (`W1` Platform Research -> `W5` Shipping):** See [Target Platform Research Guide](../docs/publishing/INDEX.md), [GitHub Publishing & Two-Way Exchange Playbook](../docs/publishing/github-publishing-and-community.md), and [Hướng Dẫn Tiếng Việt](../docs/publishing/two-way-exchange-guide.vi.md).
