"""APWU Wave 2 verification tests for Public Starter presets, EN/VI user guides, and Layer-1 branding."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PublicStarterApwuWave2Tests(unittest.TestCase):
    def test_public_presets_and_manifest_integrity(self):
        presets_dir = ROOT / "presets"
        for fname in ("INDEX.md", "presets_manifest.json", "domain-workflow.md", "research.md", "software-tool.md"):
            self.assertTrue((presets_dir / fname).is_file(), fname)

        manifest = json.loads((presets_dir / "presets_manifest.json").read_text(encoding="utf-8-sig"))
        by_id = {row["pdp_id"]: row for row in manifest["presets"]}
        self.assertEqual(
            set(by_id),
            {"domain-workflow", "research", "software-tool", "desktop-web-app", "automation", "build-project"},
        )
        for pid in ("domain-workflow", "research", "software-tool"):
            row = by_id[pid]
            self.assertEqual(row["tier"], "DEEP")
            actual_sha = hashlib.sha256((presets_dir / f"{pid}.md").read_bytes()).hexdigest()
            self.assertEqual(row["sha256"], actual_sha, pid)

    def test_layer1_apwu_branding_and_bilingual_guides_keep_layer2_intact(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(readme.splitlines()), 180)
        for token in (
            "Agentic Project Workbench Unified",
            "APWU",
            "workbench_core",
            "wb.py",
            "Shipped & Verified",
            "Planned",
            "docs/user-guide.md",
            "docs/user-guide.vi.md",
            "docs/new-onboarding.md",
            "presets/INDEX.md",
            "verify-core --portable",
        ):
            self.assertIn(token, readme)

        vi_readme = (ROOT / "docs/readme.vi.md").read_text(encoding="utf-8")
        self.assertIn("Agentic Project Workbench Unified", vi_readme)
        self.assertIn("user-guide.vi.md", vi_readme)
        self.assertIn("wb.py", vi_readme)

        for guide_rel in ("docs/user-guide.md", "docs/user-guide.vi.md"):
            guide = (ROOT / guide_rel).read_text(encoding="utf-8")
            self.assertIn("APWU", guide)
            self.assertIn("Gate 1", guide)
            self.assertIn("Gate 2", guide)
            self.assertIn("_project/pdp.json", guide)
            self.assertIn("nlm", guide)
            self.assertIn("wb.py", guide)

        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(agents.splitlines()), 120)
        self.assertIn("Agentic Project Workbench Unified", agents)
        self.assertIn("presets/", agents)


if __name__ == "__main__":
    unittest.main()
