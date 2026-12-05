"""Read-only, zero-token diagnostics and unified fail-fast ACI verification gate."""
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request

from . import catalog
from .host import inventory, resolve_host
from .layout import detect_layout
from .linter import lint
from .paths import is_junction, resolve_library_root, strict_json_loads
from .runtimes import load_runtime_profiles, resolve_qa_runtime

_UNITTEST_SUMMARY_RE = re.compile(r"Ran\s+(\d+)\s+tests?\s+in\s+([0-9.]+s)")
_SEMVER_RE = re.compile(r"^\s*v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?(?:\+[0-9A-Za-z.-]+)?\s*$")
_GITHUB_REPO_URL_RE = re.compile(r"^https://github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+?)(?:\.git)?/?$")
_MAX_PYPROJECT_BYTES = 65536
_MAX_RELEASE_JSON_BYTES = 65536
_ALLOWED_GITHUB_API_HOSTS = frozenset({"api.github.com", "github.com"})


class _SafeGitHubApiRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urljoin(req.full_url, newurl)
        parsed = urllib.parse.urlparse(target)
        host = (parsed.hostname or "").casefold()
        if parsed.scheme != "https" or parsed.username or parsed.password or host not in _ALLOWED_GITHUB_API_HOSTS:
            raise ValueError(f"disallowed GitHub update redirect target: {parsed.scheme}://{host}")
        return super().redirect_request(req, fp, code, msg, headers, target)


def _parse_semver(raw):
    if not isinstance(raw, str):
        return None
    match = _SEMVER_RE.fullmatch(raw)
    if not match:
        return None
    if any(len(match.group(idx)) > 64 for idx in (1, 2, 3)):
        return None
    major, minor, patch = (int(match.group(idx)) for idx in (1, 2, 3))
    raw_pre = match.group(4)
    if raw_pre is None:
        return (major, minor, patch, (), f"{major}.{minor}.{patch}")
    pre_parts = []
    for part in raw_pre.split("."):
        if part.isdigit():
            if len(part) > 1 and part.startswith("0"):
                return None
            pre_parts.append((0, (len(part), part)))
        else:
            pre_parts.append((1, part))
    return (major, minor, patch, tuple(pre_parts), f"{major}.{minor}.{patch}-{raw_pre}")


def _compare_semver(lhs, rhs):
    """Compare two _parse_semver tuples following SemVer 2.0.0 precedence."""
    l_core, r_core = lhs[:3], rhs[:3]
    if l_core != r_core:
        return -1 if l_core < r_core else 1
    l_pre, r_pre = lhs[3], rhs[3]
    if not l_pre and not r_pre:
        return 0
    if not l_pre:
        return 1
    if not r_pre:
        return -1
    for lp, rp in zip(l_pre, r_pre):
        if lp != rp:
            return -1 if lp < rp else 1
    if len(l_pre) == len(r_pre):
        return 0
    return -1 if len(l_pre) < len(r_pre) else 1


def _read_local_version_and_repo(root_path):
    pyproject_path = root_path / "pyproject.toml"
    if pyproject_path.is_symlink() or is_junction(pyproject_path) or not pyproject_path.is_file():
        return None, None
    try:
        with pyproject_path.open("rb") as stream:
            raw_bytes = stream.read(_MAX_PYPROJECT_BYTES + 1)
        if len(raw_bytes) > _MAX_PYPROJECT_BYTES:
            return None, None
        data = tomllib.loads(raw_bytes.decode("utf-8-sig"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError):
        return None, None
    proj = data.get("project") if isinstance(data, dict) else None
    if not isinstance(proj, dict):
        return None, None
    version = proj.get("version") if isinstance(proj.get("version"), str) else None
    urls = proj.get("urls") if isinstance(proj.get("urls"), dict) else {}
    repo_slug = None
    for key in ("Repository", "repository", "Homepage", "homepage"):
        val = urls.get(key)
        if isinstance(val, str):
            m = _GITHUB_REPO_URL_RE.fullmatch(val.strip())
            if m:
                repo_slug = m.group(1)
                break
    return version, repo_slug


def _safe_upgrade_steps(install_mode, layout):
    cli_entry = "wb.py" if layout.mode == "oss" else "-m workbench_core"
    if install_mode == "git_clone":
        return [
            "git checkout main && git pull --ff-only origin main",
            f"python -B {cli_entry} --json doctor",
            f"python -B {cli_entry} --json verify-core --portable",
            "Review any pinned _project/pdp.json diff against presets/presets_manifest.json (2-Way Update Preview)",
        ]
    return [
        "Download the new release ZIP + .sha256 checksum and verify hash integrity before extracting",
        "Extract the new release archive into a NEW sibling directory (never overwrite your active folder in place)",
        (
            f"Copy ONLY your isolated {layout.projects_dir}/, {layout.config_dir}/*.local.json, "
            f"optional {layout.config_dir}/private_leak_rules.json, and optional {layout.local_catalog_dir}/ "
            "(merge tracked registry entries only if you used --track-registry)"
        ),
        f"Run `python -B {cli_entry} --json doctor` and `python -B {cli_entry} --json verify-core --portable`, then preview _project/pdp.json diffs",
    ]


def check_upstream_update(root_path, *, fetch_fn=None, timeout=5):
    """Opt-in read-only check for newer upstream GitHub releases without ever mutating local files."""
    layout = detect_layout(root_path)
    install_mode = "git_clone" if (root_path / ".git").exists() else "zip_extract"
    steps = _safe_upgrade_steps(install_mode, layout)
    current_version, repo_slug = _read_local_version_and_repo(root_path)
    if not current_version or not repo_slug:
        return {
            "status": "NOT_CONFIGURED",
            "current_version": current_version,
            "latest_version": None,
            "update_available": False,
            "auto_applied": False,
            "install_mode": install_mode,
            "release_url": None,
            "safe_upgrade_steps": steps,
        }

    api_url = f"https://api.github.com/repos/{repo_slug}/releases/latest"
    try:
        if fetch_fn is not None:
            payload_obj = fetch_fn(api_url, timeout=timeout)
            if isinstance(payload_obj, (bytes, bytearray)):
                if len(payload_obj) > _MAX_RELEASE_JSON_BYTES:
                    raise ValueError("release metadata exceeds byte cap")
                payload = strict_json_loads(bytes(payload_obj).decode("utf-8-sig"))
            elif isinstance(payload_obj, str):
                if len(payload_obj.encode("utf-8")) > _MAX_RELEASE_JSON_BYTES:
                    raise ValueError("release metadata exceeds byte cap")
                payload = strict_json_loads(payload_obj)
            elif isinstance(payload_obj, dict):
                payload = payload_obj
            else:
                raise ValueError("invalid fetch_fn response type")
        else:
            req = urllib.request.Request(
                api_url,
                headers={
                    "Accept": "application/vnd.github+json",
                    "User-Agent": "apwu-doctor",
                },
            )
            opener = urllib.request.build_opener(_SafeGitHubApiRedirectHandler)
            with opener.open(req, timeout=timeout) as resp:
                raw_bytes = resp.read(_MAX_RELEASE_JSON_BYTES + 1)
            if len(raw_bytes) > _MAX_RELEASE_JSON_BYTES:
                raise ValueError("release metadata exceeds byte cap")
            payload = strict_json_loads(raw_bytes.decode("utf-8-sig"))
    except urllib.error.HTTPError as exc:
        status = "NO_RELEASE_PUBLISHED" if exc.code == 404 else "OFFLINE_OR_UNREACHABLE"
        return {
            "status": status,
            "current_version": current_version,
            "latest_version": None,
            "update_available": False,
            "auto_applied": False,
            "install_mode": install_mode,
            "release_url": f"https://github.com/{repo_slug}/releases",
            "detail": f"HTTP {exc.code}",
            "safe_upgrade_steps": steps,
        }
    except (OSError, urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError, RecursionError) as exc:
        if isinstance(exc, (RecursionError, json.JSONDecodeError)):
            detail = "invalid release metadata json"
        elif isinstance(exc, ValueError):
            msg = str(exc)
            if "exceeds byte cap" in msg:
                detail = "release metadata exceeds byte cap"
            elif "disallowed GitHub update redirect" in msg:
                detail = "disallowed GitHub update redirect"
            elif "fetch_fn" in msg:
                detail = "invalid fetch_fn response type"
            else:
                detail = "invalid release metadata json"
        else:
            detail = "network timeout or transport error"
        return {
            "status": "OFFLINE_OR_UNREACHABLE",
            "current_version": current_version,
            "latest_version": None,
            "update_available": False,
            "auto_applied": False,
            "install_mode": install_mode,
            "release_url": f"https://github.com/{repo_slug}/releases",
            "detail": detail,
            "safe_upgrade_steps": steps,
        }

    tag_name = payload.get("tag_name") if isinstance(payload, dict) else None
    latest_parsed = _parse_semver(tag_name)
    current_parsed = _parse_semver(current_version)
    latest_clean = latest_parsed[4] if latest_parsed else None
    raw_html = payload.get("html_url") if isinstance(payload, dict) else None
    safe_html = (
        raw_html.strip()
        if isinstance(raw_html, str) and raw_html.strip().startswith(f"https://github.com/{repo_slug}/")
        else f"https://github.com/{repo_slug}/releases"
    )
    if latest_parsed is None or current_parsed is None:
        return {
            "status": "OFFLINE_OR_UNREACHABLE",
            "current_version": current_version,
            "latest_version": tag_name if isinstance(tag_name, str) else None,
            "update_available": False,
            "auto_applied": False,
            "install_mode": install_mode,
            "release_url": safe_html,
            "detail": "unrecognized release semver",
            "safe_upgrade_steps": steps,
        }

    has_update = _compare_semver(latest_parsed, current_parsed) > 0
    return {
        "status": "UPDATE_AVAILABLE" if has_update else "UP_TO_DATE",
        "current_version": current_version,
        "latest_version": latest_clean,
        "update_available": has_update,
        "auto_applied": False,
        "install_mode": install_mode,
        "release_url": safe_html,
        "safe_upgrade_steps": steps,
    }


def run_doctor(root, *, which_fn=None, os_name=None, portable=None, check_update=False, update_fetch_fn=None):
    """Report OS, catalog mode, local overrides, ADE CLIs, lint status, and QA fallback chain."""
    if portable is None:
        portable = os.environ.get("WORKBENCH_PORTABLE_CI") == "1"
    root_path = Path(root).resolve(strict=True)
    target_os = os_name or os.name
    finder = which_fn or shutil.which
    layout = detect_layout(root_path)

    if layout.mode == "oss":
        local_dir = root_path / layout.local_catalog_dir
        has_synced = local_dir.is_dir() and any(
            child.is_dir() and not child.name.startswith(".") for child in local_dir.iterdir()
        )
        catalog_mode = "OSS_WITH_LOCAL_CATALOG" if has_synced else "OSS_STARTER_SKILLS"
    else:
        lib_root = resolve_library_root(root_path)
        has_full_catalog = (
            (lib_root / "02_SKILL_LIBRARY/local_catalog").is_dir()
            and (lib_root / "02_SKILL_LIBRARY/source_archives").is_dir()
        )
        catalog_mode = "FULL_LOCAL_CATALOG" if has_full_catalog else "PORTABLE_NO_CATALOG"

    cfg_dir = root_path / layout.config_dir
    local_overrides = {
        name: (cfg_dir / f"{name}.local.json").is_file()
        for name in ("runtime_profiles", "cli_registry", "mcp_registry", "plugin_registry")
    }

    lint_report = lint(root_path, portable=portable)
    include_local = not portable
    profiles = load_runtime_profiles(root_path, include_local=include_local).get("runtimes", {})
    exe_key = "executable_nt" if target_os == "nt" else "executable_posix"
    ade_clis = {}
    for runtime_id, cfg in sorted(profiles.items()):
        exe = cfg.get(exe_key) or runtime_id
        resolved = finder(exe)
        ade_clis[runtime_id] = {
            "executable": exe,
            "installed": bool(resolved),
        }

    detected_host, detected_host_source = resolve_host(None)
    qa_fallback = resolve_qa_runtime(
        root_path,
        which_fn=finder,
        os_name=target_os,
        include_local=include_local,
        active_host=detected_host,
        active_host_source=detected_host_source,
    )
    path_warnings = []
    if target_os == "nt" and len(str(root_path)) > 120:
        path_warnings.append(
            f"repository path length ({len(str(root_path))}) exceeds 120 chars on Windows; "
            "clone closer to drive root to avoid MAX_PATH (260) issues"
        )
    report = {
        "status": lint_report["status"],
        "layout": layout.mode,
        "detected_host": detected_host,
        "detected_host_source": detected_host_source,
        "os_name": target_os,
        "platform": sys.platform,
        "python_version": platform.python_version(),
        "catalog_mode": catalog_mode,
        "git_repo": (root_path / ".git").exists(),
        "path_warnings": path_warnings,
        "local_overrides": local_overrides,
        "lint": {
            "status": lint_report["status"],
            "elapsed_ms": lint_report["elapsed_ms"],
            "errors": lint_report["errors"],
            "warnings": lint_report["warnings"],
        },
        "ade_clis": ade_clis,
        "qa_fallback": qa_fallback,
    }
    if check_update:
        report["update_check"] = check_upstream_update(root_path, fetch_fn=update_fetch_fn)
    return report


def _default_test_runner(root_path, *, portable=False):
    layout = detect_layout(root_path)
    env = dict(os.environ)
    env["PYTHONPATH"] = str(root_path / layout.src_dir)
    if portable:
        env["WORKBENCH_PORTABLE_CI"] = "1"
    try:
        proc = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "discover", "-s", layout.tests_dir],
            cwd=root_path,
            shell=False,
            env=env,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=180,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return {
            "status": "FAIL",
            "returncode": None,
            "tests_ran": 0,
            "elapsed": None,
            "failure_tail": "unittest timed out after 180s",
        }
    combined = f"{proc.stdout or ''}\n{proc.stderr or ''}".strip()
    summary_match = _UNITTEST_SUMMARY_RE.search(combined)
    ran = int(summary_match.group(1)) if summary_match else None
    elapsed = summary_match.group(2) if summary_match else None
    ok = proc.returncode == 0 and ran is not None and ran > 0
    if not ok and ran == 0 and proc.returncode == 0:
        tail = "unittest discovered 0 tests"
    elif not ok:
        tail = "\n".join(combined.splitlines()[-8:])
    else:
        tail = ""
    return {
        "status": "PASS" if ok else "FAIL",
        "returncode": proc.returncode,
        "tests_ran": ran,
        "elapsed": elapsed,
        "failure_tail": tail,
    }


def verify_core(root, *, portable=False, check_bridges=False, check_diff=False,
                allow_locked_job=False, skip_tests=False, test_runner=None, base_ref=None):
    """Unified fail-fast verification gate: lint -> validate (V0.1 & V0.2) -> doctor -> unittest."""
    started = time.perf_counter()
    root_path = Path(root).resolve(strict=True)
    stages = {}

    def finish(status, failed_stage=None):
        return {
            "status": status,
            "mode": "portable" if portable else "full",
            "elapsed_ms": round((time.perf_counter() - started) * 1000, 2),
            "failed_stage": failed_stage,
            "stages": stages,
        }

    lint_report = lint(
        root_path,
        check_bridges=check_bridges,
        check_diff=check_diff,
        allow_locked_job=allow_locked_job,
        portable=portable,
        base_ref=base_ref,
    )
    stages["lint"] = {
        "status": lint_report["status"],
        "elapsed_ms": lint_report["elapsed_ms"],
        "checks": {item["id"]: item["status"] for item in lint_report["checks"]},
        "skipped_checks": [item["id"] for item in lint_report["checks"] if item["status"] == "SKIP"],
        "errors": lint_report["errors"],
        "warnings": lint_report["warnings"],
    }
    if lint_report["status"] != "PASS":
        return finish("FAIL", "lint")

    try:
        layout = detect_layout(root_path)
        inventory(root_path, include_local=not portable)
        if layout.mode == "oss":
            oss_counts = catalog.validate_oss(root_path)
            stages["validate"] = {
                "status": "PASS",
                "v01_canonical": oss_counts["canonical"],
                "v02_active": oss_counts["active"],
                "v02_cold_archive": oss_counts["cold_archive"],
            }
        else:
            validator = catalog.validate_portable if portable else catalog.validate
            v1_counts = validator(root_path, catalog.REGISTRY)
            v2_counts = validator(root_path, catalog.REGISTRY_V2)
            stages["validate"] = {
                "status": "PASS",
                "v01_canonical": v1_counts["canonical"],
                "v02_active": v2_counts["active"],
                "v02_cold_archive": v2_counts["cold_archive"],
            }
    except (OSError, ValueError, KeyError) as exc:
        stages["validate"] = {"status": "FAIL", "error": str(exc)}
        return finish("FAIL", "validate")

    doc_report = run_doctor(root_path, portable=portable)
    stages["doctor"] = {
        "status": doc_report["status"],
        "catalog_mode": doc_report["catalog_mode"],
        "detected_host": doc_report["detected_host"],
        "detected_host_source": doc_report["detected_host_source"],
        "qa_selected": doc_report["qa_fallback"]["selected"],
        "qa_provenance": doc_report["qa_fallback"]["provenance"],
        "qa_evidence_status": doc_report["qa_fallback"].get("evidence_status"),
    }
    if doc_report["status"] != "PASS":
        return finish("FAIL", "doctor")

    if skip_tests:
        stages["unittest"] = {"status": "SKIP", "note": "--skip-tests passed"}
        return finish("PASS")

    runner = test_runner or _default_test_runner
    test_res = runner(root_path, portable=portable)
    stages["unittest"] = test_res
    if test_res.get("status") != "PASS":
        return finish("FAIL", "unittest")
    return finish("PASS")
