---
name: release-hygiene
description: Prepare clean public releases using the 3-tier release cadence, leak guards, permissive license checks, and batched SemVer changelogs. Use before tagging a GitHub Release or syncing upstream starter changes.
license: MIT
---

# Release Hygiene

Keep commits frequent on the default branch while batching user-facing GitHub Releases cleanly.

## 3-Tier Release Cadence

- **Hotfix (`vX.Y.Z+1`, same day):** Critical runtime breakage, data-loss bug, or security/leak fix.
- **Important Feature (`vX.Y+1.0`, immediate after QA or 2–3 day batch):** Major capabilities or breaking compatibility changes.
- **Maintenance Polish (`vX.Y.Z+1`, weekly batch):** Minor refactors, documentation updates, and small fixes.

## Pre-Release Checklist

1. Verify every vendored pack under `skills/third-party/` has an explicit permissive `LICENSE` / `LICENSE.txt` (`MIT` or `Apache-2.0`) and `THIRD_PARTY_LICENSES.md` is current.
2. Confirm `L08_SECRET_PII_AND_PORTABILITY_GUARD` passes with zero secrets, personal home paths, or case collisions.
3. Rebuild `skills/registry/skills_index.json` and `skills/registry/skills_catalog_compact.json` if skills changed and run `python3 -m workbench_core --json verify-core --portable`.
4. Update `CHANGELOG.md` and create a SemVer tag (`vX.Y.Z`) for the GitHub Release.
