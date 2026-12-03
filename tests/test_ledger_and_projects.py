"""Unit tests for append-only hash-chained ledger, Job allowlists, and OSS project isolation."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from workbench_core.ledger import Ledger  # noqa: E402
from workbench_core.models import Job  # noqa: E402
from workbench_core.paths import digest, json_bytes  # noqa: E402
from workbench_core.projects import ProjectFactory, ProjectManifest  # noqa: E402


class LedgerAndProjectsTests(unittest.TestCase):
    def test_ledger_appends_verifies_chain_and_rejects_tampering(self):
        with tempfile.TemporaryDirectory(prefix=".aw-led-") as td:
            ledger_path = Path(td) / "events.jsonl"
            ledger = Ledger(ledger_path)
            content_sha = digest(b"skill-content")
            ev_sha = digest(b"evidence")

            first = ledger.append(
                "selected",
                job_id="job-01",
                skill_id="workbench-router",
                host="codex",
                source="core",
                version="1.0.0",
                content_hash=content_sha,
                evidence="workspaces/demo/plan.md",
                outcome="PASS",
            )
            second = ledger.append(
                "read",
                job_id="job-01",
                skill_id="workbench-router",
                host="codex",
                source="core",
                version="1.0.0",
                content_hash=content_sha,
                evidence="workspaces/demo/SKILL.md",
                outcome="PASS",
                evidence_hash=ev_sha,
            )
            self.assertEqual(second["previous_hash"], first["event_hash"])
            self.assertEqual(len(ledger.read()), 2)

            with self.assertRaisesRegex(ValueError, "sanitized"):
                ledger.append(
                    "selected",
                    job_id="job-01",
                    skill_id="workbench-router",
                    host="codex",
                    source="core",
                    version="1.0.0",
                    content_hash=content_sha,
                    evidence="workspaces/demo/sk-12345678",
                    outcome="PASS",
                )

            raw = ledger_path.read_text(encoding="utf-8")
            ledger_path.write_text(raw.replace("workbench-router", "tampered-skill", 1), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "ledger chain is invalid"):
                ledger.read()

    def test_job_allowlists_and_project_boundary(self):
        job = Job.from_dict({
            "job_id": "oss-job-1",
            "objective": "Verify scoped file permissions.",
            "intent": "qa",
            "project": "demo-app",
            "scope": "GENERAL",
            "inputs": [],
            "allowed_reads": ["workspaces/demo-app"],
            "allowed_writes": ["workspaces/demo-app/out"],
            "forbidden_side_effects": ["remote-push"],
            "risk": "low",
            "constraints": ["stdlib only"],
            "outputs": [],
            "acceptance_criteria": ["tests pass"],
            "required_capabilities": [],
            "approval_gates": {"write_out": "APPROVED", "deploy": "PENDING"},
            "integrator": "maintainer",
        })
        self.assertTrue(job.allows("workspaces/demo-app/README.md"))
        self.assertFalse(job.allows("config/harness_surfaces.json"))
        self.assertTrue(job.allows("workspaces/demo-app/out/report.md", write=True, gate="write_out"))
        self.assertFalse(job.allows("workspaces/demo-app/out/report.md", write=True, gate="deploy"))
        self.assertFalse(job.allows("workspaces/demo-app/out/report.md", write=True, gate="write_out", effect="remote-push"))

        with tempfile.TemporaryDirectory(prefix=".aw-fac-") as td:
            tmp = Path(td)
            (tmp / "src/workbench_core").mkdir(parents=True)
            (tmp / "config").mkdir(parents=True)
            (tmp / "skills").mkdir(parents=True)
            (tmp / "templates/software-tool").mkdir(parents=True)
            (tmp / "config/project_registry.json").write_bytes(json_bytes({"schema_version": 1, "projects": []}))
            (tmp / "templates/software-tool/PROJECT.json").write_bytes(
                (ROOT / "templates/software-tool/PROJECT.json").read_bytes()
            )
            factory = ProjectFactory(tmp)
            factory.create(ProjectManifest(
                project_id="demo-app",
                project_type="software-tool",
                name="Demo App",
                objective="Test boundary enforcement.",
                owner="maintainer",
                integrator="maintainer",
            ))
            inside = factory.resolve_project_path("demo-app", "notes/plan.md")
            self.assertTrue(inside.is_relative_to((tmp / "workspaces/demo-app").resolve()))
            with self.assertRaises(ValueError):
                factory.resolve_project_path("demo-app", "../other/secret.txt")


if __name__ == "__main__":
    unittest.main()
