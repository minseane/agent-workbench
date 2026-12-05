"""Unit tests for runtime QA fallback, model/effort guards, doctor MAX_PATH warnings, and SSRF sync safety."""
import io
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from workbench_core.doctor import run_doctor  # noqa: E402
from workbench_core.paths import json_bytes  # noqa: E402
from workbench_core.runtimes import (  # noqa: E402
    AntigravityCLIAdapter,
    CodexCLIAdapter,
    _safe_runtime_environment,
    resolve_qa_runtime,
)
from workbench_core.skills_sync import (  # noqa: E402
    _MAX_PATH_DEPTH,
    _SafeGitHubRedirectHandler,
    sync_curated_source,
)


class RuntimesAndSyncTests(unittest.TestCase):
    def test_qa_runtime_fallback_and_model_effort_guards(self):
        chain = resolve_qa_runtime(
            ROOT,
            which_fn=lambda exe: f"/usr/bin/{exe}" if "codex" in exe else None,
            os_name="posix",
            active_host="antigravity",
        )
        self.assertEqual(chain["selected"], "codex")
        self.assertEqual(chain["provenance"], "EXTERNAL_CLI_CANDIDATE")
        self.assertEqual(chain["evidence_status"], "PLANNED_FROM_EXECUTABLE_PRESENCE")

        same_host = resolve_qa_runtime(
            ROOT,
            which_fn=lambda exe: f"/usr/bin/{exe}" if "codex" in exe else None,
            os_name="posix",
            active_host="codex",
        )
        self.assertEqual(same_host["selected"], "codex")
        self.assertEqual(same_host["provenance"], "SAME_HOST_CLI_CANDIDATE")

        # Q06: when both CLIs are present and active_host is codex, prefer distinct external CLI (claude-code)
        prefer_other = resolve_qa_runtime(
            ROOT,
            which_fn=lambda exe: f"/usr/bin/{exe}" if exe in {"codex", "claude"} else None,
            os_name="posix",
            active_host="codex",
        )
        self.assertEqual(prefer_other["selected"], "claude-code")
        self.assertEqual(prefer_other["provenance"], "EXTERNAL_CLI_CANDIDATE")

        # Q06/Q12: write-only opencode is never selected for read-only QA
        reject_opencode = resolve_qa_runtime(
            ROOT,
            preferred_chain=("opencode",),
            which_fn=lambda exe: f"/usr/bin/{exe}",
            os_name="posix",
            active_host="antigravity",
        )
        self.assertEqual(reject_opencode["selected"], "antigravity-blind-subagent")
        self.assertEqual(reject_opencode["attempted"][0]["status"], "UNSUPPORTED_READ_ONLY")

        fallback = resolve_qa_runtime(
            ROOT, which_fn=lambda _exe: None, os_name="posix", active_host="antigravity"
        )
        self.assertEqual(fallback["selected"], "antigravity-blind-subagent")
        self.assertEqual(fallback["provenance"], "FRESH_CONTEXT_SAME_HOST")

        manual = resolve_qa_runtime(
            ROOT,
            which_fn=lambda _exe: None,
            os_name="posix",
            active_host="codex",
            active_host_source="LEGACY_FALLBACK_UNSPECIFIED",
        )
        self.assertEqual(manual["selected"], "manual-fresh-session-review")
        self.assertEqual(manual["provenance"], "MANUAL_FRESH_CONTEXT_REQUIRED")

        # Public starter ships neutral runtime policy (`[]` / `{}`) and supports `xhigh`.
        for alias in ("flash", "flash_lite", "pro"):
            agy = AntigravityCLIAdapter(ROOT, model=alias)
            self.assertEqual(agy.model, alias)

        astra_high = CodexCLIAdapter(ROOT, model="gpt-6.2-astra", effort="high")
        self.assertEqual(astra_high.effort, "high")

        xhigh_adapter = CodexCLIAdapter(ROOT, effort="xhigh")
        self.assertEqual(xhigh_adapter.effort, "xhigh")

        for bad_effort in ("max", "ultra"):
            with self.assertRaisesRegex(ValueError, "forbidden reasoning effort"):
                CodexCLIAdapter(ROOT, effort=bad_effort)

        # Custom `.local.json` policy adds team-specific bans cleanly without Core coupling.
        with tempfile.TemporaryDirectory(prefix=".oss-rt-policy-") as td:
            custom_root = Path(td)
            (custom_root / "config").mkdir(parents=True)
            (custom_root / "skills").mkdir(parents=True)
            shutil.copy2(ROOT / "config/runtime_profiles.json", custom_root / "config/runtime_profiles.json")
            (custom_root / "config/runtime_profiles.local.json").write_text(
                json.dumps({
                    "forbidden_opaque_aliases": ["opaque-alias-1", "tiny-alias"],
                    "model_effort_caps": {"demo-capped-model": ["minimal", "low", "medium"]},
                }),
                encoding="utf-8",
            )
            with patch.dict(os.environ, {"WORKBENCH_PORTABLE_CI": "0"}):
                for alias in ("opaque-alias-1", "tiny-alias"):
                    with self.assertRaisesRegex(ValueError, "forbidden opaque model alias"):
                        AntigravityCLIAdapter(custom_root, model=alias)
                with self.assertRaisesRegex(ValueError, "prohibits effort"):
                    CodexCLIAdapter(custom_root, model="demo-capped-model", effort="high")

        safe_env = _safe_runtime_environment()
        self.assertEqual(safe_env.get("GIT_TERMINAL_PROMPT"), "0")

    def test_doctor_emits_non_blocking_windows_max_path_warning(self):
        deep_fake = Path("C:/" + ("a/" * 65) + "agent-workbench")
        fake_lint = {"status": "PASS", "elapsed_ms": 1.0, "errors": [], "warnings": []}
        with patch("workbench_core.doctor.Path.resolve", return_value=deep_fake), \
                patch("workbench_core.doctor.detect_layout") as mock_layout, \
                patch("workbench_core.doctor.lint", return_value=fake_lint), \
                patch("workbench_core.doctor.load_runtime_profiles", return_value={"runtimes": {}}):
            mock_layout.return_value = mock_layout
            mock_layout.mode = "oss"
            mock_layout.local_catalog_dir = "skills/local_catalog"
            mock_layout.config_dir = "config"
            report = run_doctor(ROOT, which_fn=lambda _exe: None, os_name="nt")
        self.assertEqual(report["status"], "PASS")
        self.assertTrue(report["path_warnings"])
        self.assertIn("MAX_PATH", report["path_warnings"][0])

    def test_skills_sync_rejects_non_github_redirect_and_excess_depth(self):
        handler = _SafeGitHubRedirectHandler()
        req = urllib.request.Request("https://github.com/example/repo/archive/main.zip")
        with self.assertRaisesRegex(ValueError, "disallowed archive host"):
            handler.redirect_request(req, None, 302, "Found", {}, "https://127.0.0.1/evil.zip")
        with self.assertRaisesRegex(ValueError, "disallowed archive host"):
            handler.redirect_request(req, None, 302, "Found", {}, "http://github.com/downgrade.zip")

        with tempfile.TemporaryDirectory(prefix=".aw-depth-") as td:
            tmp = Path(td)
            (tmp / "src/workbench_core").mkdir(parents=True)
            (tmp / "config").mkdir(parents=True)
            (tmp / "skills").mkdir(parents=True)
            (tmp / "skills/curated_skill_sources.json").write_bytes(json_bytes({
                "schema_version": 1,
                "sources": [{
                    "id": "deep-ext",
                    "repo": "example/deep-ext",
                    "url": "https://github.com/example/deep-ext",
                    "ref": "main",
                    "license": "MIT",
                    "vendored": False,
                }],
            }))

            class _RedirectResp(io.BytesIO):
                def __init__(self, location):
                    super().__init__(b"")
                    self.status = 302
                    self.code = 302
                    self.reason = "Found"
                    self.msg = "Found"
                    from email.message import Message
                    hdr = Message()
                    hdr["Location"] = location
                    self.headers = hdr
                    self.info = lambda: hdr

            with patch.object(
                urllib.request.HTTPSHandler,
                "https_open",
                return_value=_RedirectResp("https://127.0.0.1/evil.zip"),
            ):
                with self.assertRaisesRegex(ValueError, "disallowed archive host"):
                    sync_curated_source(tmp, "deep-ext")

            class FakeResp:
                def __init__(self, payload):
                    self._payload = payload

                def __enter__(self):
                    return self

                def __exit__(self, *_args):
                    return False

                def read(self, n=-1):
                    return self._payload[:n] if n >= 0 else self._payload

            too_deep = "/".join(["d"] * (_MAX_PATH_DEPTH + 2)) + "/file.md"
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w") as zf:
                zf.writestr("deep-ext-main/" + too_deep, "x")
            with self.assertRaisesRegex(ValueError, "exceeds max path depth"):
                sync_curated_source(tmp, "deep-ext", urlopen_fn=lambda *_a, **_kw: FakeResp(buf.getvalue()))


if __name__ == "__main__":
    unittest.main()
