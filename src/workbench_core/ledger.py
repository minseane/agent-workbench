"""Append-only process-safe JSONL for cooperating Workbench processes."""
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import stat
import time
from uuid import uuid4

from .models import TOKEN
from .paths import HEX, digest, relative

TYPES = {"selected","read","invoked","task_tested","verified","failed","feedback"}
CODES = {
    "", "ROUTING_MISS","WRONG_SKILL","ANTI_TRIGGER_MISSED","HOST_UNSUPPORTED","LOADER_FAILURE",
    "STALE_REGISTRY","DUPLICATE_SKILL","UNNECESSARY_LOAD","SKILL_CONFLICT","INTEGRATOR_FAILURE",
    "VERIFICATION_FAILURE","IMPROVEMENT_CANDIDATE","INPUT_FAILURE",
}
OUTCOMES = {"PASS","FAIL","HOLD","RECORDED","OBSERVED"}
SENSITIVE = re.compile(
    r"(?i)(?:(?:api[-_]?key|secret(?:[-_]?key)?|password|access[-_]?token|private[-_]?key)[\"']?\s*[:=]\s*\S+|"
    r"\bbearer\s+(?:(?=[A-Za-z0-9._\-+/=]*[0-9._\-+/=])[A-Za-z0-9._\-+/=]{8,}|[A-Za-z0-9._\-+/=]{16,})|"
    r"gh[pousr]_[A-Za-z0-9_]{8,}|sk-[A-Za-z0-9]{8,}|"
    r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)

def _serialize(event):
    return json.dumps(event, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

@contextmanager
def _lock(stream):
    info = os.fstat(stream.fileno())
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("ledger requires a regular file without hardlink aliases")
    if os.name == "nt":
        import msvcrt
        for attempt in range(100):
            stream.seek(0)
            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                if attempt == 99:
                    raise
                time.sleep(0.05)
        try:
            yield
        finally:
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(stream, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)

def _read(stream):
    stream.seek(0)
    rows = []
    previous = None
    for line in stream:
        try:
            event = json.loads(line)
            entry_hash = event.pop("event_hash")
            if not line.endswith(b"\n") or event["previous_hash"] != previous or digest(_serialize(event)) != entry_hash:
                raise ValueError("invalid link")
            event["event_hash"] = entry_hash
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            raise ValueError("ledger chain is invalid") from exc
        rows.append(event)
        previous = entry_hash
    return rows

class Ledger:
    def __init__(self, path):
        self.path = Path(path)

    def read(self):
        try:
            stream = self.path.open("rb", buffering=0)
        except FileNotFoundError:
            return []
        with stream, _lock(stream):
            return _read(stream)

    def append(self, event, *, job_id, skill_id, host, source, version, content_hash,
               evidence, outcome, notes="", observation=None, evidence_hash=None, contract_hash=None):
        values = (job_id, skill_id, host, source, version)
        if event not in TYPES or not all(isinstance(v, str) and TOKEN.fullmatch(v) for v in values):
            raise ValueError("invalid ledger type or identifier")
        evidence = relative(evidence).as_posix()
        if any(SENSITIVE.search(value) for value in (*values, evidence)) or notes not in CODES:
            raise ValueError("ledger accepts sanitized identifiers, paths and classification codes only")
        if not isinstance(content_hash,str) or not HEX.fullmatch(content_hash) or outcome not in OUTCOMES:
            raise ValueError("invalid ledger hash or outcome")
        for label, checksum in (("evidence", evidence_hash), ("contract", contract_hash)):
            if checksum is not None and (not isinstance(checksum, str) or not HEX.fullmatch(checksum)):
                raise ValueError(f"invalid {label} hash")
        if event in {"invoked", "task_tested", "verified"}:
            expected = {"invoked":"native-observed","task_tested":"task-observed","verified":"output-contract"}[event]
            required_outcomes = {"invoked":{"OBSERVED"}, "task_tested":{"PASS","FAIL"}, "verified":{"PASS"}}
            if observation != expected or evidence_hash is None or outcome not in required_outcomes[event]:
                raise ValueError(f"{event} requires typed, hash-bound evidence")
        elif observation is not None:
            raise ValueError("unexpected observation on ledger event")
        with self.path.open("a+b", buffering=0) as stream, _lock(stream):
            rows = _read(stream)
            identity = (job_id, skill_id, host, source, version, content_hash.lower(), contract_hash)
            prior = [row for row in rows if tuple(row.get(key) for key in
                     ("job_id","skill_id","host","source","version","content_hash","contract_hash")) == identity]
            prerequisite = {"read":"selected","invoked":"read","task_tested":"read","verified":"read"}.get(event)
            if prerequisite and not any(row["event"] == prerequisite for row in prior):
                raise ValueError(f"{event} requires a prior {prerequisite} event")
            entry = dict(event=event, event_id=str(uuid4()), timestamp_utc=datetime.now(timezone.utc).isoformat(),
                         job_id=job_id, skill_id=skill_id, host=host, source=source, version=version,
                         content_hash=content_hash.lower(), evidence=evidence, evidence_hash=evidence_hash,
                         observation=observation, outcome=outcome, notes=notes, contract_hash=contract_hash,
                         previous_hash=rows[-1]["event_hash"] if rows else None)
            entry["event_hash"] = digest(_serialize(entry))
            row = _serialize(entry) + b"\n"
            stream.seek(0, os.SEEK_END)
            if stream.write(row) != len(row):
                raise OSError("short append")
            os.fsync(stream.fileno())
        return entry
