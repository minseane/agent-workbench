"""Manifest validation, factory registration and branch-local paths."""
from contextlib import contextmanager
from dataclasses import asdict, dataclass, fields
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
from datetime import date, datetime, timezone

from .layout import detect_layout
from .ledger import SENSITIVE, _lock
from .paths import (
    HEX,
    JSON_MISSING,
    _known_temporary_alias,
    _safe_link_count,
    _unique_object,
    digest,
    is_junction,
    json_bytes,
    read_json,
    read_optional_json,
    relative,
    safe_path,
    stable_read,
    strict_json_loads,
)

PROJECTS = "10_PROJECTS"
FACTORY = "04_PROJECT_FACTORY"
REGISTRY = f"{FACTORY}/PROJECT_BRANCH_REGISTRY.json"
LOCAL_REGISTRY = f"{FACTORY}/PROJECT_BRANCH_REGISTRY.local.json"
PROJECT_TYPES = ("software-tool", "desktop-web-app", "automation", "research", "domain-workflow")
RESERVED_PROJECT_SLUGS = frozenset({
    "qa", "local_catalog", "config", "skills", "presets", "templates", "src", "tests", "docs",
})
_UNTOUCHED_STATE_STUB = "awaiting first task scope and stage 2 / gate 2 confirmation."
REGISTERS = ("decisions", "assumptions", "evidence", "risks", "lessons", "changes")
TEMPLATE_DIRS = ("_project/status", "_project/registers", "tasks", "state/checkpoints",
                 "state/integrations", "work/staging")
LIFECYCLE = "state/lifecycle.json"
LIFECYCLE_LOCK = "state/.lifecycle.lock"
LIFECYCLE_TRANSITIONS = {
    "ACTIVE": {"SUSPENDED", "ARCHIVED"},
    "SUSPENDED": {"ACTIVE", "ARCHIVED"},
    "ARCHIVED": set(),
}
TEMPLATE_FILES = {"README.md", "AGENTS.md", "harness_surfaces.json", "_project/state.md", *(
    f"_project/registers/{name}.md" for name in REGISTERS
)}
IDENTIFIER = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}\Z")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_TEMPLATE_TOKEN_RE = re.compile(r"\{\{(?:project_name|project_id|skills_dir|projects_dir|comm_mode)\}\}")
COMM_MODE_DEFAULT = "tech=balanced, domain=familiar"
_COMM_MODE_RE = re.compile(r"tech=(?:vibe|balanced|expert), domain=(?:newcomer|familiar|expert)\Z")


def _validate_comm_mode(value):
    if not isinstance(value, str):
        raise ValueError("comm_mode must be a string")
    normalized = value.strip()
    if normalized == "off" or _COMM_MODE_RE.fullmatch(normalized):
        return normalized
    raise ValueError(
        "invalid --comm-mode; expected 'off' or "
        "'tech=<vibe|balanced|expert>, domain=<newcomer|familiar|expert>'"
    )


def identifier(value):
    if not isinstance(value, str) or not IDENTIFIER.fullmatch(value) or SENSITIVE.search(value):
        raise ValueError("invalid identifier")
    return relative(value).as_posix()


def slug(value):
    identifier(value)
    if not SLUG.fullmatch(value):
        raise ValueError("expected a lowercase slug")
    return value


def reserved_project_slugs(layout=None):
    reserved = set(RESERVED_PROJECT_SLUGS)
    if layout is not None:
        proj_prefix = layout.projects_dir.rstrip("/") + "/"
        for candidate_dir in (layout.qa_dir, layout.qa_runs_dir):
            norm = candidate_dir.replace("\\", "/")
            if norm.startswith(proj_prefix):
                first = norm[len(proj_prefix):].split("/", 1)[0]
                if first:
                    reserved.add(first.casefold())
    return frozenset(reserved)


def validate_project_slug(value, layout=None):
    identifier(value)
    if value.casefold() in reserved_project_slugs(layout):
        raise ValueError(f"reserved project slug is not allowed: {value!r}")
    if not SLUG.fullmatch(value):
        raise ValueError("expected a lowercase slug")
    return value


def safe_text(value, *, limit=1000):
    if (not isinstance(value, str) or not value.strip() or len(value) > limit
            or any(ord(character) < 32 for character in value) or SENSITIVE.search(value)
            or re.search(r"(?i)(?:token|credential|authorization)\s*[:=]|-----BEGIN |(?:eyJ[\w-]+\.){1}[\w-]+\.[\w-]+", value)):
        raise ValueError("expected concise text without credentials")
    return value


def branch_relative(value):
    path = relative(value)
    if any("~" in part for part in path.parts):
        raise ValueError("short-name aliases are not supported")
    return path.as_posix()


def memory_pointer(value):
    if (not isinstance(value, str) or len(value) > 500 or not value.startswith(("memory://", "basic-memory://"))
            or any(ord(character) < 32 for character in value) or SENSITIVE.search(value)
            or re.search(r"(?i)(?:token|credential|authorization)\s*[:=]|[?#]", value)):
        raise ValueError("expected a safe Basic Memory reference URI")
    if not re.fullmatch(r"(?:memory|basic-memory)://[A-Za-z0-9._-]+(?:/[A-Za-z0-9._/-]+)*", value):
        raise ValueError("invalid Basic Memory reference URI")
    return value


def evidence_path(path):
    path = branch_relative(path)
    if (SENSITIVE.search(path) or re.search(
        r"(?i)(?:^|/)(?:\.(?:env|git|codex|aws)|auth|credentials?|tokens?|passwords?|passwd|secrets?(?:\.json)?|id_rsa)(?:[./]|$)|\.(?:pem|key)$",
        path,
    )):
        raise ValueError("evidence path may contain credentials")
    return path


def confined(root, path):
    """Reject links, Windows reparse points, non-regular files, and unrecognized hard-link aliases."""
    path = branch_relative(path)
    return safe_path(root, path)


def read_data(path):
    target = Path(path)
    return read_json(target.parent, target.name)


def _file_stamp(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def file_hash(path):
    target = Path(path)
    try:
        before_lstat = target.lstat()
    except FileNotFoundError as exc:
        raise ValueError("evidence must refer to a regular file") from exc
    if (stat.S_ISLNK(before_lstat.st_mode)
            or getattr(before_lstat, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or not stat.S_ISREG(before_lstat.st_mode)):
        raise ValueError("evidence must refer to a regular file")
    flags = (
        os.O_RDONLY
        | getattr(os, "O_BINARY", 0)
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_NONBLOCK", 0)
    )
    fd = os.open(target, flags)
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("evidence must refer to a regular file")
        if not os.path.samestat(before_lstat, before):
            raise ValueError("file drift while hashing evidence")
        with os.fdopen(fd, "rb") as stream:
            fd = None
            checksum = hashlib.file_digest(stream, "sha256").hexdigest()
            after = os.fstat(stream.fileno())
            if _file_stamp(before) != _file_stamp(after):
                raise ValueError("file drift while hashing evidence")
    finally:
        if fd is not None:
            os.close(fd)
    named = target.lstat()
    if not _safe_link_count(target, after) or not _safe_link_count(target, named):
        raise ValueError("evidence must not have an unrecognized hard-link alias")
    descriptor_stamp = _file_stamp(after)
    path_stamp = _file_stamp(named)
    # Windows uses different ctime semantics for descriptor and path metadata.
    if os.name == "nt":
        descriptor_stamp, path_stamp = descriptor_stamp[:-1], path_stamp[:-1]
    if (descriptor_stamp != path_stamp or not stat.S_ISREG(named.st_mode)
            or not _safe_link_count(target, named)
            or getattr(named, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError("file drift while hashing evidence")
    return checksum


_LOCK_SEAL = object()


@dataclass
class WorkspaceLockToken:
    root: Path
    rel: str
    owner_pid: int
    active: bool
    _seal: object


def _expected_write_locks(rel, *, new, root=None):
    layout = detect_layout(root) if root is not None else None
    reg_path = layout.branch_registry_path if layout is not None else REGISTRY
    local_reg_path = layout.local_branch_registry_path if layout is not None else LOCAL_REGISTRY
    reg_lock = layout.registry_lock_path if layout is not None else f"{FACTORY}/.project-registry.lock"
    proj_dir = layout.projects_dir if layout is not None else PROJECTS
    target = branch_relative(rel)
    if target in {reg_path, local_reg_path}:
        return {reg_lock}
    parts = target.split("/")
    if len(parts) < 3 or parts[0] != proj_dir:
        return set()
    branch = f"{proj_dir}/{parts[1]}"
    tail = "/".join(parts[2:])
    if tail == LIFECYCLE:
        expected = {f"{branch}/{LIFECYCLE_LOCK}"}
        if new:
            expected.add(reg_lock)
        return expected
    if tail == "tasks/WORK.json" or tail.startswith("state/integrations/"):
        return {f"{branch}/state/.work.lock"}
    if tail == "_project/plan_lock.json":
        return {f"{branch}/state/.plan-lock.lock"}
    if tail.startswith("state/checkpoints/"):
        components = tail.split("/")
        if len(components) >= 4:
            return {f"{branch}/state/.checkpoint.lock"}
    return set()


def _no_authorization_required(path):
    """Library callers own their workspace authorization."""


@contextmanager
def workspace_lock(root, rel, authorize=_no_authorization_required):
    root_path = Path(root).resolve(strict=True)
    lock_rel = branch_relative(rel)
    authorize(lock_rel)
    with confined(root_path, lock_rel).open("a+b", buffering=0) as stream, _lock(stream):
        if not os.path.samestat(os.fstat(stream.fileno()), confined(root_path, lock_rel).lstat()):
            raise ValueError("workspace lock changed")
        token = WorkspaceLockToken(root_path, lock_rel, os.getpid(), True, _LOCK_SEAL)
        try:
            yield token
        finally:
            token.active = False


def write_data(root, rel, value, authorize=_no_authorization_required, *, lock_token=None, new=False):
    """Publish one JSON document while holding its exact matching workspace lock."""
    root_path = Path(root).resolve(strict=True)
    if (not isinstance(lock_token, WorkspaceLockToken) or lock_token._seal is not _LOCK_SEAL
            or not lock_token.active or lock_token.owner_pid != os.getpid()
            or lock_token.root != root_path
            or lock_token.rel not in _expected_write_locks(rel, new=new, root=root_path)):
        raise ValueError("write_data requires an active matching workspace_lock token")
    temporary = rel + ".tmp"
    for path in (rel, temporary):
        authorize(path)
    destination = confined(root, rel)
    staged_path = safe_path(root, temporary)
    try:
        stale = staged_path.lstat()
    except FileNotFoundError:
        stale = None
    if stale is not None:
        if (not stat.S_ISREG(stale.st_mode)
                or getattr(stale, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError("unsafe abandoned temporary file")
        # A previous process may have stopped before publication, or just after
        # a no-overwrite hard-link. Removing only this reserved temp name is safe.
        staged_path.unlink()
    staged = confined(root, temporary)
    if new and destination.exists():
        raise ValueError("destination already exists")
    data = json_bytes(value)
    with staged.open("xb") as stream:
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            staged.unlink()
            raise
    try:
        if not new:
            os.replace(staged, destination)
        elif os.name == "nt":
            os.rename(staged, destination)
        else:
            os.link(staged, destination)
            staged.unlink()
    except BaseException:
        staged.unlink(missing_ok=True)
        raise


def record_hash(value):
    return digest(json_bytes(value))


@dataclass(frozen=True)
class ProjectManifest:
    project_id: str
    project_type: str
    name: str
    objective: str
    owner: str
    schema_version: int = 1
    parent_workbench_id: str = "PROJECT-WORKBENCH"
    integrator: str | None = None
    memory_ref: str | None = None

    def __post_init__(self):
        validate_project_slug(self.project_id)
        identifier(self.owner)
        if self.integrator is None:
            object.__setattr__(self, "integrator", self.owner)
        identifier(self.integrator)
        if self.parent_workbench_id != "PROJECT-WORKBENCH":
            raise ValueError("project branch must belong to the canonical Project Workbench parent")
        if self.memory_ref is not None:
            memory_pointer(self.memory_ref)
        safe_text(self.name, limit=120)
        safe_text(self.objective)
        if self.project_type not in PROJECT_TYPES:
            raise ValueError("unknown project template")
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise ValueError("unsupported project manifest schema")

    @property
    def branch_id(self):
        return self.project_id

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict) or set(data) != {field.name for field in fields(cls)}:
            raise ValueError("project manifest fields differ from schema")
        return cls(**data)


def _lookup_unique_pdp_entry(presets, pdp_id):
    matches = [item for item in presets if isinstance(item, dict) and item.get("pdp_id") == pdp_id]
    if len(matches) > 1:
        raise ValueError(f"duplicate PDP preset entry in presets_manifest.json: {pdp_id}")
    return matches[0] if matches else None


def _load_pdp_pin(root, layout, pdp_id, expected_project_type, *, authorize_read=None):
    """Validate presets_manifest.json + target deep PDP SHA-256 and build _project/pdp.json."""
    clean_id = slug(pdp_id)
    manifest_rel = f"{layout.presets_dir}/presets_manifest.json"
    if authorize_read is not None:
        authorize_read(manifest_rel)
    data = read_json(root, manifest_rel)
    if (not isinstance(data, dict) or type(data.get("schema_version")) is not int
            or data["schema_version"] != 1 or not isinstance(data.get("presets"), list)):
        raise ValueError("invalid presets_manifest.json")
    entry = _lookup_unique_pdp_entry(data["presets"], clean_id)
    if entry is None:
        raise ValueError(f"unknown PDP preset: {clean_id}")
    if entry.get("tier") != "DEEP":
        raise ValueError(f"PDP preset '{clean_id}' is THIN_INDEX and has no deep PDP file to pin")
    if entry.get("base_project_type") != expected_project_type:
        raise ValueError(
            f"PDP preset '{clean_id}' targets '{entry.get('base_project_type')}', not '{expected_project_type}'"
        )
    version = entry.get("version")
    raw_path = entry.get("path")
    sha256 = entry.get("sha256")
    if not isinstance(version, str) or not version.strip():
        raise ValueError("invalid PDP preset version in presets_manifest.json")
    if not isinstance(raw_path, str) or not isinstance(sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", sha256):
        raise ValueError("invalid PDP preset path or sha256 in presets_manifest.json")
    rel_path = branch_relative(raw_path)
    if not rel_path.startswith("presets/"):
        raise ValueError("PDP preset path must reside directly inside presets/")
    rel_name = rel_path.removeprefix("presets/")
    if not rel_name or "/" in rel_name:
        raise ValueError("PDP preset path must reference a single file directly inside presets/")
    pdp_rel = f"{layout.presets_dir}/{rel_name}"
    if authorize_read is not None:
        authorize_read(pdp_rel)
    try:
        stable_read(root, pdp_rel, sha256)
    except ValueError as exc:
        if "hash mismatch" in str(exc):
            raise ValueError(f"PDP preset SHA-256 mismatch for '{clean_id}'") from exc
        raise
    return {
        "schema_version": 1,
        "pdp_id": clean_id,
        "pdp_version": version,
        "pdp_sha256": sha256,
        "base_project_type": expected_project_type,
        "local_overlay_paths": ["AGENTS.md", "_project/registers/decisions.md"],
        "last_reviewed_at": datetime.now(timezone.utc).date().isoformat(),
    }


VALID_CRITIC_PROVENANCES = frozenset({
    "CROSS_MODEL",
    "FRESH_CONTEXT_SAME_HOST",
})


def _initial_onboarding_recon_markdown(manifest: "ProjectManifest") -> str:
    return (
        f"# Onboarding Recon — {manifest.name}\n\n"
        "## 1. Approved Scope (`A–D`) & Next Stage\n"
        f"- **Project ID:** `{manifest.project_id}` (`{manifest.project_type}`)\n"
        f"- **Objective:** {manifest.objective}\n"
        f"- **Owner / Integrator:** `{manifest.owner}` / `{manifest.integrator}`\n"
        "- **Data-Egress Grants:** `NONE_APPROVED_BY_DEFAULT` (explicit Group `D` consent required for cloud tools/Web-AI).\n\n"
        "## 2. Verified Findings & Authoritative Baseline\n"
        "- Initialized during Stage 2 bootstrap; record verified files, commits, and authoritative sources during Stage 2/W1.\n\n"
        "## 3. Available Tooling Matrix (`DOCUMENTED_FIT | INSTALLED_LOCALLY | SMOKE_TESTED`)\n"
        "- Record detected ADE host, subagents/CLIs, optional Big-3 Web-AI availability, `nlm`, and Non-ADE domain utilities.\n\n"
        "## 4. Unresolved Facts, Assumptions & Unread Boundaries\n"
        "- Track open factual intake questions (`OPEN`) and exact unread file/range boundaries.\n\n"
        "## 5. Layer-2 Artifact Contract\n"
        "- Map planned Layer-2 workspace artifacts (`path | purpose | owner | stage | surface | acceptance`).\n\n"
        "## 6. Prioritized Probes, Cutoff Schedule & `W1` Handoff\n"
        "- Record preliminary 5-Axis Size band, priority `Feasibility Probe` items, and `W1` starting handoff.\n"
    )


def _atomic_replace_bytes(target_path: Path, data: bytes):
    tmp_path = target_path.with_name(target_path.name + ".tmp")
    if tmp_path.exists() or tmp_path.is_symlink():
        info = tmp_path.lstat()
        if (not stat.S_ISREG(info.st_mode)
                or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError(f"unsafe temporary file: {tmp_path.name}")
        tmp_path.unlink()
    with tmp_path.open("xb") as stream:
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            stream.close()
            tmp_path.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp_path, target_path)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def bootstrap_job_contract(layout, manifest: "ProjectManifest", job_rel: str, *, pdp_id=None):
    """Build the initial branch-scoped JOB contract created after Gate 1 approval."""
    branch_dir = f"{layout.projects_dir}/{manifest.project_id}"
    qa_branch_dir = f"{layout.qa_runs_dir}/{manifest.project_id}"
    allowed_reads = [
        job_rel,
        layout.branch_registry_path,
        layout.local_branch_registry_path,
        branch_dir,
        f"{branch_dir}/research",
        layout.skills_dir,
        f"{layout.templates_dir}/{manifest.project_type}/PROJECT.json",
        f"{qa_branch_dir}/stage3",
    ]
    if pdp_id is not None:
        allowed_reads.append(layout.presets_dir)
    return {
        "job_id": f"BOOTSTRAP-{manifest.project_id}",
        "objective": manifest.objective,
        "intent": "ONBOARDING_BOOTSTRAP",
        "project": manifest.project_id,
        "scope": "onboarding-stage-2",
        "inputs": [],
        "allowed_reads": allowed_reads,
        "allowed_writes": [
            f"{branch_dir}/_project",
            f"{branch_dir}/research",
            f"{branch_dir}/tasks",
            f"{branch_dir}/state",
            f"{qa_branch_dir}/stage3",
        ],
        "forbidden_side_effects": [
            "remote_git_push",
            "plugin_or_mcp_install",
            "credential_or_auth_change",
            "production_data_delete_or_merge",
            "external_data_egress",
        ],
        "risk": "low",
        "constraints": [
            "Respect 4-Surface boundaries and branch-only scope.",
            "Stop at Gate 2 for user review before launching product BUILD.",
        ],
        "outputs": [],
        "acceptance_criteria": [
            "Project manifest and lifecycle chain validate cleanly.",
            "Generated branch docs and registers resolve without drift.",
            "Core or starter verify-core gate passes.",
        ],
        "required_capabilities": [],
        "approval_gates": {
            "gate1_bootstrap": "APPROVED",
            "gate2_ready": "PENDING",
        },
        "integrator": manifest.integrator,
    }


class ProjectFactory:
    """Registry-backed project branches beneath one trusted Workbench root."""

    def __init__(self, root, *, include_local=True, authorize_read=None):
        self.root = Path(root).resolve(strict=True)
        if not self.root.is_dir():
            raise ValueError("Workbench root must be a directory")
        self.include_local = include_local
        self.authorize_read = authorize_read
        self.layout = detect_layout(self.root)
        self.projects_dir = self.layout.projects_dir
        self.templates_dir = self.layout.templates_dir
        self.registry_path = self.layout.branch_registry_path
        self.local_registry_path = self.layout.local_branch_registry_path
        self.registry_lock_path = self.layout.registry_lock_path

    def _read_registry_file(self, rel_path, *, authorize_read=None):
        reader = authorize_read or self.authorize_read
        target = confined(self.root, rel_path)
        try:
            target.lstat()
        except FileNotFoundError:
            return {}
        if reader is not None:
            reader(rel_path)
        data = read_optional_json(self.root, rel_path)
        if data is JSON_MISSING:
            return {}
        if (not isinstance(data, dict) or set(data) != {"schema_version", "projects"}
                or type(data["schema_version"]) is not int or data["schema_version"] != 1
                or not isinstance(data["projects"], list)):
            raise ValueError(f"invalid branch registry: {rel_path}")
        projects = {}
        for entry in data["projects"]:
            manifest = ProjectManifest.from_dict(entry)
            if manifest.project_id in projects:
                raise ValueError(f"duplicate project in branch registry: {rel_path}")
            projects[manifest.project_id] = manifest
        return projects

    def _registry(self, *, include_local=None, authorize_read=None):
        use_local = self.include_local if include_local is None else include_local
        tracked = self._read_registry_file(self.registry_path, authorize_read=authorize_read)
        if not use_local:
            return tracked
        local = self._read_registry_file(self.local_registry_path, authorize_read=authorize_read)
        overlap = sorted(set(tracked) & set(local))
        if overlap:
            raise ValueError(
                f"duplicate project across tracked and local branch registries: {', '.join(overlap)}"
            )
        return {**tracked, **local}

    def list(self, *, include_local=None):
        return sorted(self._registry(include_local=include_local).values(), key=lambda item: item.project_id)

    def validate(self, project_id, *, include_local=None):
        slug(project_id)
        expected = self._registry(include_local=include_local).get(project_id)
        if expected is None:
            raise ValueError("project is not registered")
        manifest_rel = f"{self.projects_dir}/{project_id}/PROJECT.json"
        actual = ProjectManifest.from_dict(read_json(self.root, manifest_rel))
        if actual != expected:
            raise ValueError("manifest differs from the registry")
        return actual

    def check_pdp(self, project_id, *, authorize_read=None, include_local=None):
        """Read-only check of optional _project/pdp.json against presets_manifest.json and preset SHA."""
        manifest = self.validate(project_id, include_local=include_local)
        pdp_rel = f"{self.projects_dir}/{project_id}/_project/pdp.json"
        pdp_path = confined(self.root, pdp_rel)
        if not pdp_path.exists():
            return {
                "status": "NOT_PINNED",
                "pdp_id": None,
                "pdp_version": None,
                "pdp_sha256": None,
                "local_overlay_paths": [],
            }
        if authorize_read is not None:
            authorize_read(pdp_rel)
        pdp_bytes, _ = stable_read(self.root, pdp_rel)
        try:
            pdp_data = strict_json_loads(pdp_bytes.decode("utf-8-sig"))
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
            raise ValueError(f"invalid _project/pdp.json: {exc}") from exc
        expected_keys = {
            "schema_version", "pdp_id", "pdp_version", "pdp_sha256",
            "base_project_type", "local_overlay_paths", "last_reviewed_at",
        }
        if (not isinstance(pdp_data, dict) or set(pdp_data) != expected_keys
                or type(pdp_data["schema_version"]) is not int or pdp_data["schema_version"] != 1):
            raise ValueError("invalid _project/pdp.json schema")
        pdp_id = slug(pdp_data["pdp_id"])
        pdp_version = pdp_data["pdp_version"]
        pdp_sha256 = pdp_data["pdp_sha256"]
        if not isinstance(pdp_version, str) or not pdp_version.strip():
            raise ValueError("invalid pdp_version in _project/pdp.json")
        if not isinstance(pdp_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", pdp_sha256):
            raise ValueError("invalid pdp_sha256 in _project/pdp.json")
        if pdp_data["base_project_type"] != manifest.project_type:
            raise ValueError(
                f"PDP pin base_project_type {pdp_data['base_project_type']!r} "
                f"does not match project_type {manifest.project_type!r}"
            )
        overlays = pdp_data["local_overlay_paths"]
        if not isinstance(overlays, list) or not all(isinstance(item, str) and item.strip() for item in overlays):
            raise ValueError("invalid local_overlay_paths in _project/pdp.json")
        normalized_overlays = [branch_relative(item) for item in overlays]
        for overlay_rel in normalized_overlays:
            confined(self.root, f"{self.projects_dir}/{project_id}/{overlay_rel}")
        reviewed = pdp_data["last_reviewed_at"]
        if not isinstance(reviewed, str) or not reviewed.strip():
            raise ValueError("invalid last_reviewed_at in _project/pdp.json")
        try:
            date.fromisoformat(reviewed) if "T" not in reviewed else datetime.fromisoformat(reviewed)
        except ValueError as exc:
            raise ValueError("invalid last_reviewed_at ISO date in _project/pdp.json") from exc

        manifest_rel = f"{self.layout.presets_dir}/presets_manifest.json"
        if authorize_read is not None:
            authorize_read(manifest_rel)
        manifest_bytes, _ = stable_read(self.root, manifest_rel)
        upstream = strict_json_loads(manifest_bytes.decode("utf-8-sig"))
        if (not isinstance(upstream, dict) or type(upstream.get("schema_version")) is not int
                or upstream["schema_version"] != 1 or not isinstance(upstream.get("presets"), list)):
            raise ValueError("invalid presets_manifest.json")
        entry = _lookup_unique_pdp_entry(upstream["presets"], pdp_id)
        if entry is None:
            raise ValueError(f"unknown pinned PDP preset: {pdp_id}")
        if entry.get("tier") != "DEEP":
            raise ValueError(f"pinned PDP preset '{pdp_id}' is not a DEEP preset")
        if entry.get("base_project_type") != manifest.project_type:
            raise ValueError(
                f"upstream PDP preset '{pdp_id}' targets '{entry.get('base_project_type')}', "
                f"not '{manifest.project_type}'"
            )
        raw_path = entry.get("path")
        up_version = entry.get("version")
        up_sha = entry.get("sha256")
        if (not isinstance(raw_path, str) or not isinstance(up_version, str) or not up_version.strip()
                or not isinstance(up_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", up_sha)):
            raise ValueError("invalid upstream preset entry in presets_manifest.json")
        rel_path = branch_relative(raw_path)
        if not rel_path.startswith("presets/"):
            raise ValueError("PDP preset path must reside directly inside presets/")
        rel_name = rel_path.removeprefix("presets/")
        if not rel_name or "/" in rel_name:
            raise ValueError("PDP preset path must reference a single file directly inside presets/")
        pdp_preset_rel = f"{self.layout.presets_dir}/{rel_name}"
        if authorize_read is not None:
            authorize_read(pdp_preset_rel)
        try:
            stable_read(self.root, pdp_preset_rel, up_sha)
        except ValueError as exc:
            if "hash mismatch" in str(exc):
                raise ValueError(
                    f"PRESET_SHA_MISMATCH: upstream preset '{pdp_preset_rel}' differs from presets_manifest.json"
                ) from exc
            raise
        if pdp_sha256 != up_sha or pdp_version != up_version:
            raise ValueError(
                f"STALE_UPSTREAM_PIN: branch PDP '{pdp_id}' ({pdp_version}, {pdp_sha256[:12]}) "
                f"differs from upstream ({up_version}, {up_sha[:12]}); review diff and update pin explicitly "
                "without modifying local_overlay_paths"
            )
        return {
            "status": "VERIFIED",
            "pdp_id": pdp_id,
            "pdp_version": pdp_version,
            "pdp_sha256": pdp_sha256,
            "preset_path": pdp_preset_rel,
            "local_overlay_paths": normalized_overlays,
        }

    def _validate_ready_state_text(self, project_id, manifest, state_rel, state_text, *, authorize_read=None):
        if not state_text.strip():
            raise ValueError(f"READY check failed: {state_rel} is empty")
        if _TEMPLATE_TOKEN_RE.search(state_text) or "[[FILL:" in state_text:
            raise ValueError(f"READY check failed: {state_rel} contains unresolved template placeholders")
        boilerplate_lines = {_UNTOUCHED_STATE_STUB}
        tpl_rel = f"{self.templates_dir}/{manifest.project_type}/PROJECT.json"
        if authorize_read is not None:
            authorize_read(tpl_rel)
        try:
            tpl = self._template(manifest.project_type)
        except FileNotFoundError:
            tpl = None
        if tpl is not None:
            tpl_state = tpl["files"].get("_project/state.md", "")
            comm_modes_to_check = {COMM_MODE_DEFAULT}
            for ln in state_text.splitlines():
                if ln.lstrip().casefold().startswith("communication mode:"):
                    val = ln.split(":", 1)[1].strip()
                    if val:
                        comm_modes_to_check.add(val)
            for cm in comm_modes_to_check:
                replacements = {
                    "{{project_name}}": manifest.name,
                    "{{project_id}}": manifest.project_id,
                    "{{skills_dir}}": self.layout.skills_dir,
                    "{{projects_dir}}": self.layout.projects_dir,
                    "{{comm_mode}}": cm,
                }
                rendered_tpl = _TEMPLATE_TOKEN_RE.sub(lambda match: replacements[match.group(0)], tpl_state)
                for tpl_line in rendered_tpl.splitlines():
                    stripped = tpl_line.strip()
                    if (stripped
                            and not stripped.startswith("#")
                            and not stripped.casefold().startswith("communication mode:")):
                        boilerplate_lines.add(stripped.casefold())
        non_header_lines = [
            line.strip()
            for line in state_text.splitlines()
            if line.strip()
            and not line.lstrip().startswith("#")
            and not line.lstrip().casefold().startswith("communication mode:")
        ]
        substantive_lines = [
            line for line in non_header_lines
            if line.casefold() not in boilerplate_lines
        ]
        if not substantive_lines:
            if any(line.casefold() in boilerplate_lines for line in non_header_lines):
                raise ValueError(
                    f"READY check failed: {state_rel} still contains the untouched initial template stub"
                )
            raise ValueError(
                f"READY check failed: {state_rel} lacks substantive project state beyond template headers"
            )

    def check_ready(self, project_id, contract, *, authorize_read=None, include_local=None):
        """Verify Stage 3 READY contract: valid PDP pin, approved gate2_ready, and updated _project/state.md."""
        pdp_result = self.check_pdp(project_id, authorize_read=authorize_read, include_local=include_local)
        gate2 = contract.approval_gates.get("gate2_ready")
        if gate2 != "APPROVED":
            raise ValueError(
                f"READY check failed: JOB approval_gates.gate2_ready is {gate2!r}, expected 'APPROVED'"
            )
        state_rel = f"{self.projects_dir}/{project_id}/_project/state.md"
        if authorize_read is not None:
            authorize_read(state_rel)
        state_bytes, _ = stable_read(self.root, state_rel)
        state_text = state_bytes.decode("utf-8-sig")
        manifest = self.validate(project_id, include_local=include_local)
        self._validate_ready_state_text(
            project_id, manifest, state_rel, state_text, authorize_read=authorize_read
        )
        recon_rel = f"{self.projects_dir}/{project_id}/research/00_onboarding_recon.md"
        recon_path = confined(self.root, recon_rel)
        if recon_path.exists():
            if authorize_read is not None:
                authorize_read(recon_rel)
            recon_bytes, _ = stable_read(self.root, recon_rel)
            recon_text = recon_bytes.decode("utf-8-sig")
            if not recon_text.strip() or _TEMPLATE_TOKEN_RE.search(recon_text) or "[[FILL:" in recon_text:
                raise ValueError(f"READY check failed: {recon_rel} is empty or contains unresolved placeholders")
        return pdp_result, {
            "status": "READY",
            "gate2_ready": gate2,
            "state_file": state_rel,
            "state_updated": True,
        }

    def mark_ready(
        self,
        project_id,
        job_rel,
        *,
        approve_gate2=False,
        summary=None,
        limitations=None,
        receipt_rel=None,
        authorize_read=None,
        include_local=None,
    ):
        """Atomically approve Gate 2, update state/JOB if needed, verify ready, create checkpoint, and write Stage 3 receipt."""
        from .checkpoints import CheckpointStore, LOCK as CHECKPOINT_LOCK
        from .models import Job

        if approve_gate2 is not True:
            raise ValueError("project ready requires explicit --approve-gate2 confirmation")
        slug(project_id)
        if summary is not None:
            safe_text(summary, limit=1000)
        if limitations is not None:
            safe_text(limitations, limit=1000)

        norm_job_rel = branch_relative(job_rel)
        prefix = f"{self.projects_dir}/{project_id}"
        qa_stage3_prefix = f"{self.layout.qa_runs_dir}/{project_id}/stage3"
        target_receipt_rel = (
            branch_relative(receipt_rel)
            if receipt_rel is not None
            else f"{qa_stage3_prefix}/READY_RECEIPT_{project_id}.json"
        )
        if (
            target_receipt_rel == qa_stage3_prefix
            or not target_receipt_rel.startswith(qa_stage3_prefix + "/")
            or not target_receipt_rel.endswith(".json")
        ):
            raise ValueError(f"Stage 3 receipt must be a .json file under {qa_stage3_prefix}")

        state_rel = f"{prefix}/_project/state.md"
        recon_rel = f"{prefix}/research/00_onboarding_recon.md"
        pdp_rel = f"{prefix}/_project/pdp.json"
        ready_lock_rel = f"{prefix}/state/.ready.lock"
        orig_job_bytes, _ = stable_read(self.root, norm_job_rel)
        job_obj = strict_json_loads(orig_job_bytes.decode("utf-8-sig"))
        orig_contract = Job.from_dict(job_obj)
        lock_gate = (
            "gate1_bootstrap"
            if orig_contract.approval_gates.get("gate1_bootstrap") == "APPROVED"
            else "gate2_ready"
        )
        if not orig_contract.allows(ready_lock_rel, write=True, gate=lock_gate):
            raise ValueError(f"JOB does not allow acquiring readiness lock at {ready_lock_rel}")
        confined(self.root, f"{prefix}/state").mkdir(parents=True, exist_ok=True)

        with workspace_lock(self.root, ready_lock_rel):
            manifest = self.ensure_active(project_id)
            if authorize_read is not None:
                authorize_read(state_rel)
            orig_job_bytes, _ = stable_read(self.root, norm_job_rel)
            job_obj = strict_json_loads(orig_job_bytes.decode("utf-8-sig"))
            orig_contract = Job.from_dict(job_obj)
            if not orig_contract.allows(norm_job_rel):
                raise ValueError("JOB must allow reading its own contract")
            if orig_contract.project != project_id:
                raise ValueError("JOB project does not match the branch")
            if orig_contract.integrator != manifest.integrator:
                raise ValueError("JOB integrator does not match the branch integrator")
            if "gate2_ready" not in orig_contract.approval_gates:
                raise ValueError("JOB approval_gates must declare 'gate2_ready'")
            if (
                "gate1_bootstrap" in orig_contract.approval_gates
                and orig_contract.approval_gates.get("gate1_bootstrap") != "APPROVED"
            ):
                raise ValueError("JOB gate1_bootstrap must be APPROVED before Gate 2 ready")
            expected_bootstrap_rel = f"{self.layout.qa_runs_dir}/{project_id}/JOB_BOOTSTRAP_{project_id}.json"
            if (
                orig_contract.approval_gates.get("gate2_ready") != "APPROVED"
                and norm_job_rel.casefold() != expected_bootstrap_rel.casefold()
                and not orig_contract.allows(norm_job_rel, write=True, gate=lock_gate)
            ):
                raise ValueError(f"JOB does not allow updating gate2_ready in {norm_job_rel}")

            updated_job_obj = json.loads(json.dumps(job_obj))
            updated_job_obj["approval_gates"]["gate2_ready"] = "APPROVED"
            candidate_contract = Job.from_dict(updated_job_obj)
            if not candidate_contract.allows(target_receipt_rel, write=True, gate="gate2_ready") or not candidate_contract.allows(target_receipt_rel):
                raise ValueError(f"JOB does not allow Stage 3 receipt write at {target_receipt_rel}")
            if not candidate_contract.allows(state_rel):
                raise ValueError(f"JOB does not allow reading {state_rel}")

            state_target = confined(self.root, state_rel)
            job_target = confined(self.root, norm_job_rel)
            receipt_target = confined(self.root, target_receipt_rel)
            if receipt_target.exists():
                can_reconcile = False
                if orig_contract.approval_gates.get("gate2_ready") != "APPROVED":
                    try:
                        rcpt_obj = strict_json_loads(stable_read(self.root, target_receipt_rel)[0].decode("utf-8-sig"))
                        rcpt_payload = {k: v for k, v in rcpt_obj.items() if k != "hash"} if isinstance(rcpt_obj, dict) else {}
                        cp_id = rcpt_obj.get("checkpoint_id") if isinstance(rcpt_obj, dict) else None
                        if (isinstance(rcpt_obj, dict)
                                and rcpt_obj.get("hash") == record_hash(rcpt_payload)
                                and rcpt_obj.get("project_id") == project_id
                                and rcpt_obj.get("job_id") == orig_contract.job_id
                                and rcpt_obj.get("gate2_ready") == "APPROVED"
                                and isinstance(rcpt_obj.get("status"), str)
                                and isinstance(rcpt_obj.get("pdp_check"), dict)
                                and isinstance(rcpt_obj.get("ready_check"), dict)
                                and isinstance(cp_id, str)):
                            reconcile_result = {
                                "status": rcpt_obj["status"],
                                "project_id": project_id,
                                "job": norm_job_rel,
                                "gate2_ready": "APPROVED",
                                "pdp_check": rcpt_obj["pdp_check"],
                                "ready_check": rcpt_obj["ready_check"],
                                "checkpoint_id": cp_id,
                                "receipt": target_receipt_rel,
                                "limitations": rcpt_obj.get("limitations"),
                            }
                            CheckpointStore(
                                self,
                                project_id,
                                authorize_read=lambda p: None if candidate_contract.allows(p) else (_ for _ in ()).throw(
                                    ValueError(f"JOB does not allow checkpoint read: {p}")
                                ),
                            ).resume(orig_contract.scope, cp_id)
                            can_reconcile = True
                    except (OSError, ValueError, UnicodeDecodeError):
                        can_reconcile = False
                if can_reconcile:
                    _atomic_replace_bytes(job_target, json_bytes(updated_job_obj))
                    return reconcile_result
                raise ValueError(f"Stage 3 receipt already exists: {target_receipt_rel}")

            ready_status = "READY_WITH_LIMITATIONS" if limitations else "READY"
            orig_state_bytes, _ = stable_read(self.root, state_rel)
            orig_state_text = orig_state_bytes.decode("utf-8-sig")
            if summary is not None:
                state_gate = (
                    "gate1_bootstrap"
                    if candidate_contract.approval_gates.get("gate1_bootstrap") == "APPROVED"
                    else "gate2_ready"
                )
                if not candidate_contract.allows(state_rel, write=True, gate=state_gate):
                    raise ValueError(f"JOB does not allow updating {state_rel}")
                sep = "" if orig_state_text.endswith("\n\n") else ("\n" if orig_state_text.endswith("\n") else "\n\n")
                lim_line = f"- Limitations: {limitations.strip()}\n" if limitations else ""
                candidate_state_text = (
                    f"{orig_state_text}{sep}## Stage 3 Readiness\n"
                    f"- Status: {ready_status}\n"
                    f"- {summary.strip()}\n"
                    f"{lim_line}"
                )
            else:
                candidate_state_text = orig_state_text

            self._validate_ready_state_text(
                project_id, manifest, state_rel, candidate_state_text, authorize_read=authorize_read
            )
            self.check_pdp(project_id, authorize_read=authorize_read, include_local=include_local)

            cp_files = ["_project/state.md"]
            if confined(self.root, recon_rel).exists():
                if authorize_read is not None:
                    authorize_read(recon_rel)
                recon_bytes, _ = stable_read(self.root, recon_rel)
                recon_text = recon_bytes.decode("utf-8-sig")
                if not recon_text.strip() or _TEMPLATE_TOKEN_RE.search(recon_text) or "[[FILL:" in recon_text:
                    raise ValueError(f"READY check failed: {recon_rel} is empty or contains unresolved placeholders")
                if (recon_text.replace("\r\n", "\n").strip()
                        == _initial_onboarding_recon_markdown(manifest).replace("\r\n", "\n").strip()):
                    raise ValueError(
                        f"READY check failed: {recon_rel} still contains only the untouched bootstrap skeleton; "
                        "record Stage 2 baseline, tooling matrix, and Layer-2 contract findings before project ready"
                    )
                cp_files.append("research/00_onboarding_recon.md")
            if confined(self.root, pdp_rel).exists():
                cp_files.append("_project/pdp.json")

            cp_gate = (
                "gate1_bootstrap"
                if candidate_contract.approval_gates.get("gate1_bootstrap") == "APPROVED"
                else "gate2_ready"
            )
            if not candidate_contract.allows(f"{prefix}/state/checkpoints", write=True, gate=cp_gate):
                raise ValueError("JOB does not allow creating Stage 3 checkpoint")

            wrote_state = False
            wrote_job = False
            wrote_receipt = False
            created_cp_rel = None
            try:
                if summary is not None:
                    _atomic_replace_bytes(state_target, candidate_state_text.encode("utf-8"))
                    wrote_state = True

                # Validate candidate readiness contract on disk/in-memory BEFORE checkpoint/receipt/JOB publication.
                pdp_res = self.check_pdp(project_id, authorize_read=authorize_read, include_local=include_local)
                ready_res = {
                    "status": "READY",
                    "gate2_ready": "APPROVED",
                    "state_file": state_rel,
                    "state_updated": True,
                }
                cp_summary = (
                    f"Stage 3 {ready_status}: Gate 2 approved and workspace verified"
                    + (f" ({limitations.strip()})" if limitations else "")
                )
                cp_store = CheckpointStore(
                    self,
                    project_id,
                    authorize=lambda p: None if candidate_contract.allows(p, write=True, gate=cp_gate) else (_ for _ in ()).throw(
                        ValueError(f"JOB does not allow checkpoint write: {p}")
                    ),
                    authorize_read=lambda p: None if candidate_contract.allows(p) else (_ for _ in ()).throw(
                        ValueError(f"JOB does not allow checkpoint read: {p}")
                    ),
                )
                cp_record = cp_store.create(candidate_contract.scope, summary=cp_summary, files=cp_files)
                created_cp_rel = f"{prefix}/state/checkpoints/{candidate_contract.scope}/{cp_record['checkpoint_id']}.json"

                receipt_payload = {
                    "schema_version": 1,
                    "status": ready_status,
                    "project_id": project_id,
                    "job_id": candidate_contract.job_id,
                    "gate2_ready": "APPROVED",
                    "pdp_check": pdp_res,
                    "ready_check": ready_res,
                    "checkpoint_id": cp_record["checkpoint_id"],
                    "checkpoint_files": cp_files,
                    "limitations": limitations.strip() if limitations else None,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                }
                receipt_doc = {**receipt_payload, "hash": record_hash(receipt_payload)}
                receipt_target.parent.mkdir(parents=True, exist_ok=True)
                receipt_tmp = receipt_target.parent / f".{receipt_target.name}.{os.getpid()}.tmp"
                try:
                    with receipt_tmp.open("xb") as stream:
                        stream.write(json_bytes(receipt_doc))
                        stream.flush()
                        os.fsync(stream.fileno())
                    os.replace(receipt_tmp, receipt_target)
                    wrote_receipt = True
                finally:
                    if receipt_tmp.exists():
                        receipt_tmp.unlink(missing_ok=True)

                # Publish gate2_ready=APPROVED in JOB LAST so Gate 2 never opens without checkpoint + receipt.
                if orig_contract.approval_gates.get("gate2_ready") != "APPROVED":
                    _atomic_replace_bytes(job_target, json_bytes(updated_job_obj))
                    wrote_job = True

                return {
                    "status": ready_status,
                    "project_id": project_id,
                    "job": norm_job_rel,
                    "gate2_ready": "APPROVED",
                    "pdp_check": pdp_res,
                    "ready_check": ready_res,
                    "checkpoint_id": cp_record["checkpoint_id"],
                    "receipt": target_receipt_rel,
                    "limitations": receipt_doc["limitations"],
                }
            except BaseException:
                if wrote_job:
                    _atomic_replace_bytes(job_target, orig_job_bytes)
                if wrote_receipt:
                    receipt_target.unlink(missing_ok=True)
                if created_cp_rel is not None:
                    with workspace_lock(self.root, f"{prefix}/{LIFECYCLE_LOCK}"), \
                            workspace_lock(self.root, f"{prefix}/{CHECKPOINT_LOCK}"):
                        cp_path = confined(self.root, created_cp_rel)
                        if cp_path.exists() and not cp_path.is_symlink() and not is_junction(cp_path):
                            siblings = sorted(p.name for p in cp_path.parent.iterdir() if p.name.endswith(".json"))
                            if siblings and siblings[-1] == cp_path.name:
                                cp_path.unlink(missing_ok=True)
                if wrote_state:
                    _atomic_replace_bytes(state_target, orig_state_bytes)
                raise

    def lock_plan(
        self,
        project_id,
        *,
        plan_path,
        draft_sha256,
        critic_provenance,
        critic_model,
        critical_findings_count,
        resolutions=(),
        plan_wave=1,
        approve_plan=False,
        authorize=_no_authorization_required,
        authorize_read=None,
    ):
        """Record Plan Red-Team Gate review receipt + user plan lock SHA before W3 build."""
        slug(project_id)
        if approve_plan is not True:
            raise ValueError("W2 Plan Lock requires explicit --approve-plan confirmation")
        if type(plan_wave) is not int or plan_wave not in (1, 2):
            raise ValueError("plan_wave must be 1 or 2")
        if not isinstance(draft_sha256, str) or not HEX.fullmatch(draft_sha256):
            raise ValueError("invalid draft_sha256 (expected 64 hex chars)")
        if critic_provenance not in VALID_CRITIC_PROVENANCES:
            raise ValueError(f"invalid critic_provenance {critic_provenance!r}")
        safe_text(critic_model, limit=200)
        if type(critical_findings_count) is not int or critical_findings_count < 0:
            raise ValueError("critical_findings_count must be a non-negative integer")
        if not isinstance(resolutions, (list, tuple)):
            raise ValueError("resolutions must be a list of strings")
        normalized_resolutions = [safe_text(item, limit=500) for item in resolutions]
        if len(normalized_resolutions) < critical_findings_count:
            raise ValueError(
                f"Plan Red-Team Gate unresolved: {critical_findings_count} critical finding(s) require resolutions"
            )

        self.ensure_active(project_id)
        rel_plan = branch_relative(plan_path)
        if rel_plan.casefold().startswith(("work/web_returns/", "work/web_packs/")):
            raise ValueError(f"W2 Plan Lock rejects quarantined Web-AI path as plan artifact: {rel_plan}")
        prefix = f"{self.projects_dir}/{project_id}"
        full_plan_rel = f"{prefix}/{rel_plan}"
        if authorize_read is not None:
            authorize_read(full_plan_rel)
        locked_sha = file_hash(self.resolve_project_path(project_id, rel_plan))

        lock_rel = f"{prefix}/_project/plan_lock.json"
        lock_file = f"{prefix}/state/.plan-lock.lock"
        for path in (lock_rel, lock_rel + ".tmp", lock_file):
            authorize(path)
        confined(self.root, f"{prefix}/state").mkdir(parents=True, exist_ok=True)
        with workspace_lock(self.root, lock_file, authorize) as lock_token:
            payload = {
                "schema_version": 1,
                "project_id": project_id,
                "plan_wave": plan_wave,
                "plan_path": rel_plan,
                "draft_sha256": draft_sha256.lower(),
                "locked_plan_sha256": locked_sha,
                "critic_provenance": critic_provenance,
                "critic_model": critic_model.strip(),
                "critical_findings_count": critical_findings_count,
                "resolutions": normalized_resolutions,
                "user_approved": True,
                "locked_at": datetime.now(timezone.utc).isoformat(),
            }
            record = {**payload, "hash": record_hash(payload)}
            write_data(self.root, lock_rel, record, authorize, lock_token=lock_token)
        return record

    def verify_plan_lock(self, project_id, *, authorize_read=None):
        """Fail closed if _project/plan_lock.json is missing, invalid, or drifted from locked plan file."""
        manifest = self.validate(project_id)
        prefix = f"{self.projects_dir}/{project_id}"
        lock_rel = f"{prefix}/_project/plan_lock.json"
        lock_target = confined(self.root, lock_rel)
        if not lock_target.exists():
            raise ValueError(
                f"W2 Plan Lock BLOCKED: missing {lock_rel}; complete Plan Red-Team Gate and run 'project lock-plan'"
            )
        if authorize_read is not None:
            authorize_read(lock_rel)
        raw_bytes, _ = stable_read(self.root, lock_rel)
        data = strict_json_loads(raw_bytes.decode("utf-8-sig"))
        expected_keys = {
            "schema_version", "project_id", "plan_wave", "plan_path", "draft_sha256",
            "locked_plan_sha256", "critic_provenance", "critic_model",
            "critical_findings_count", "resolutions", "user_approved", "locked_at", "hash",
        }
        if (not isinstance(data, dict) or set(data) != expected_keys
                or type(data["schema_version"]) is not int or data["schema_version"] != 1
                or data["project_id"] != manifest.project_id
                or type(data["plan_wave"]) is not int or data["plan_wave"] not in (1, 2)
                or data["critic_provenance"] not in VALID_CRITIC_PROVENANCES
                or data["user_approved"] is not True
                or type(data["critical_findings_count"]) is not int or data["critical_findings_count"] < 0
                or not isinstance(data["resolutions"], list)
                or len(data["resolutions"]) < data["critical_findings_count"]):
            raise ValueError("W2 Plan Lock BLOCKED: invalid _project/plan_lock.json record")
        payload = {k: v for k, v in data.items() if k != "hash"}
        if data["hash"] != record_hash(payload):
            raise ValueError("W2 Plan Lock BLOCKED: _project/plan_lock.json hash integrity mismatch")
        rel_plan = branch_relative(data["plan_path"])
        if rel_plan.casefold().startswith(("work/web_returns/", "work/web_packs/")):
            raise ValueError(f"W2 Plan Lock BLOCKED: quarantined Web-AI path cannot serve as locked plan: {rel_plan}")
        full_plan_rel = f"{prefix}/{rel_plan}"
        if authorize_read is not None:
            authorize_read(full_plan_rel)
        actual_sha = file_hash(self.resolve_project_path(project_id, rel_plan))
        if actual_sha != data["locked_plan_sha256"]:
            raise ValueError(
                f"W3 Plan Lock SHA mismatch: {rel_plan} changed after lock; "
                "run Plan Wave 2 re-critique and 'project lock-plan'"
            )
        return {
            "status": "VERIFIED",
            "plan_path": rel_plan,
            "plan_wave": data["plan_wave"],
            "locked_plan_sha256": actual_sha,
            "critic_provenance": data["critic_provenance"],
            "critic_model": data["critic_model"],
        }

    def lifecycle(self, project_id, *, include_local=None):
        manifest = self.validate(project_id, include_local=include_local)
        rel = f"{self.projects_dir}/{project_id}/{LIFECYCLE}"
        data = read_json(self.root, rel)
        if (not isinstance(data, dict) or set(data) != {"schema_version", "project_id", "status", "events"}
                or type(data["schema_version"]) is not int or data["schema_version"] != 1
                or data["project_id"] != manifest.project_id or data["status"] not in LIFECYCLE_TRANSITIONS
                or not isinstance(data["events"], list) or not data["events"]):
            raise ValueError("invalid project lifecycle record")
        previous = None
        current = None
        for event in data["events"]:
            if (not isinstance(event, dict) or set(event) != {
                    "previous_hash", "from", "to", "actor", "at", "hash"}
                    or event["previous_hash"] != previous
                    or event["hash"] != record_hash({key: value for key, value in event.items() if key != "hash"})):
                raise ValueError("invalid project lifecycle event chain")
            old, new = event["from"], event["to"]
            if current is None:
                if old is not None or new != "ACTIVE" or event["actor"] != manifest.integrator:
                    raise ValueError("invalid initial project lifecycle event")
            elif old != current or new not in LIFECYCLE_TRANSITIONS[current]:
                raise ValueError("invalid project lifecycle transition")
            datetime.fromisoformat(event["at"])
            identifier(event["actor"])
            current = new
            previous = event["hash"]
        if current != data["status"]:
            raise ValueError("project lifecycle snapshot differs from its event chain")
        return current

    def ensure_active(self, project_id):
        if self.lifecycle(project_id) != "ACTIVE":
            raise ValueError("project branch is not ACTIVE; writes are blocked")
        return self.validate(project_id)

    def set_status(self, project_id, status, actor, *, authorize=_no_authorization_required):
        manifest = self.validate(project_id)
        identifier(actor)
        if actor != manifest.integrator:
            raise ValueError("only the project integrator may change lifecycle status")
        if status not in LIFECYCLE_TRANSITIONS:
            raise ValueError("unknown project lifecycle status")
        prefix = f"{self.projects_dir}/{project_id}"
        rel = f"{prefix}/{LIFECYCLE}"
        lock = f"{prefix}/{LIFECYCLE_LOCK}"
        for path in (rel, rel + ".tmp", lock):
            authorize(path)
        with workspace_lock(self.root, lock, authorize) as lock_token:
            current = self.lifecycle(project_id)
            if status not in LIFECYCLE_TRANSITIONS[current]:
                raise ValueError("invalid project lifecycle transition")
            data = read_json(self.root, rel)
            previous = data["events"][-1]["hash"]
            event = {
                "previous_hash": previous, "from": current, "to": status,
                "actor": actor, "at": datetime.now(timezone.utc).isoformat(),
            }
            data["events"].append({**event, "hash": record_hash(event)})
            data["status"] = status
            write_data(self.root, rel, data, authorize, lock_token=lock_token)
        return status

    def resolve_project_path(self, project_id, relative_path):
        self.validate(project_id)
        return confined(self.root, f"{self.projects_dir}/{project_id}/{branch_relative(relative_path)}")

    def _template(self, project_type):
        path = f"{self.templates_dir}/{project_type}/PROJECT.json"
        template = read_json(self.root, path)
        if (not isinstance(template, dict)
                or set(template) != {"schema_version", "project_type", "directories", "files"}
                or type(template["schema_version"]) is not int or template["schema_version"] != 1
                or template["project_type"] != project_type
                or template["directories"] != list(TEMPLATE_DIRS)
                or not isinstance(template["files"], dict) or set(template["files"]) != TEMPLATE_FILES
                or not all(isinstance(text, str) and text.strip() for text in template["files"].values())):
            raise ValueError("invalid project template")
        return template

    def create(
        self,
        manifest: ProjectManifest,
        *,
        authorize=_no_authorization_required,
        pdp_id=None,
        authorize_read=None,
        comm_mode=None,
        track_registry=False,
        _lock_token=None,
    ):
        if not isinstance(manifest, ProjectManifest):
            raise ValueError("expected a ProjectManifest")
        validate_project_slug(manifest.project_id, self.layout)
        resolved_comm_mode = _validate_comm_mode(comm_mode) if comm_mode is not None else COMM_MODE_DEFAULT
        template = self._template(manifest.project_type)
        pdp_pin = (
            _load_pdp_pin(self.root, self.layout, pdp_id, manifest.project_type, authorize_read=authorize_read)
            if pdp_id is not None else None
        )
        branch = f"{self.projects_dir}/{manifest.project_id}"
        target_registry = self.registry_path if track_registry else self.local_registry_path
        lock = self.registry_lock_path
        extra_paths = (f"{branch}/_project/pdp.json",) if pdp_pin is not None else ()
        recon_dir = f"{branch}/research"
        recon_file = f"{recon_dir}/00_onboarding_recon.md"
        for path in (branch, target_registry, target_registry + ".tmp", lock,
                     *(f"{branch}/{name}" for name in (*TEMPLATE_DIRS, *TEMPLATE_FILES, "PROJECT.json",
                                                       LIFECYCLE, LIFECYCLE + ".tmp", LIFECYCLE_LOCK)),
                     recon_dir, recon_file, *extra_paths):
            authorize(path)

        @contextmanager
        def _acquire_registry_lock():
            if _lock_token is not None:
                if (not isinstance(_lock_token, WorkspaceLockToken)
                        or _lock_token._seal is not _LOCK_SEAL
                        or not _lock_token.active
                        or _lock_token.owner_pid != os.getpid()
                        or _lock_token.root != self.root
                        or _lock_token.rel != branch_relative(lock)):
                    raise ValueError("create requires an active matching registry workspace_lock token")
                yield _lock_token
            else:
                with workspace_lock(self.root, lock, authorize) as token:
                    yield token

        with _acquire_registry_lock() as lock_token:
            all_projects = self._registry(include_local=True, authorize_read=authorize_read)
            destination = confined(self.root, branch)
            if manifest.project_id in all_projects:
                raise ValueError("project ID already exists")
            if destination.exists():
                raise ValueError(
                    "unregistered orphan workspace directory already exists; inspect or move it manually before retrying"
                )
            target_projects = self._read_registry_file(target_registry, authorize_read=authorize_read)
            destination.parent.mkdir(exist_ok=True)
            destination.mkdir()
            try:
                for name in template["directories"]:
                    confined(self.root, f"{branch}/{name}").mkdir(parents=True)
                replacements = {
                    "{{project_name}}": manifest.name,
                    "{{project_id}}": manifest.project_id,
                    "{{skills_dir}}": self.layout.skills_dir,
                    "{{projects_dir}}": self.layout.projects_dir,
                    "{{comm_mode}}": resolved_comm_mode,
                }
                for name, text in template["files"].items():
                    rendered = _TEMPLATE_TOKEN_RE.sub(lambda match: replacements[match.group(0)], text)
                    with confined(self.root, f"{branch}/{name}").open("x", encoding="utf-8") as stream:
                        stream.write(rendered)
                confined(self.root, recon_dir).mkdir(exist_ok=True)
                with confined(self.root, recon_file).open("x", encoding="utf-8") as stream:
                    stream.write(_initial_onboarding_recon_markdown(manifest))
                with confined(self.root, f"{branch}/PROJECT.json").open("xb") as stream:
                    stream.write(json_bytes(asdict(manifest)))
                if pdp_pin is not None:
                    with confined(self.root, f"{branch}/_project/pdp.json").open("xb") as stream:
                        stream.write(json_bytes(pdp_pin))
                initial = {
                    "schema_version": 1, "project_id": manifest.project_id, "status": "ACTIVE",
                    "events": [],
                }
                event = {
                    "previous_hash": None, "from": None, "to": "ACTIVE",
                    "actor": manifest.integrator, "at": datetime.now(timezone.utc).isoformat(),
                }
                initial["events"].append({**event, "hash": record_hash(event)})
                write_data(self.root, f"{branch}/{LIFECYCLE}", initial, authorize,
                           lock_token=lock_token, new=True)
                target_projects[manifest.project_id] = manifest
                write_data(self.root, target_registry, {
                    "schema_version": 1,
                    "projects": [asdict(target_projects[key]) for key in sorted(target_projects)],
                }, authorize, lock_token=lock_token)
            except Exception:
                # Roll back only the directory created exclusively by this call.
                checked = confined(self.root, branch)
                if checked == destination and manifest.project_id not in self._registry(include_local=True):
                    shutil.rmtree(checked)
                raise
        return manifest

