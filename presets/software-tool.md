# PDP: `software-tool` (`v1.0.1`)

> **Reusable Process Definition Package (`PDP`)** for CLIs, developer libraries, and standalone engineering tools under **Agentic Project Workbench Unified (`APWU`)**.
> Pin this preset in your branch's `_project/pdp.json` and keep implementation/tests isolated inside the branch.

---

## 1. Ownership & Boundaries (`3-Layer Separation`)
- **Layer 1 — Structural Template (`software-tool`):** Owns branch directories, `PROJECT.json` (schema v1), `harness_surfaces.json`, `_project/state.md`, and `_project/registers/*.md`.
- **Layer 2 — This `PDP`:** Owns the `PDL-5W` engineering workflow (`pdp_id: "software-tool"`, `version: "1.0.1"`).
- **Layer 3 — Project-Local Overlay:** Owns tool specs, CLI/API contracts, test fixtures, and packaging/release scripts inside the branch.

---

## 2. `PDL-5W` Engineering Lifecycle

| Stage | Focus | Required Evidence & Gate |
|---|---|---|
| **`W1` Discovery & Contract** | Define target users, CLI/API inputs & outputs, failure modes, OS portability (`Windows`/`Linux`/`macOS`), and dependency budget (prefer zero-bloat stdlib when practical). | Contract `A–D` + **Gate 1** (`--bootstrap --approve-gate1`). |
| **`W2` Architecture & Task Plan** | Specify module boundaries, error contracts, negative test cases, and `tasks/WORK.json` DAG; pin `_project/pdp.json`; verify host/tooling with `doctor` + `route`. | Written spec/plan + `JOB` allowlists + **Gate 2** approval before `BUILD`. |
| **`W3` Implementation & Tests** | Implement in `work/staging/<task_id>/` (or branch `src/` under approved `BUILD` `JOB`), writing unit + subprocess + negative/edge tests alongside code (`NO_STUBS`, zero silent fallbacks). | Passing local test suite + hash-bound `FileEvidence` + integrator promotion. |
| **`W4` Assurance & Release** | Run deterministic Tier 0 gates (`lint` + `unittest` + portability checks), followed by Tier 1 sweep and surgical Tier 2 blind audit on critical security/confinement paths. | `QA_RECEIPT` + clean CLI/API docs + updated `CHANGELOG`/`README`. |
| **`W5` Maintenance & Evolution** | Triage regressions and feature requests through the **6-Step `W5` Mini-Loop**; keep evaluation criteria on `LOCKED` surfaces immutable while adding new regression cases. For `v1 -> v2` product evolution, edit mutable product source under approved `BUILD` `src/` and promote versioned integration deliverables (`deliverables/v1`, `deliverables/v2`) via new tasks so immutable `INTEGRATED` evidence hashes and historical receipts/checkpoints remain intact. | Updated `_project/registers/` (`lessons.md`, `changes.md`) + `_project/state.md`. |

---

## 3. Recommended Tooling (`CLI` / `Skills` / `Optional MCP`) & Quality Rules
- **Tooling Baseline:** Probe local CLIs via `sync-capabilities --dry-run --include-utilities` (`uv`, `pytest`, `git`, `gh`, `rg`, `docker`). Route bundled skills (`test-driven-development`, `codebase-design`, `cli-creator`, `poka-yoke`, `security-review`), and use optional MCPs (`github`, `context7`, `serena`) only when IDE integration or remote PR ops need them.
- **Fail-Closed & Portability:** Validate relative paths, reject symlinks/junctions inside workspaces, wrap Windows `.cmd` tools via `cmd.exe /d /s /c` with `shell=False` and strict character checks, and sanitize environment variables before subprocess execution.
- **`CSE` Admission Check:** Before proposing a branch helper or rule for shared reuse:
  1. Log the `Issue` -> `Lesson` -> `Candidate` progression in `_project/registers/lessons.md`.
  2. Verify at least `1` concrete positive case plus an unseen edge variant without weakening `LOCKED` tests.
  3. Escalate upstream to Core **only** when cross-project value spans `>=2` distinct project types, eliminates real observed pain without bloat, and passes full Core `unittest`.
- **Transparent Reporting:** End build/QA turns with `DONE / UNTESTED / NEEDS INPUT`, exact commands, exit codes, and observed test counts.
