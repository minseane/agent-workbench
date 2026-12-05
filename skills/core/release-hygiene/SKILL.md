---
name: release-hygiene
description: Prepare clean public releases using the 3-tier release cadence, leak guards, OSS license checks, and batched SemVer changelogs. Use before tagging a GitHub Release or syncing upstream starter changes.
license: AGPL-3.0
---

# Release Hygiene

Keep commits frequent on the default branch while batching user-facing GitHub Releases cleanly.

## 3-Tier Release Cadence

- **Hotfix (`vX.Y.Z+1`, same day):** Critical runtime breakage, data-loss bug, or security/leak fix.
- **Important Feature (`vX.Y+1.0`, immediate after QA or 2–3 day batch):** Backward-compatible new capabilities or CLI additions.
- **Breaking Release (`vX+1.0.0` after `v1.0.0`):** Breaking CLI, schema, or compatibility changes.
- **Maintenance Polish (`vX.Y.Z+1`, weekly batch):** Minor refactors, documentation updates, and small fixes.

## Pre-Release Checklist

1. Verify every vendored pack under `skills/third-party/` carries an explicit approved OSS `LICENSE` / `LICENSE.txt` (`MIT`, `Apache-2.0`, `BSD`, `GPL-3.0`, or `AGPL-3.0`, rejecting `CC-BY-NC` and unlicensed repos) and `THIRD_PARTY_LICENSES.md` is current.
2. Confirm `L01_INSTRUCTION_BUDGET` (including OSS Human-First README length/hygiene & zero internal telemetry) and `L08_SECRET_PII_AND_PORTABILITY_GUARD` pass cleanly, and confirm `config/runtime_profiles.json` remains neutral (`[]` / `{}`).
3. Rebuild `skills/registry/skills_index.json` and `skills/registry/skills_catalog_compact.json` if skills changed and run `python wb.py --json verify-core --portable`.
4. Update `CHANGELOG.md`, `pyproject.toml`, GitHub About/Topics tags, clean `git archive` ZIP + `.sha256`, and create an annotated SemVer tag (`vX.Y.Z`) following `docs/publishing/github-publishing-and-community.md`.
