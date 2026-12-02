# Upgrade Guide

Follow these steps when upgrading `agent-workbench` between releases:

1. **Check local overrides:** Your machine-specific `config/*.local.json` files and `skills/local_catalog/` are git-ignored and remain untouched when pulling new releases.
2. **Pull or download the new release tag** (e.g., `v1.1.0`).
3. **Run health diagnostics & verification:**
   ```bash
   PYTHONPATH=src python3 -B -m workbench_core --json doctor
   PYTHONPATH=src python3 -B -m workbench_core --json verify-core
   ```
4. **Refresh capability probes if needed:**
   ```bash
   PYTHONPATH=src python3 -B -m workbench_core --json sync-capabilities --dry-run
   ```
5. Review [CHANGELOG.md](CHANGELOG.md) for any schema or layout notes before migrating active workspaces.
