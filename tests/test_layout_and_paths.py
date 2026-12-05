"""Unit tests for layout discovery, WORKBENCH_ROOT/CWD fallback, and path confinement."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from workbench_core.layout import CORE_LAYOUT, OSS_LAYOUT, detect_layout, discover_repo_root  # noqa: E402
from workbench_core.linter import _has_secret_leak  # noqa: E402
from workbench_core.paths import is_junction, relative, safe_path, within  # noqa: E402


class LayoutAndPathsTests(unittest.TestCase):
    def test_detect_layout_and_strict_mode(self):
        self.assertEqual(detect_layout(ROOT).mode, OSS_LAYOUT.mode)
        with tempfile.TemporaryDirectory(prefix=".aw-layout-") as td:
            tmp = Path(td)
            self.assertEqual(detect_layout(tmp).mode, CORE_LAYOUT.mode)
            with self.assertRaises(ValueError):
                detect_layout(tmp, strict=True)
            (tmp / "03_CAPABILITY_ROUTING/config").mkdir(parents=True)
            self.assertEqual(detect_layout(tmp, strict=True).mode, CORE_LAYOUT.mode)

    def test_discover_repo_root_falls_back_to_env_and_cwd(self):
        with tempfile.TemporaryDirectory(prefix=".aw-inst-") as td:
            fake_site = Path(td) / "site-packages/workbench_core/cli.py"
            fake_site.parent.mkdir(parents=True)
            fake_site.write_text("# installed package stub\n", encoding="utf-8")

            with patch.dict(os.environ, {"WORKBENCH_ROOT": str(ROOT)}):
                self.assertEqual(discover_repo_root(fake_site), ROOT.resolve())

            with patch.dict(os.environ, {"WORKBENCH_ROOT": str(Path(td) / "missing-root")}):
                with self.assertRaisesRegex(ValueError, "invalid WORKBENCH_ROOT"):
                    discover_repo_root(fake_site)

            env_no_root = {k: v for k, v in os.environ.items() if k != "WORKBENCH_ROOT"}
            with patch.dict(os.environ, env_no_root, clear=True), \
                    patch("workbench_core.layout.Path.cwd", return_value=ROOT / "skills"):
                self.assertEqual(discover_repo_root(fake_site), ROOT.resolve())

    def test_relative_within_and_safe_path_reject_escapes(self):
        self.assertEqual(relative("skills/core/workbench-router/SKILL.md").as_posix(),
                         "skills/core/workbench-router/SKILL.md")
        for bad in ("", "../secret.txt", "/etc/passwd", "skills/../../outside", "a\x00b"):
            with self.assertRaises(ValueError):
                relative(bad)

        self.assertTrue(within("skills/core/a.md", ["skills/core"]))
        self.assertFalse(within("skills/core-extra/a.md", ["skills/core"]))
        self.assertFalse(is_junction(ROOT))

        target = safe_path(ROOT, "skills/core/workbench-router/SKILL.md")
        self.assertTrue(target.is_file())
        with self.assertRaises(ValueError):
            safe_path(ROOT, "../outside.txt")

    def test_masked_secret_placeholder_handling(self):
        self.assertFalse(_has_secret_leak('const apiKey = "sk-proj-xxxxx"'))
        self.assertTrue(_has_secret_leak('const api' + 'Key = "real_prod_' + 'secret_9876"'))
        self.assertTrue(_has_secret_leak('const api' + 'Key = "sk-proj-' + 'livekey12345"'))
        self.assertTrue(_has_secret_leak("sk-" + ("a" * 24)))
        self.assertTrue(_has_secret_leak('const apiKey = "sk-' + ("x" * 20) + '"'))
        self.assertTrue(_has_secret_leak('const apiKey = "sk-proj-xxxxx"\nconst live = "sk-' + ("a" * 24) + '"'))


if __name__ == "__main__":
    unittest.main()
