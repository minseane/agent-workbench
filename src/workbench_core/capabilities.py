"""Capability claims with evidence specific to the kind being observed."""
from dataclasses import dataclass
from enum import StrEnum

from .projects import safe_text


class CapabilityKind(StrEnum):
    PLUGIN = "plugin"
    MCP = "mcp"
    CLI = "cli"
    SKILL = "skill"
    HOST = "host"
    AGENT = "agent"


class CapabilityStatus(StrEnum):
    DECLARED = "DECLARED"
    CONFIGURED = "CONFIGURED"
    AVAILABLE = "AVAILABLE"
    UNAVAILABLE = "UNAVAILABLE"
    UNKNOWN = "UNKNOWN"


class VerificationLevel(StrEnum):
    DECLARATION = "declaration"
    CONFIGURATION = "configuration"
    VERSION_PROBE = "version_probe"
    HANDSHAKE = "handshake"
    NATIVE_INVOCATION = "native_invocation"
    TASK_TEST = "task_test"


PROBES = {
    CapabilityKind.PLUGIN: {VerificationLevel.NATIVE_INVOCATION, VerificationLevel.TASK_TEST},
    CapabilityKind.MCP: {VerificationLevel.HANDSHAKE, VerificationLevel.NATIVE_INVOCATION,
                         VerificationLevel.TASK_TEST},
    CapabilityKind.CLI: {VerificationLevel.VERSION_PROBE, VerificationLevel.NATIVE_INVOCATION,
                         VerificationLevel.TASK_TEST},
    CapabilityKind.SKILL: {VerificationLevel.NATIVE_INVOCATION, VerificationLevel.TASK_TEST},
    CapabilityKind.HOST: {VerificationLevel.VERSION_PROBE, VerificationLevel.HANDSHAKE,
                          VerificationLevel.NATIVE_INVOCATION, VerificationLevel.TASK_TEST},
    CapabilityKind.AGENT: {VerificationLevel.NATIVE_INVOCATION, VerificationLevel.TASK_TEST},
}


@dataclass(frozen=True)
class Capability:
    name: str
    kind: CapabilityKind
    configured: bool = False
    enabled: bool | None = None
    verification: VerificationLevel = VerificationLevel.DECLARATION
    observed: bool | None = None
    evidence: str | None = None
    host: str | None = None
    unknown: bool = False

    def __post_init__(self):
        safe_text(self.name, limit=200)
        kind = CapabilityKind(self.kind)
        level = VerificationLevel(self.verification)
        for value in (self.enabled, self.observed):
            if value is not None and type(value) is not bool:
                raise ValueError("capability observation flags must be booleans")
        if type(self.configured) is not bool or type(self.unknown) is not bool:
            raise ValueError("configured and unknown must be booleans")
        if self.host is not None:
            safe_text(self.host, limit=80)
        if self.observed is not None:
            if level not in PROBES[kind]:
                raise ValueError("verification cannot establish this capability kind")
            safe_text(self.evidence, limit=300)
        elif level not in (VerificationLevel.DECLARATION, VerificationLevel.CONFIGURATION):
            raise ValueError("probe level requires an observed outcome")
        if self.evidence is not None:
            safe_text(self.evidence, limit=300)
        if self.enabled is False and self.observed is True:
            raise ValueError("disabled capability cannot have a current positive observation")
        object.__setattr__(self, "kind", kind)
        object.__setattr__(self, "verification", level)

    @property
    def status(self):
        if self.unknown:
            return CapabilityStatus.UNKNOWN
        if self.enabled is False or self.observed is False:
            return CapabilityStatus.UNAVAILABLE
        if self.observed is True:
            return CapabilityStatus.AVAILABLE
        if self.kind == CapabilityKind.MCP:
            return CapabilityStatus.UNKNOWN
        if self.configured or self.enabled is True or self.verification == VerificationLevel.CONFIGURATION:
            return CapabilityStatus.CONFIGURED
        return CapabilityStatus.DECLARED

    @property
    def native_invocation_verified(self):
        return self.observed is True and self.verification in {
            VerificationLevel.NATIVE_INVOCATION, VerificationLevel.TASK_TEST,
        }



class CapabilityRegistry:
    """In-memory capability snapshot keyed by kind, name and optional host."""

    def __init__(self, capabilities=()):
        self._items = {}
        for capability in capabilities:
            if not isinstance(capability, Capability):
                raise ValueError("registry entries must be Capability records")
            key = (capability.kind, capability.name.casefold(),
                   capability.host.casefold() if capability.host else None)
            if key in self._items:
                raise ValueError("duplicate capability identity")
            self._items[key] = capability

    def get(self, kind, name, host=None):
        kind = CapabilityKind(kind)
        safe_text(name, limit=200)
        if host is not None:
            safe_text(host, limit=80)
            key = (kind, name.casefold(), host.casefold())
            if key not in self._items:
                raise KeyError(f"capability not found: {kind}:{name}@{host}")
            return self._items[key]
        matches = [value for key, value in self._items.items()
                   if key[0] == kind and key[1] == name.casefold()]
        if len(matches) != 1:
            raise KeyError(f"capability identity is missing or ambiguous: {kind}:{name}")
        return matches[0]

    def require(self, required, *, host=None):
        resolved = []
        for value in required:
            if not isinstance(value, str) or ":" not in value:
                raise ValueError("required capability must use kind:name syntax")
            kind, name = value.split(":", 1)
            capability = self.get(kind, name, host)
            if capability.status != CapabilityStatus.AVAILABLE:
                raise ValueError(f"required capability is not verified available: {value}")
            resolved.append(capability)
        return tuple(resolved)

    def snapshot(self):
        return tuple(sorted(self._items.values(),
                            key=lambda item: (item.kind.value, item.name.casefold(),
                                              (item.host or "").casefold())))
