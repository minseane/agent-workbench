"""Job scope and explicit side-effect approvals."""
from dataclasses import dataclass, fields
import re

from .paths import HEX, relative, within


class _FrozenDict(dict):
    """Immutable dict subclass compatible with dataclasses.asdict() and json.dumps()."""

    def __init__(self, *args, **kwargs):
        if getattr(self, "_frozen", False):
            raise TypeError("JOB mapping is immutable")
        super().__init__(*args, **kwargs)
        object.__setattr__(self, "_frozen", True)

    def _readonly(self, *_args, **_kwargs):
        raise TypeError("JOB mapping is immutable")

    __setitem__ = __delitem__ = pop = popitem = clear = update = setdefault = __ior__ = _readonly

    def __copy__(self):
        return dict(self)

    def __deepcopy__(self, memo):
        return dict(self)

TOKEN = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.:@-]{0,127}\Z")

def _text(value):
    return isinstance(value, str) and bool(value.strip())

def _strings(values):
    return isinstance(values, (tuple, list)) and all(_text(item) for item in values)

@dataclass(frozen=True)
class Job:
    job_id: str
    objective: str
    intent: str
    project: str
    scope: str
    inputs: list
    allowed_reads: list
    allowed_writes: list
    forbidden_side_effects: list
    risk: str
    constraints: list
    outputs: list
    acceptance_criteria: list
    required_capabilities: list
    approval_gates: dict
    integrator: str

    def __post_init__(self):
        for name in ("job_id", "objective", "intent", "project", "scope", "risk", "integrator"):
            if not _text(getattr(self, name)):
                raise ValueError(f"empty or invalid JOB field: {name}")
        if not TOKEN.fullmatch(self.job_id):
            raise ValueError("JOB identifier contains invalid characters")
        for name in ("allowed_reads","allowed_writes","forbidden_side_effects",
                     "constraints","acceptance_criteria","required_capabilities"):
            values = getattr(self, name)
            if not _strings(values):
                raise ValueError(f"invalid JOB list: {name}")
            object.__setattr__(self, name, tuple(values))
        for path in self.allowed_reads + self.allowed_writes:
            relative(path)
        if not self.acceptance_criteria:
            raise ValueError("JOB needs acceptance criteria")
        if not isinstance(self.approval_gates, dict) or any(
            not _text(key) or status not in ("APPROVED", "PENDING", "DENIED")
            for key, status in self.approval_gates.items()
        ):
            raise ValueError("invalid JOB approval gates")
        for name in ("inputs", "outputs"):
            entries = getattr(self, name)
            if not isinstance(entries, list):
                raise ValueError(f"invalid JOB artifact list: {name}")
            seen = set()
            for entry in entries:
                if not isinstance(entry, dict) or set(entry) != {"path", "sha256"}:
                    raise ValueError(f"invalid JOB artifact: {name}")
                path = relative(entry["path"]).as_posix().casefold()
                if path in seen or not isinstance(entry["sha256"], str) or not HEX.fullmatch(entry["sha256"]):
                    raise ValueError(f"duplicate artifact path or invalid SHA-256: {name}")
                seen.add(path)
            object.__setattr__(self, name, tuple(_FrozenDict(entry) for entry in entries))
        object.__setattr__(self, "approval_gates", _FrozenDict(self.approval_gates))

    @classmethod
    def from_dict(cls, value):
        if not isinstance(value, dict) or set(value) != {field.name for field in fields(cls)}:
            raise ValueError("JOB contract fields differ from schema")
        return cls(**value)

    def allows(self, path, *, write=False, gate=None, effect="file"):
        if effect in self.forbidden_side_effects or effect != "file":
            return False
        if write and self.approval_gates.get(gate) != "APPROVED":
            return False
        try:
            return within(path, self.allowed_writes if write else self.allowed_reads)
        except ValueError:
            return False
