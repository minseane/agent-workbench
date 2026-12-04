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
from datetime import datetime, timezone

from .layout import detect_layout
from .ledger import SENSITIVE, _lock
from .paths import digest, json_bytes, relative, safe_path

PROJECTS = "10_PROJECTS"
FACTORY = "04_PROJECT_FACTORY"
REGISTRY = f"{FACTORY}/PROJECT_BRANCH_REGISTRY.json"
PROJECT_TYPES = ("software-tool", "desktop-web-app", "automation", "research", "domain-workflow")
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


def _known_temporary_alias(path):
    """Read-only check for the two reserved atomic-publication temp aliases."""
    for suffix in (".tmp", ".integrating"):
        alias = path.with_name(path.name + suffix)
        try:
            info = alias.lstat()
        except FileNotFoundError:
            continue
        if (stat.S_ISREG(info.st_mode)
                and not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            try:
                if os.path.samefile(path, alias):
                    return True
            except FileNotFoundError:
                continue
    return False


def _safe_link_count(path, info):
    if info.st_nlink == 1:
        return True
    if info.st_nlink != 2:
        return False
    if _known_temporary_alias(path):
        return True
    # The writer may have removed the alias while this read was inspecting it.
    try:
        return path.lstat().st_nlink == 1
    except FileNotFoundError:
        return False


def confined(root, path):
    """Reject links, Windows reparse points and aliases to regular files."""
    path = branch_relative(path)
    target = safe_path(root, path)
    cursor = Path(root)
    for part in relative(path).parts:
        cursor /= part
        try:
            info = cursor.lstat()
        except FileNotFoundError:
            break
        if (stat.S_ISLNK(info.st_mode)
                or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError("unsafe workspace path")
        if not (stat.S_ISDIR(info.st_mode)
                or (stat.S_ISREG(info.st_mode) and _safe_link_count(cursor, info))):
            raise ValueError("unsafe workspace path")
    return target


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def read_data(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique_object)


def _file_stamp(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def file_hash(path):
    if not path.is_file():
        raise ValueError("evidence must refer to a regular file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("evidence must refer to a regular file")
        checksum = hashlib.file_digest(stream, "sha256").hexdigest()
        after = os.fstat(stream.fileno())
        if _file_stamp(before) != _file_stamp(after):
            raise ValueError("file drift while hashing evidence")
    named = path.lstat()
    if not _safe_link_count(path, after) or not _safe_link_count(path, named):
        raise ValueError("evidence must not have an unrecognized hard-link alias")
    descriptor_stamp = _file_stamp(after)
    path_stamp = _file_stamp(named)
    # Windows uses different ctime semantics for descriptor and path metadata.
    if os.name == "nt":
        descriptor_stamp, path_stamp = descriptor_stamp[:-1], path_stamp[:-1]
    if (descriptor_stamp != path_stamp or not stat.S_ISREG(named.st_mode)
            or not _safe_link_count(path, named)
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
    reg_lock = layout.registry_lock_path if layout is not None else f"{FACTORY}/.project-registry.lock"
    proj_dir = layout.projects_dir if layout is not None else PROJECTS
    target = branch_relative(rel)
    if target == reg_path:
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
        slug(self.project_id)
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


def _load_pdp_pin(root, layout, pdp_id, expected_project_type, *, authorize_read=None):
    """Validate presets_manifest.json + target deep PDP SHA-256 and build _project/pdp.json."""
    clean_id = slug(pdp_id)
    manifest_rel = f"{layout.presets_dir}/presets_manifest.json"
    if authorize_read is not None:
        authorize_read(manifest_rel)
    manifest_path = confined(root, manifest_rel)
    data = read_data(manifest_path)
    if (not isinstance(data, dict) or type(data.get("schema_version")) is not int
            or data["schema_version"] != 1 or not isinstance(data.get("presets"), list)):
        raise ValueError("invalid presets_manifest.json")
    entry = next(
        (item for item in data["presets"] if isinstance(item, dict) and item.get("pdp_id") == clean_id),
        None,
    )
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
    pdp_file = confined(root, pdp_rel)
    if file_hash(pdp_file) != sha256:
        raise ValueError(f"PDP preset SHA-256 mismatch for '{clean_id}'")
    return {
        "schema_version": 1,
        "pdp_id": clean_id,
        "pdp_version": version,
        "pdp_sha256": sha256,
        "base_project_type": expected_project_type,
        "local_overlay_paths": ["AGENTS.md", "_project/registers/decisions.md"],
        "last_reviewed_at": datetime.now(timezone.utc).date().isoformat(),
    }


def bootstrap_job_contract(layout, manifest: "ProjectManifest", job_rel: str, *, pdp_id=None):
    """Build the initial branch-scoped JOB contract created after Gate 1 approval."""
    branch_dir = f"{layout.projects_dir}/{manifest.project_id}"
    qa_branch_dir = f"{layout.qa_runs_dir}/{manifest.project_id}"
    allowed_reads = [job_rel, layout.branch_registry_path, branch_dir, layout.skills_dir]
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

    def __init__(self, root):
        self.root = Path(root).resolve(strict=True)
        if not self.root.is_dir():
            raise ValueError("Workbench root must be a directory")
        self.layout = detect_layout(self.root)
        self.projects_dir = self.layout.projects_dir
        self.templates_dir = self.layout.templates_dir
        self.registry_path = self.layout.branch_registry_path
        self.registry_lock_path = self.layout.registry_lock_path

    def _registry(self):
        path = confined(self.root, self.registry_path)
        try:
            data = read_data(path)
        except FileNotFoundError:
            return {}
        if (not isinstance(data, dict) or set(data) != {"schema_version", "projects"}
                or type(data["schema_version"]) is not int or data["schema_version"] != 1
                or not isinstance(data["projects"], list)):
            raise ValueError("invalid branch registry")
        projects = {}
        for entry in data["projects"]:
            manifest = ProjectManifest.from_dict(entry)
            if manifest.project_id in projects:
                raise ValueError("duplicate project in branch registry")
            projects[manifest.project_id] = manifest
        return projects

    def list(self):
        return sorted(self._registry().values(), key=lambda item: item.project_id)

    def validate(self, project_id):
        slug(project_id)
        expected = self._registry().get(project_id)
        if expected is None:
            raise ValueError("project is not registered")
        path = confined(self.root, f"{self.projects_dir}/{project_id}/PROJECT.json")
        actual = ProjectManifest.from_dict(read_data(path))
        if actual != expected:
            raise ValueError("manifest differs from the registry")
        return actual

    def lifecycle(self, project_id):
        manifest = self.validate(project_id)
        rel = f"{self.projects_dir}/{project_id}/{LIFECYCLE}"
        data = read_data(confined(self.root, rel))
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
            data = read_data(confined(self.root, rel))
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
        template = read_data(confined(self.root, path))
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
    ):
        if not isinstance(manifest, ProjectManifest):
            raise ValueError("expected a ProjectManifest")
        resolved_comm_mode = _validate_comm_mode(comm_mode) if comm_mode is not None else COMM_MODE_DEFAULT
        template = self._template(manifest.project_type)
        pdp_pin = (
            _load_pdp_pin(self.root, self.layout, pdp_id, manifest.project_type, authorize_read=authorize_read)
            if pdp_id is not None else None
        )
        branch = f"{self.projects_dir}/{manifest.project_id}"
        lock = self.registry_lock_path
        extra_paths = (f"{branch}/_project/pdp.json",) if pdp_pin is not None else ()
        for path in (branch, self.registry_path, self.registry_path + ".tmp", lock,
                     *(f"{branch}/{name}" for name in (*TEMPLATE_DIRS, *TEMPLATE_FILES, "PROJECT.json",
                                                       LIFECYCLE, LIFECYCLE + ".tmp", LIFECYCLE_LOCK)),
                     *extra_paths):
            authorize(path)
        with workspace_lock(self.root, lock, authorize) as lock_token:
            projects = self._registry()
            destination = confined(self.root, branch)
            if manifest.project_id in projects:
                raise ValueError("project ID already exists")
            if destination.exists():
                raise ValueError(
                    "unregistered orphan workspace directory already exists; inspect or move it manually before retrying"
                )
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
                projects[manifest.project_id] = manifest
                write_data(self.root, self.registry_path, {
                    "schema_version": 1,
                    "projects": [asdict(projects[key]) for key in sorted(projects)],
                }, authorize, lock_token=lock_token)
            except Exception:
                # Roll back only the directory created exclusively by this call.
                checked = confined(self.root, branch)
                if checked == destination and manifest.project_id not in self._registry():
                    shutil.rmtree(checked)
                raise
        return manifest

