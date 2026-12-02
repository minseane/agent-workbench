## Summary
- What changed and why?

## Checklist
- [ ] Pure Python 3.11–3.13 stdlib only (`dependencies = []`)
- [ ] No `*.local.json`, personal home paths, or secrets added
- [ ] Any vendored third-party skill includes a verified permissive `LICENSE` (`MIT` / `Apache-2.0`)
- [ ] `PYTHONPATH=src python3 -B -m workbench_core --json verify-core` passes locally
