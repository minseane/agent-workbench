"""Starter verification suite for the clean OSS Agent Workbench layout."""
from dataclasses import asdict
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from workbench_core import catalog  # noqa: E402
from workbench_core.doctor import run_doctor  # noqa: E402
from workbench_core.layout import OSS_LAYOUT, detect_layout, discover_repo_root  # noqa: E402
from workbench_core.linter import lint  # noqa: E402
from workbench_core.loader import load  # noqa: E402
from workbench_core.models import Job  # noqa: E402
from workbench_core.paths import digest, json_bytes  # noqa: E402
from workbench_core.projects import ProjectFactory, ProjectManifest  # noqa: E402
from workbench_core.router import route  # noqa: E402
from workbench_core.skills_sync import list_curated_sources, sync_curated_source  # noqa: E402


class AgentWorkbenchStarterTests(unittest.TestCase):
    def test_oss_layout_doctor_and_linter_pass(self):
        self.assertEqual(detect_layout(ROOT).mode, OSS_LAYOUT.mode)
        self.assertEqual(discover_repo_root(SRC / "workbench_core/cli.py"), ROOT)
        report = lint(ROOT)
        self.assertEqual(report["status"], "PASS", report["errors"])
        doc = run_doctor(ROOT)
        self.assertEqual(doc["status"], "PASS", doc["lint"]["errors"])
        self.assertEqual(doc["layout"], "oss")
        self.assertIn(doc["catalog_mode"], {"OSS_STARTER_SKILLS", "OSS_WITH_LOCAL_CATALOG"})

    def test_oss_skill_catalog_counts_and_permissive_licenses(self):
        counts = catalog.validate_oss(ROOT)
        self.assertEqual(counts["core"], 3)
        self.assertEqual(counts["third_party"], 92)
        self.assertEqual(counts["canonical"], 95)
        self.assertEqual(counts["active"], counts["canonical"])

        root_lic = (ROOT / "LICENSE").read_text(encoding="utf-8-sig")
        self.assertIn("GNU AFFERO GENERAL PUBLIC LICENSE", root_lic)

        compact = ROOT / catalog.OSS_COMPACT_REGISTRY
        self.assertTrue(compact.is_file())
        self.assertLess(compact.stat().st_size, 48 * 1024)

        expected_packs = {
            "obra-superpowers": ("MIT", 15),
            "mattpocock-skills": ("MIT", 15),
            "everything-claude-code": ("MIT", 21),
            "context-engineering-skills": ("MIT", 11),
            "gstack": ("MIT", 5),
            "tronghieu-agent-skills": ("MIT", 4),
            "addyosmani-agent-skills": ("MIT", 4),
            "awesome-copilot": ("MIT", 2),
            "osipchuk-agent-skills": ("MIT", 2),
            "poka-yoke": ("MIT", 1),
            "anthropic-skills": ("Apache-2.0", 3),
            "openai-skills": ("Apache-2.0", 1),
            "basic-memory": ("AGPL-3.0", 7),
            "tracecat-skills": ("AGPL-3.0", 1),
        }
        tp_dir = ROOT / "skills/third-party"
        packs = [p for p in sorted(tp_dir.iterdir()) if p.is_dir()]
        self.assertEqual({p.name for p in packs}, set(expected_packs))
        for upstream in packs:
            spdx, _ = catalog.verify_upstream_license(upstream)
            self.assertEqual(spdx, expected_packs[upstream.name][0])
            skill_count = len(list(upstream.glob("*/SKILL.md")))
            self.assertEqual(skill_count, expected_packs[upstream.name][1], upstream.name)

        with tempfile.TemporaryDirectory(prefix=".aw-lic-") as td:
            tmp = Path(td)
            bsd_dir = tmp / "bsd-pack"
            bsd_dir.mkdir()
            (bsd_dir / "LICENSE").write_text(
                "Redistribution and use in source and binary forms, with or without modification.\n"
                "THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS.",
                encoding="utf-8",
            )
            self.assertEqual(catalog.verify_upstream_license(bsd_dir)[0], "BSD")

            gpl_dir = tmp / "gpl-pack"
            gpl_dir.mkdir()
            (gpl_dir / "LICENSE").write_text(
                "GNU GENERAL PUBLIC LICENSE\nVersion 3, 29 June 2007\nTERMS AND CONDITIONS", encoding="utf-8"
            )
            self.assertEqual(catalog.verify_upstream_license(gpl_dir)[0], "GPL-3.0")

            stub_mit = tmp / "stub-mit"
            stub_mit.mkdir()
            (stub_mit / "LICENSE").write_text("MIT License", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing approved OSS license"):
                catalog.verify_upstream_license(stub_mit)

            nested_conflict = tmp / "nested-conflict"
            (nested_conflict / "sub").mkdir(parents=True)
            (nested_conflict / "LICENSE").write_text(
                "MIT License\nPermission is hereby granted, free of charge.\nTHE SOFTWARE IS PROVIDED \"AS IS\".",
                encoding="utf-8",
            )
            (nested_conflict / "sub/LICENSE").write_text(
                "GNU GENERAL PUBLIC LICENSE\nVersion 3, 29 June 2007\nTERMS AND CONDITIONS",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "conflicting nested license"):
                catalog.verify_upstream_license(nested_conflict)

            bad_notice = tmp / "bad-notice"
            (bad_notice / "sub").mkdir(parents=True)
            (bad_notice / "LICENSE").write_text(
                "MIT License\nPermission is hereby granted, free of charge.\nTHE SOFTWARE IS PROVIDED \"AS IS\".",
                encoding="utf-8",
            )
            (bad_notice / "sub/NOTICE").write_text("Includes LGPL component", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "disallowed license notice"):
                catalog.verify_upstream_license(bad_notice)

            ccnc_dir = tmp / "ccnc-pack"
            ccnc_dir.mkdir()
            (ccnc_dir / "LICENSE").write_text("Creative Commons Attribution-NonCommercial 4.0 (CC-BY-NC)", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "disallowed"):
                catalog.verify_upstream_license(ccnc_dir)

            empty_dir = tmp / "no-lic-pack"
            empty_dir.mkdir()
            with self.assertRaisesRegex(ValueError, "missing LICENSE"):
                catalog.verify_upstream_license(empty_dir)

        curated = list_curated_sources(ROOT)
        self.assertEqual({row["id"] for row in curated["sources"]}, set(expected_packs))

    def test_route_and_hash_checked_load_core_and_third_party(self):
        index = json.loads((ROOT / catalog.OSS_REGISTRY).read_text(encoding="utf-8"))
        for sid, scope in (("workbench-router", "CORE"), ("systematic-debugging", "GENERAL")):
            decision = route(index, sid, host="codex", project_scope=scope)
            self.assertEqual(decision["status"], "SELECTED", sid)
            loaded = load(
                ROOT,
                decision["primary"],
                approved_roots=["skills/core", "skills/third-party", "skills/local_catalog"],
            )
            self.assertEqual(loaded["status"], "read")
            self.assertEqual(loaded["sha256"], decision["primary"]["sha256"])

        for left, right in (
            ("writing-plans", "plan-canvas"),
            ("plan-canvas", "writing-plans"),
            ("writing-plans", "to-spec"),
            ("executing-plans", "plan-orchestrate"),
            ("plan-orchestrate", "executing-plans"),
            ("implement-spec", "executing-plans"),
        ):
            conflict_decision = route(
                index,
                left,
                host="codex",
                supporting={right: "competing lane"},
            )
            conflict_reasons = {row["id"]: row["reason"] for row in conflict_decision["rejected"]}
            self.assertEqual(conflict_reasons.get(right), "SKILL_CONFLICT", (left, right))

    def test_curated_skills_sync_extracts_cleanly_and_blocks_traversal(self):
        with tempfile.TemporaryDirectory(prefix=".aw-sync-") as td:
            tmp = Path(td)
            (tmp / "src/workbench_core").mkdir(parents=True)
            (tmp / "config").mkdir(parents=True)
            (tmp / "skills").mkdir(parents=True)
            (tmp / "skills/curated_skill_sources.json").write_bytes(json_bytes({
                "schema_version": 1,
                "sources": [{
                    "id": "demo-ext",
                    "repo": "example/demo-ext",
                    "url": "https://github.com/example/demo-ext",
                    "ref": "main",
                    "license": "MIT",
                    "vendored": False,
                }],
            }))

            class FakeResp:
                def __init__(self, payload):
                    self._payload = payload

                def __enter__(self):
                    return self

                def __exit__(self, *_args):
                    return False

                def read(self, n=-1):
                    return self._payload[:n] if n >= 0 else self._payload

            good_zip = io.BytesIO()
            with zipfile.ZipFile(good_zip, "w") as zf:
                zf.writestr("demo-ext-main/skills/hello/SKILL.md", "---\nname: hello\ndescription: Hi\n---\n")
            res = sync_curated_source(tmp, "demo-ext", urlopen_fn=lambda *_a, **_kw: FakeResp(good_zip.getvalue()))
            self.assertEqual(res["status"], "SYNCED")
            self.assertTrue((tmp / "skills/local_catalog/demo-ext/LOCAL_SYNC_MANIFEST.json").is_file())

            bad_zip = io.BytesIO()
            with zipfile.ZipFile(bad_zip, "w") as zf:
                zf.writestr("demo-ext-main/../../etc/passwd", "x")
            with self.assertRaisesRegex(ValueError, "unsafe relative path"):
                sync_curated_source(tmp, "demo-ext", urlopen_fn=lambda *_a, **_kw: FakeResp(bad_zip.getvalue()))

    def test_project_factory_oss_lifecycle_in_temp_workspace(self):
        with tempfile.TemporaryDirectory(prefix=".aw-proj-") as td:
            tmp = Path(td)
            (tmp / "src/workbench_core").mkdir(parents=True)
            (tmp / "config").mkdir(parents=True)
            (tmp / "skills").mkdir(parents=True)
            (tmp / "templates").mkdir(parents=True)
            (tmp / "config/project_registry.json").write_bytes(json_bytes({"schema_version": 1, "projects": []}))
            (tmp / "templates/software-tool").mkdir(parents=True)
            (tmp / "templates/software-tool/PROJECT.json").write_bytes(
                (ROOT / "templates/software-tool/PROJECT.json").read_bytes()
            )
            factory = ProjectFactory(tmp)
            self.assertEqual(factory.projects_dir, "workspaces")
            manifest = ProjectManifest(
                project_id="demo-tool",
                project_type="software-tool",
                name="Demo Tool",
                objective="Test isolated OSS project scaffolding.",
                owner="maintainer",
                integrator="maintainer",
            )
            created = factory.create(manifest)
            self.assertEqual(created.project_id, "demo-tool")
            self.assertEqual(factory.lifecycle("demo-tool"), "ACTIVE")
            self.assertTrue((tmp / "workspaces/demo-tool/PROJECT.json").is_file())

    def test_cli_subprocess_smoke(self):
        with tempfile.TemporaryDirectory(prefix=".aw-ext-") as ext_cwd:
            proc = subprocess.run(
                [sys.executable, "-B", "-m", "workbench_core", "--json", "skills-sync", "--list"],
                cwd=ext_cwd,
                env={"PYTHONPATH": str(SRC), "PATH": ""},
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=20,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            parsed = json.loads(proc.stdout)
            self.assertEqual(parsed["status"], "OK")

            fake_pkg = Path(ext_cwd) / "workbench_core"
            fake_pkg.mkdir()
            (fake_pkg / "cli.py").write_text("def main(): raise RuntimeError('shadowed!')\n", encoding="utf-8")
            wb_proc = subprocess.run(
                [sys.executable, "-B", str(ROOT / "wb.py"), "--json", "doctor"],
                cwd=ext_cwd,
                env={**os.environ, "PYTHONPATH": ext_cwd},
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=30,
                check=False,
            )
            self.assertEqual(wb_proc.returncode, 0, wb_proc.stderr)
            doc = json.loads(wb_proc.stdout)
            self.assertEqual(doc["status"], "PASS")
            self.assertEqual(doc["layout"], "oss")

    def test_zero_private_leaks_across_repository(self):
        leak_pat = re.compile(
            "(?i)(?:"
            + "\\x6bhanhquoc" + "dz2006|"
            + "\\x41I_PROJECT_" + "WORKBENCH_CORE|"
            + "\\x4eovel_Workflow_" + "Unified|"
            + "\\x61gentic-novel-" + "translation-workbench|"
            + "[A-Za-z]:[/\\\\]\\x41I_WORK)"
        )
        home_pat = re.compile(r"(?:[A-Za-z]:[/\\]Users[/\\][^/\\\s\"'`<>]+|/(?:Users|home)/[^/\s\"'`<>]+)")
        known_bins = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2", ".pdf"}

        def real_home_hits(content):
            hits = []
            for m in home_pat.findall(content):
                seg = re.split(r"[/\\]", m)[-1].rstrip(",;:)")
                if seg == "..." or seg.startswith(("<", "$", "%")):
                    continue
                hits.append(m)
            return hits

        hits = []
        skip_prefixes = ("skills/local_catalog/", ".git/", "workspaces/")
        for path in sorted(ROOT.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(ROOT).as_posix()
            if (rel.startswith(skip_prefixes) and rel != "workspaces/.gitkeep") or "__pycache__/" in rel:
                continue
            if path.name.endswith(".local.json"):
                continue
            try:
                text = path.read_text(encoding="utf-8-sig")
            except UnicodeDecodeError:
                if path.suffix.lower() not in known_bins:
                    hits.append(f"unexpected-encoding:{rel}")
                continue
            if leak_pat.search(text) or real_home_hits(text):
                hits.append(rel)
        self.assertEqual(hits, [], f"Leaks detected: {hits}")
