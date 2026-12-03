"""Project-scoped tasks, work packages, audit events and writer leases."""
from contextlib import contextmanager
from dataclasses import asdict, dataclass, fields, replace
from datetime import datetime, timezone
from graphlib import TopologicalSorter
import math
import os
import shutil
import stat
import time
from uuid import uuid4

from .paths import HEX, relative, within
from .projects import (
    PROJECTS, LIFECYCLE_LOCK, _no_authorization_required, branch_relative, evidence_path, file_hash, identifier,
    read_data, record_hash, safe_text, slug, workspace_lock, write_data,
)

TRANSITIONS = {
    "DRAFT": {"READY", "CANCELLED"},
    "READY": {"CLAIMED", "BLOCKED", "CANCELLED"},
    "CLAIMED": {"IN_PROGRESS", "BLOCKED", "CANCELLED"},
    "IN_PROGRESS": {"REVIEW", "BLOCKED", "CANCELLED"},
    "REVIEW": {"ACCEPTED", "REJECTED", "BLOCKED", "CANCELLED"},
    "BLOCKED": {"READY", "CANCELLED"},
    "REJECTED": {"READY", "CANCELLED"},
    "ACCEPTED": {"INTEGRATED"},
    "INTEGRATED": set(),
    "CANCELLED": set(),
}
STATE_FILE = "tasks/WORK.json"
LOCK_FILE = "state/.work.lock"


def _sequence(values, validate):
    if not isinstance(values, (list, tuple)):
        raise ValueError("expected a list")
    normalized = tuple(validate(value) for value in values)
    if len(set(normalized)) != len(normalized):
        raise ValueError("duplicate list entry")
    return normalized


@dataclass(frozen=True)
class FileEvidence:
    path: str
    sha256: str

    def __post_init__(self):
        object.__setattr__(self, "path", evidence_path(self.path))
        if not isinstance(self.sha256, str) or not HEX.fullmatch(self.sha256):
            raise ValueError("invalid evidence SHA-256")
        object.__setattr__(self, "sha256", self.sha256.lower())

    @classmethod
    def from_dict(cls, value):
        if not isinstance(value, dict) or set(value) != {"path", "sha256"}:
            raise ValueError("invalid file evidence")
        return cls(**value)


def _evidence(value):
    if not isinstance(value, FileEvidence):
        raise ValueError("expected FileEvidence")
    return value


def _validate_work(item):
    slug(item.project_id)
    slug(item.id)
    identifier(item.owner)
    identifier(item.integrator)
    if item.owner.casefold() == item.integrator.casefold():
        raise ValueError("worker and integrator must be distinct")
    safe_text(item.objective)
    if item.risk not in ("low", "medium", "high", "critical") or item.state not in TRANSITIONS:
        raise ValueError("invalid risk or state")
    for name, validate in (
        ("dependencies", slug), ("allowed_reads", branch_relative),
        ("allowed_writes", branch_relative), ("approval_gates", identifier),
        ("acceptance_criteria", safe_text), ("evidence", _evidence),
    ):
        object.__setattr__(item, name, _sequence(getattr(item, name), validate))
    if not item.acceptance_criteria:
        raise ValueError("work needs acceptance criteria")
    if len({entry.path.casefold() for entry in item.evidence}) != len(item.evidence):
        raise ValueError("duplicate evidence path")


@dataclass(frozen=True)
class Task:
    project_id: str
    task_id: str
    objective: str
    owner: str
    integrator: str
    dependencies: tuple[str, ...] = ()
    allowed_reads: tuple[str, ...] = ()
    allowed_writes: tuple[str, ...] = ()
    approval_gates: tuple[str, ...] = ()
    acceptance_criteria: tuple[str, ...] = ()
    risk: str = "low"
    state: str = "DRAFT"
    evidence: tuple[FileEvidence, ...] = ()

    def __post_init__(self):
        _validate_work(self)

    @property
    def id(self):
        return self.task_id


@dataclass(frozen=True)
class WorkPackage:
    project_id: str
    package_id: str
    task_id: str
    objective: str
    owner: str
    integrator: str
    dependencies: tuple[str, ...] = ()
    allowed_reads: tuple[str, ...] = ()
    allowed_writes: tuple[str, ...] = ()
    approval_gates: tuple[str, ...] = ()
    acceptance_criteria: tuple[str, ...] = ()
    risk: str = "low"
    state: str = "DRAFT"
    evidence: tuple[FileEvidence, ...] = ()

    def __post_init__(self):
        slug(self.task_id)
        _validate_work(self)

    @property
    def id(self):
        return self.package_id


def validate_dag(items):
    records = {}
    for item in items:
        if item.id in records:
            raise ValueError("duplicate work ID")
        records[item.id] = item
    graph = {}
    for key, item in records.items():
        if set(item.dependencies) - records.keys():
            raise ValueError("work dependency is missing")
        if isinstance(item, WorkPackage):
            parent = records.get(item.task_id)
            if not isinstance(parent, Task) or item.integrator != parent.integrator:
                raise ValueError("work package requires an existing task and its integrator")
        graph[key] = item.dependencies
    tuple(TopologicalSorter(graph).static_order())
    return records


def _work_record(item):
    return {"kind": "task" if isinstance(item, Task) else "work-package", **asdict(item)}


def _parse_work(data):
    if not isinstance(data, dict):
        raise ValueError("invalid work record")
    work_type = {"task": Task, "work-package": WorkPackage}.get(data.get("kind"))
    if work_type is None or set(data) != {"kind", *(field.name for field in fields(work_type))}:
        raise ValueError("work contract fields differ from schema")
    args = {key: value for key, value in data.items() if key != "kind"}
    if not isinstance(args["evidence"], list):
        raise ValueError("invalid work evidence")
    args["evidence"] = tuple(FileEvidence.from_dict(value) for value in args["evidence"])
    return work_type(**args)


@dataclass(frozen=True)
class FileLease:
    lease_id: str
    owner: str
    paths: tuple[str, ...]
    expires_at: float

    def __post_init__(self):
        identifier(self.lease_id)
        identifier(self.owner)
        object.__setattr__(self, "paths", _sequence(self.paths, branch_relative))
        if (not self.paths or type(self.expires_at) not in (int, float)
                or not math.isfinite(self.expires_at) or self.expires_at <= 0):
            raise ValueError("invalid file lease")


def _overlap(left, right):
    a = relative(left.casefold())
    b = relative(right.casefold())
    return a.is_relative_to(b) or b.is_relative_to(a)


def _active(claims):
    now = time.time()
    return {key: value for key, value in claims.items() if value.expires_at > now}


def _duration(seconds):
    if type(seconds) not in (float, int) or not 0 < seconds <= 86_400:
        raise ValueError("lease duration must be greater than 0 and at most one day")


def _claim(claims, owner, paths, seconds):
    _duration(seconds)
    lease = FileLease(uuid4().hex, owner, paths, time.time() + seconds)
    if any(_overlap(path, other) for path in lease.paths
           for existing in claims.values() for other in existing.paths):
        raise ValueError("overlapping writer lease")
    claims[lease.lease_id] = lease
    return lease


class TaskStore:
    """Commit work and its writer leases together through one locked snapshot.

    Task events are the source of truth. Each append includes the work hash
    and the previous event hash, and is published with the current work and leases.
    """

    def __init__(self, factory, project_id, *, authorize=_no_authorization_required,
                 authorize_read=_no_authorization_required):
        self.factory = factory
        self.project_id = factory.validate(project_id).project_id
        self.authorize = authorize
        self.authorize_read = authorize_read
        prefix = f"{factory.projects_dir}/{project_id}"
        self.prefix = prefix
        self.path = f"{prefix}/{STATE_FILE}"
        self.lock = f"{prefix}/{LOCK_FILE}"

    def _read(self):
        self.authorize_read(self.path)
        path = self.factory.resolve_project_path(self.project_id, STATE_FILE)
        try:
            data = read_data(path)
        except FileNotFoundError:
            return {}, {}, {}, []
        if (not isinstance(data, dict) or set(data) != {"project_id", "work", "claims", "links", "events"}
                or data["project_id"] != self.project_id
                or not all(isinstance(data[key], list) for key in ("work", "claims", "events"))
                or not isinstance(data["links"], dict)):
            raise ValueError("invalid project work state")
        work = validate_dag(_parse_work(row) for row in data["work"])
        manifest = self.factory.validate(self.project_id)
        if any(item.integrator != manifest.integrator for item in work.values()):
            raise ValueError("work integrator differs from the project branch integrator")
        current = {}
        previous = None
        for row in data["events"]:
            if not isinstance(row, dict):
                raise ValueError("invalid work event")
            payload = {key: value for key, value in row.items() if key != "hash"}
            if (set(payload) != {"previous_hash", "work_id", "from", "to", "actor", "at", "work_hash"}
                    or payload["previous_hash"] != previous or row.get("hash") != record_hash(payload)):
                raise ValueError("invalid work event chain")
            key, old, new = row["work_id"], row["from"], row["to"]
            item = work.get(key)
            if (item is None or old != (current[key]["to"] if key in current else None)
                    or new not in (TRANSITIONS[old] if old else {"DRAFT"})):
                raise ValueError("invalid audited work transition")
            identifier(row["actor"])
            event_time = datetime.fromisoformat(row["at"])
            if event_time.tzinfo is None:
                raise ValueError("work event timestamp must include a timezone")
            if old is None and row["actor"] != item.integrator:
                raise ValueError("initial work event must be created by the integrator")
            if new in {"CLAIMED", "IN_PROGRESS", "REVIEW"} and row["actor"] != item.owner:
                raise ValueError("worker-only state was changed by a non-owner")
            if new in {"ACCEPTED", "REJECTED", "CANCELLED", "INTEGRATED"} and row["actor"] != item.integrator:
                raise ValueError("integrator-only state was changed by a non-integrator")
            if new in {"READY", "BLOCKED"} and row["actor"] not in {item.owner, item.integrator}:
                raise ValueError("work state actor is not authorized")
            current[key] = row
            previous = row["hash"]
        if (current.keys() != work.keys() or any(
            item.project_id != self.project_id or current[key]["to"] != item.state
            or current[key]["work_hash"] != record_hash(_work_record(item))
            for key, item in work.items()
        )):
            raise ValueError("work snapshot differs from audit chain")
        claims = {}
        for row in data["claims"]:
            if not isinstance(row, dict) or set(row) != {field.name for field in fields(FileLease)}:
                raise ValueError("invalid file lease record")
            lease = FileLease(**row)
            if lease.lease_id in claims:
                raise ValueError("duplicate file lease")
            claims[lease.lease_id] = lease
        links = data["links"]
        claim_rows = list(claims.values())
        if any(_overlap(a, b) for index, lease in enumerate(claim_rows)
               for other in claim_rows[index + 1:] for a in lease.paths for b in other.paths):
            raise ValueError("overlapping writer leases in project state")
        if any(not within(path, ["work/staging"]) for lease in claims.values() for path in lease.paths):
            raise ValueError("persisted writer lease escapes branch staging")
        if any(
            key not in work or not isinstance(lease_id, str) or lease_id not in claims
            or claims[lease_id].paths != work[key].allowed_writes
            or claims[lease_id].owner != work[key].owner
            or work[key].state not in {"CLAIMED", "IN_PROGRESS", "REVIEW"}
            for key, lease_id in links.items()
        ) or len(set(links.values())) != len(links):
            raise ValueError("invalid work-to-lease link")
        self._verify_integration_receipts(work)
        return work, claims, links, data["events"]

    def _verify_integration_receipts(self, work):
        # INTEGRATED artifacts are immutable evidence. Any revision must be a new
        # task/version; every branch read revalidates their source/destination hashes.
        prefix = self.prefix
        for item in work.values():
            if item.state != "INTEGRATED":
                continue
            base = f"state/integrations/{item.id}"
            intent_rel = f"{base}.intent.json"
            receipt_rel = f"{base}.receipt.json"
            self.authorize_read(f"{prefix}/{intent_rel}")
            self.authorize_read(f"{prefix}/{receipt_rel}")
            intent = read_data(self.factory.resolve_project_path(self.project_id, intent_rel))
            receipt = read_data(self.factory.resolve_project_path(self.project_id, receipt_rel))
            if (not isinstance(intent, dict) or set(intent) != {
                    "schema_version", "project_id", "work_id", "actor", "outputs", "hash"}
                    or not isinstance(receipt, dict) or set(receipt) != {
                    "schema_version", "project_id", "work_id", "actor", "intent_hash", "outputs", "hash"}):
                raise ValueError("integrated work is missing a valid intent/receipt")
            intent_payload = {key: value for key, value in intent.items() if key != "hash"}
            receipt_payload = {key: value for key, value in receipt.items() if key != "hash"}
            if (intent.get("schema_version") != 1 or receipt.get("schema_version") != 1
                    or intent.get("project_id") != self.project_id or receipt.get("project_id") != self.project_id
                    or intent.get("work_id") != item.id or receipt.get("work_id") != item.id
                    or intent.get("actor") != item.integrator or receipt.get("actor") != item.integrator
                    or intent.get("hash") != record_hash(intent_payload)
                    or receipt.get("hash") != record_hash(receipt_payload)
                    or receipt.get("intent_hash") != intent.get("hash")
                    or receipt.get("outputs") != intent.get("outputs")):
                raise ValueError("integration intent/receipt hash or identity mismatch")
            expected = {entry.path: entry.sha256 for entry in item.evidence
                        if any(within(entry.path, [path]) for path in item.allowed_writes)}
            rows = intent.get("outputs")
            if not isinstance(rows, list) or len(rows) != len(expected):
                raise ValueError("integration receipt output set differs from accepted evidence")
            seen_sources = set()
            seen_destinations = set()
            for row in rows:
                if not isinstance(row, dict) or set(row) != {"source", "destination", "sha256"}:
                    raise ValueError("invalid integration receipt output row")
                source = evidence_path(row["source"])
                destination = branch_relative(row["destination"])
                if (source not in expected or expected[source] != row["sha256"]
                        or source in seen_sources or destination.casefold() in seen_destinations
                        or any(within(destination, [reserved]) for reserved in
                               ("PROJECT.json", "_project", "tasks", "state", "work/staging"))):
                    raise ValueError("integration receipt contains an unauthorized output")
                seen_sources.add(source)
                seen_destinations.add(destination.casefold())
                self.authorize_read(f"{prefix}/{source}")
                self.authorize_read(f"{prefix}/{destination}")
                if (file_hash(self.factory.resolve_project_path(self.project_id, source)) != row["sha256"]
                        or file_hash(self.factory.resolve_project_path(self.project_id, destination)) != row["sha256"]):
                    raise ValueError("integrated output evidence hash drift")
            if seen_sources != set(expected):
                raise ValueError("integration receipt omitted accepted staging output")

    def _save(self, work, claims, links, events, *, lock_token):
        self.factory.ensure_active(self.project_id)
        write_data(self.factory.root, self.path, {
            "project_id": self.project_id, "work": [_work_record(item) for item in work.values()],
            "claims": [asdict(lease) for lease in claims.values()], "links": links, "events": events,
        }, self.authorize, lock_token=lock_token)

    def _event(self, events, old, item, actor):
        row = {"previous_hash": events[-1]["hash"] if events else None, "work_id": item.id,
               "from": old, "to": item.state, "actor": actor,
               "at": datetime.now(timezone.utc).isoformat(), "work_hash": record_hash(_work_record(item))}
        events.append({**row, "hash": record_hash(row)})

    def list(self):
        return list(self._read()[0].values())

    def events(self):
        return self._read()[3]

    def _dependencies_complete(self, item, work):
        return all(work[key].state == "INTEGRATED" for key in item.dependencies)

    def ready(self, *, approvals=None):
        work = self._read()[0]
        return [item for item in work.values()
                if item.state in {"DRAFT", "READY", "BLOCKED", "REJECTED"}
                and self._dependencies_complete(item, work)
                and all((approvals or {}).get(gate) == "APPROVED" for gate in item.approval_gates)]

    def _validate_paths(self, paths, *, writing=False):
        for path in paths:
            self.factory.resolve_project_path(self.project_id, path)
            if writing and any(_overlap(path, reserved) for reserved in ("PROJECT.json", "tasks", "state")):
                raise ValueError("writer paths overlap Workbench-managed state")

    def add(self, item):
        if not isinstance(item, (Task, WorkPackage)) or item.project_id != self.project_id:
            raise ValueError("new work must be a draft for this project")
        if item.state != "DRAFT" or item.evidence:
            raise ValueError("new work must be an evidence-free draft")
        lifecycle_lock = f"{self.prefix}/{LIFECYCLE_LOCK}"
        with workspace_lock(self.factory.root, lifecycle_lock, self.authorize), \
                workspace_lock(self.factory.root, self.lock, self.authorize) as task_lock_token:
            self.factory.ensure_active(self.project_id)
            manifest = self.factory.validate(self.project_id)
            if item.integrator != manifest.integrator:
                raise ValueError("new work integrator must match the project branch integrator")
            self._validate_paths(item.allowed_reads)
            self._validate_paths(item.allowed_writes, writing=True)
            stage_root = f"work/staging/{item.id}"
            if any(
                not within(path, [stage_root]) or relative(path).as_posix().casefold() == stage_root.casefold()
                for path in item.allowed_writes
            ):
                raise ValueError("worker outputs must stay inside their task-specific work/staging directory")
            if item.allowed_writes:
                self.authorize(f"{self.prefix}/{stage_root}")
                self.factory.resolve_project_path(self.project_id, stage_root).mkdir(parents=True, exist_ok=True)
            work, claims, links, events = self._read()
            work = validate_dag([*work.values(), item])
            self._event(events, None, item, item.integrator)
            self._save(work, claims, links, events, lock_token=task_lock_token)
        return item

    def writer(self, work_id, actor):
        """Return the typed guard required by runtime write adapters."""
        return TaskStoreWriterGuard(self, work_id, actor)

    def transition(self, work_id, state, actor, *, approvals=None, evidence=(), lease_seconds=3600,
                   authorize_read=_no_authorization_required):
        slug(work_id)
        identifier(actor)
        lifecycle_lock = f"{self.prefix}/{LIFECYCLE_LOCK}"
        with workspace_lock(self.factory.root, lifecycle_lock, self.authorize), \
                workspace_lock(self.factory.root, self.lock, self.authorize) as task_lock_token:
            self.factory.ensure_active(self.project_id)
            work, claims, links, events = self._read()
            item = work.get(work_id)
            if item is None or state not in TRANSITIONS[item.state]:
                raise ValueError("unknown work ID or invalid state transition")
            if state == "INTEGRATED":
                raise ValueError("only TaskStore.integrate may promote accepted work")
            if (actor not in (item.owner, item.integrator)
                    or state in {"CLAIMED", "IN_PROGRESS", "REVIEW"} and actor != item.owner
                    or state in {"ACCEPTED", "REJECTED", "CANCELLED"} and actor != item.integrator):
                raise ValueError("actor cannot perform this work transition")
            if state in {"READY", "CLAIMED", "IN_PROGRESS", "REVIEW", "ACCEPTED"}:
                if not self._dependencies_complete(item, work):
                    raise ValueError("work dependencies must be integrated")
                if any((approvals or {}).get(gate) != "APPROVED" for gate in item.approval_gates):
                    raise ValueError("required work approval gate is not approved")

            if state in {"CLAIMED", "IN_PROGRESS", "REVIEW", "ACCEPTED"}:
                for path in item.allowed_writes:
                    self.authorize(f"{self.prefix}/{path}")
            if state == "CLAIMED" and item.allowed_writes:
                self._validate_paths(item.allowed_writes, writing=True)
                claims = _active(claims)
                links = {key: value for key, value in links.items() if value in claims}
                links[work_id] = _claim(claims, actor, item.allowed_writes, lease_seconds).lease_id
            if state in {"IN_PROGRESS", "REVIEW", "ACCEPTED"} and item.allowed_writes:
                if links.get(work_id) not in _active(claims):
                    raise ValueError("active writer lease required")
            if evidence and state != "REVIEW":
                raise ValueError("evidence is submitted only for review")
            if state == "REVIEW":
                item = replace(item, evidence=tuple(evidence))
                if item.allowed_writes and not any(within(entry.path, item.allowed_writes)
                                                   for entry in item.evidence):
                    raise ValueError("review of write work requires output evidence")
            if state in {"REVIEW", "ACCEPTED"}:
                for entry in item.evidence:
                    if not within(entry.path, item.allowed_reads + item.allowed_writes):
                        raise ValueError("evidence is outside the work allowlist")
                    authorize_read(f"{self.prefix}/{entry.path}")
                    if file_hash(self.factory.resolve_project_path(self.project_id, entry.path)) != entry.sha256:
                        raise ValueError("work evidence hash mismatch")
            if state in {"READY", "ACCEPTED", "REJECTED", "BLOCKED", "CANCELLED"}:
                claims.pop(links.pop(work_id, None), None)
            updated = replace(item, state=state, evidence=() if state == "READY" else item.evidence)
            work[work_id] = updated
            self._event(events, item.state, updated, actor)
            self._save(work, claims, links, events, lock_token=task_lock_token)
            return updated

    def integrate(self, work_id, actor, promotion, *, approvals=None,
                  authorize_read=_no_authorization_required):
        """Promote verified staging outputs; only the declared integrator can publish them."""
        slug(work_id)
        identifier(actor)
        if not isinstance(promotion, dict):
            raise ValueError("integration requires a source-to-destination map")
        lifecycle_lock = f"{self.prefix}/{LIFECYCLE_LOCK}"
        with workspace_lock(self.factory.root, lifecycle_lock, self.authorize), \
                workspace_lock(self.factory.root, self.lock, self.authorize) as task_lock_token:
            # Lifecycle and task locks are held together. A concurrent SUSPENDED /
            # ARCHIVED transition cannot race between this check and publication.
            self.factory.ensure_active(self.project_id)
            work, claims, links, events = self._read()
            item = work.get(work_id)
            if item is None or actor != item.integrator:
                raise ValueError("only the declared integrator may publish this work")
            if item.state not in {"ACCEPTED", "INTEGRATED"}:
                raise ValueError("work must be accepted before integration")
            if any((approvals or {}).get(gate) != "APPROVED" for gate in item.approval_gates):
                raise ValueError("required work approval gate is not approved")
            outputs = {entry.path: entry for entry in item.evidence
                       if any(within(entry.path, [path]) for path in item.allowed_writes)}
            if set(promotion) != set(outputs):
                raise ValueError("promotion map must cover every verified staging output exactly once")
            destinations = [branch_relative(value) for value in promotion.values()]
            if len({value.casefold() for value in destinations}) != len(destinations):
                raise ValueError("integration destinations must be unique")
            dest_parts_folded = [tuple(part.casefold() for part in d.split("/")) for d in destinations]
            for idx, parts_a in enumerate(dest_parts_folded):
                for jdx, parts_b in enumerate(dest_parts_folded):
                    if idx != jdx and len(parts_a) < len(parts_b) and parts_b[:len(parts_a)] == parts_a:
                        raise ValueError("integration destinations have an ancestor/descendant collision")
            for destination in destinations:
                if any(part.casefold().endswith((".integrating", ".tmp")) for part in destination.split("/")):
                    raise ValueError("integration destination uses a reserved recovery suffix")
                if any(within(destination, [reserved]) for reserved in
                       ("PROJECT.json", "_project", "tasks", "state", "work/staging")):
                    raise ValueError("integration destination overlaps protected Workbench state")
                self._validate_paths([destination], writing=True)
            prefix = self.prefix
            intent_rel = f"{prefix}/state/integrations/{work_id}.intent.json"
            receipt_rel = f"{prefix}/state/integrations/{work_id}.receipt.json"
            for path in (intent_rel, intent_rel + ".tmp", receipt_rel, receipt_rel + ".tmp"):
                self.authorize(path)
            intent_file = self.factory.resolve_project_path(
                self.project_id, f"state/integrations/{work_id}.intent.json"
            )
            resuming_intent = intent_file.exists()
            intent_outputs = []
            for source, entry in sorted(outputs.items()):
                source = evidence_path(source)
                destination = branch_relative(promotion[source])
                authorize_read(f"{prefix}/{source}")
                if file_hash(self.factory.resolve_project_path(self.project_id, source)) != entry.sha256:
                    raise ValueError("staging output changed after acceptance")
                self.authorize(f"{prefix}/{destination}")
                self.authorize(f"{prefix}/{destination}.integrating")
                dest_path = self.factory.resolve_project_path(self.project_id, destination)
                branch_root = self.factory.resolve_project_path(self.project_id, "PROJECT.json").parent
                ancestor = dest_path.parent
                while ancestor != branch_root and ancestor.is_relative_to(branch_root):
                    if ancestor.exists() and not ancestor.is_dir():
                        raise ValueError("integration destination ancestor is an existing file")
                    ancestor = ancestor.parent
                if dest_path.exists():
                    if dest_path.is_dir():
                        raise ValueError("integration destination is an existing directory")
                    if file_hash(dest_path) != entry.sha256:
                        raise ValueError("integration destination already contains different data")
                temp_candidate = dest_path.with_name(dest_path.name + ".integrating")
                try:
                    tinfo = temp_candidate.lstat()
                except FileNotFoundError:
                    tinfo = None
                if tinfo is not None:
                    if (not stat.S_ISREG(tinfo.st_mode)
                            or getattr(tinfo, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                        raise ValueError("unsafe integration recovery temporary")
                    same_target = dest_path.exists() and os.path.samefile(temp_candidate, dest_path)
                    if not same_target and not resuming_intent and file_hash(temp_candidate) != entry.sha256:
                        raise ValueError("unexpected non-matching integration temporary file")
                intent_outputs.append({"source": source, "destination": destination, "sha256": entry.sha256})
            intent_payload = {
                "schema_version": 1, "project_id": self.project_id, "work_id": work_id,
                "actor": actor, "outputs": intent_outputs,
            }
            intent = {**intent_payload, "hash": record_hash(intent_payload)}
            intent_path = self.factory.resolve_project_path(self.project_id, "state/integrations")
            intent_path.mkdir(exist_ok=True)
            from .projects import read_data, write_data
            if resuming_intent:
                if read_data(intent_file) != intent:
                    raise ValueError("existing integration intent differs from this promotion")
            else:
                write_data(self.factory.root, intent_rel, intent, self.authorize,
                            lock_token=task_lock_token, new=True)
            for row in intent_outputs:
                source = self.factory.resolve_project_path(self.project_id, row["source"])
                destination = self.factory.resolve_project_path(self.project_id, row["destination"])
                destination.parent.mkdir(parents=True, exist_ok=True)
                temporary = destination.with_name(destination.name + ".integrating")

                def inspect_temporary():
                    try:
                        info = temporary.lstat()
                    except FileNotFoundError:
                        return None
                    if (not stat.S_ISREG(info.st_mode)
                            or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                        raise ValueError("unsafe integration recovery temporary")
                    return info

                temp_info = inspect_temporary()
                if destination.exists():
                    if temp_info is not None:
                        if resuming_intent or os.path.samefile(temporary, destination) or file_hash(temporary) == row["sha256"]:
                            temporary.unlink()
                        else:
                            raise ValueError("unexpected non-matching integration temporary file")
                    if file_hash(destination) != row["sha256"]:
                        raise ValueError("integration destination already contains different data")
                    continue

                if temp_info is not None:
                    try:
                        reusable = file_hash(temporary) == row["sha256"]
                    except ValueError:
                        reusable = False
                    if not reusable:
                        if resuming_intent:
                            temporary.unlink()
                            temp_info = None
                        else:
                            raise ValueError("unexpected non-matching integration temporary file")
                if temp_info is None:
                    with source.open("rb") as reader, temporary.open("xb") as writer:
                        shutil.copyfileobj(reader, writer)
                        writer.flush()
                        os.fsync(writer.fileno())
                try:
                    if os.name == "nt":
                        # Windows rename fails rather than replacing an existing destination.
                        os.rename(temporary, destination)
                    else:
                        # POSIX no-overwrite publication; retry recognizes a link crash below.
                        os.link(temporary, destination)
                        temporary.unlink()
                except FileExistsError:
                    if not destination.exists() or file_hash(destination) != row["sha256"]:
                        raise ValueError("integration destination already exists with different content")
                    if temporary.exists() and os.path.samefile(temporary, destination):
                        temporary.unlink()
                if temporary.exists() and destination.exists() and os.path.samefile(temporary, destination):
                    temporary.unlink()
                if file_hash(destination) != row["sha256"]:
                    raise ValueError("integration destination already exists with different content")
            receipt_payload = {
                "schema_version": 1, "project_id": self.project_id, "work_id": work_id,
                "actor": actor, "intent_hash": intent["hash"], "outputs": intent_outputs,
            }
            receipt = {**receipt_payload, "hash": record_hash(receipt_payload)}
            receipt_file = self.factory.resolve_project_path(
                self.project_id, f"state/integrations/{work_id}.receipt.json"
            )
            if receipt_file.exists():
                if read_data(receipt_file) != receipt:
                    raise ValueError("existing integration receipt is invalid")
            else:
                write_data(self.factory.root, receipt_rel, receipt, self.authorize,
                            lock_token=task_lock_token, new=True)
            if item.state == "INTEGRATED":
                return item
            updated = replace(item, state="INTEGRATED")
            work[work_id] = updated
            self._event(events, "ACCEPTED", updated, actor)
            self._save(work, claims, links, events, lock_token=task_lock_token)
            return updated


class TaskStoreWriterGuard:
    """Non-duck-typed context manager for a live task-owned runtime write lease."""

    def __init__(self, store, work_id, actor):
        self.store = store
        self.work_id = work_id
        self.actor = actor
        self._manager = self._hold()

    @contextmanager
    def _hold(self):
        store = self.store
        slug(self.work_id)
        identifier(self.actor)
        lifecycle_lock = f"{store.prefix}/{LIFECYCLE_LOCK}"
        with workspace_lock(store.factory.root, lifecycle_lock, store.authorize), \
                workspace_lock(store.factory.root, store.lock, store.authorize) as task_lock_token:
            store.factory.ensure_active(store.project_id)
            work, claims, links, _ = store._read()
            item = work.get(self.work_id)
            lease = _active(claims).get(links.get(self.work_id))
            if item is None or item.state != "IN_PROGRESS" or self.actor != item.owner or lease is None:
                raise ValueError("work requires an active writer lease")
            store._validate_paths(lease.paths, writing=True)
            for path in lease.paths:
                store.authorize(f"{store.prefix}/{path}")
            yield lease.paths
            if lease.expires_at <= time.time():
                raise ValueError("writer lease expired during the protected operation")

    def __enter__(self):
        return self._manager.__enter__()

    def __exit__(self, exc_type, exc, traceback):
        return self._manager.__exit__(exc_type, exc, traceback)


class FileClaimRegistry:
    """Cross-process leases for cooperative workers within one project."""

    def __init__(self, factory, project_id, *, authorize=_no_authorization_required):
        self.store = TaskStore(factory, project_id, authorize=authorize)

    def acquire(self, owner, paths, *, seconds=3600):
        identifier(owner)
        paths = _sequence(paths, branch_relative)
        store = self.store
        if any(not within(path, ["work/staging"]) for path in paths):
            raise ValueError("worker leases may only claim branch-local staging paths")
        lifecycle_lock = f"{store.prefix}/{LIFECYCLE_LOCK}"
        with workspace_lock(store.factory.root, lifecycle_lock, store.authorize), \
                workspace_lock(store.factory.root, store.lock, store.authorize) as task_lock_token:
            store.factory.ensure_active(store.project_id)
            store._validate_paths(paths, writing=True)
            for path in paths:
                store.authorize(f"{store.prefix}/{path}")
            work, claims, links, events = store._read()
            claims = _active(claims)
            links = {key: value for key, value in links.items() if value in claims}
            lease = _claim(claims, owner, paths, seconds)
            store._save(work, claims, links, events, lock_token=task_lock_token)
        return lease

    @contextmanager
    def hold(self, lease):
        """Hold lifecycle + registry locks for a cooperative standalone file writer."""
        store = self.store
        lifecycle_lock = f"{store.prefix}/{LIFECYCLE_LOCK}"
        with workspace_lock(store.factory.root, lifecycle_lock, store.authorize), \
                workspace_lock(store.factory.root, store.lock, store.authorize) as task_lock_token:
            store.factory.ensure_active(store.project_id)
            _, claims, links, _ = store._read()
            if (not isinstance(lease, FileLease) or _active(claims).get(lease.lease_id) != lease
                    or lease.lease_id in links.values()):
                raise ValueError("lease is stale or managed by a work transition")
            if any(not within(path, ["work/staging"]) for path in lease.paths):
                raise ValueError("worker leases may only claim branch-local staging paths")
            store._validate_paths(lease.paths, writing=True)
            for path in lease.paths:
                store.authorize(f"{store.prefix}/{path}")
            yield lease.paths
            if lease.expires_at <= time.time():
                raise ValueError("writer lease expired during the protected operation")

    def release(self, lease):
        store = self.store
        lifecycle_lock = f"{store.prefix}/{LIFECYCLE_LOCK}"
        with workspace_lock(store.factory.root, lifecycle_lock, store.authorize), \
                workspace_lock(store.factory.root, store.lock, store.authorize) as task_lock_token:
            store.factory.ensure_active(store.project_id)
            work, claims, links, events = store._read()
            if (not isinstance(lease, FileLease) or _active(claims).get(lease.lease_id) != lease
                    or lease.lease_id in links.values()):
                raise ValueError("lease is stale or managed by a work transition")
            del claims[lease.lease_id]
            store._save(work, claims, links, events, lock_token=task_lock_token)


# Mark the exact context-manager factory so runtime adapters reject other duck-typed guards.
