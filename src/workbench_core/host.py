"""Evidence-backed ADE (Agentic Development Environment) adapters.

Core owns the local Skill catalogue and hash-checked loader. ADE adapters
describe native discovery/invocation capabilities and compliance level; they
must not gate Core's ability to select and read a catalogue Skill.
"""
from dataclasses import dataclass

from datetime import date, datetime
import os
from pathlib import Path
import re

from .layout import detect_layout
from .ledger import SENSITIVE
from .paths import read_json

CONFIG = "03_CAPABILITY_ROUTING/config"
MCP_HANDSHAKES = frozenset({"UNTESTED", "PROTOCOL_OK", "VERIFIED", "FAILED", "DISABLED"})
MCP_SOURCES = frozenset({"user_config", "plugin"})
MCP_TYPES = frozenset({"stdio", "streamable_http", "http", "sse", "plugin_mcp"})
CLI_VERSION_STATUSES = frozenset({"OBSERVED", "NOT_FOUND_OR_FAILED"})
CLI_ROLES = frozenset({"agent_runtime", "system_base", "domain_utility"})
_ISO_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}(?:T.+)?\Z")
_SHA256_HEX_RE = re.compile(r"[0-9a-f]{64}\Z")
COMPLIANCE_LEVELS = frozenset({
    "NATIVE", "ADAPTER_BACKED", "INSTRUCTION_BACKED", "REFERENCE_ONLY", "LEGACY_BRIDGE",
})


@dataclass(frozen=True)
class Host:
    id: str
    runtime: str
    version: str | None
    verified: tuple[str, ...]
    declared: tuple[str, ...]
    unknown: tuple[str, ...]
    evidence: tuple[str, ...]
    unavailable: tuple[str, ...] = ()
    compliance_level: str = "ADAPTER_BACKED"
    skill_dirs: tuple[str, ...] = ()
    subagent_format: str | None = None
    evidence_provenance: str = "STATIC_HISTORICAL_PROFILE"
    historical_verified: tuple[str, ...] = ()

    def __post_init__(self):
        if self.compliance_level not in COMPLIANCE_LEVELS:
            raise ValueError(f"invalid ADE compliance_level: {self.compliance_level}")

    def capability(self, name):
        """Return evidence level without conflating declaration and observation."""
        if name in self.verified:
            return "AVAILABLE"
        if name in self.unavailable:
            return "UNAVAILABLE"
        if name in self.declared:
            return "DECLARED"
        return "UNKNOWN"

    def assess(self, skill):
        """Assess host compatibility only; local catalogue access belongs to Core."""
        supported = skill.get("supported_hosts")
        if supported is not None and self.id not in supported:
            return "HOST_UNSUPPORTED"

        dependencies = skill.get("dependencies", [])
        dependency_states = [self.capability(dep) for dep in dependencies]
        if "UNAVAILABLE" in dependency_states:
            return "DEPENDENCY_UNAVAILABLE"
        if any(state != "AVAILABLE" for state in dependency_states):
            return "DEPENDENCY_UNKNOWN"

        # compatibility is free-text prerequisite metadata, not proof that a
        # host cannot read the Skill. Keep unresolved prerequisites distinct.
        if skill.get("compatibility") and not dependencies:
            return "SKILL_COMPATIBILITY_UNVERIFIED"
        return "AVAILABLE"


ADEProfile = Host


class Codex(Host):
    def __init__(self):
        super().__init__(
            "codex", "Codex CLI", "0.171.0", (),
            ("chatgpt-login", "144-global-skills-inventory",
             "skill:native-invoke", "skill:local-discovery", "worktree:native"),
            ("mcp:handshake", "subagent:delegation"),
            ("config/cli_registry.json", "https://learn.chatgpt.com/docs/build-skills"),
            ("feature:multi_agent_v2", "feature:runtime_agent_instances"),
            compliance_level="ADAPTER_BACKED",
            skill_dirs=(".agents/skills", "~/.codex/skills"),
            subagent_format=".codex/agents/<name>.toml",
        )


class Antigravity(Host):
    def __init__(self):
        super().__init__(
            "antigravity", "Antigravity IDE/CLI", "1.5.20",
            ("skill:native-invoke",),
            ("four-named-agent-roles", "13-global-skills-inventory",
             "skill:local-discovery"),
            ("mcp:handshake", "subagent:delegation"),
            ("config/cli_registry.json", "https://antigravity.google/docs/skills"),
            compliance_level="NATIVE",
            skill_dirs=(".agents/skills", "~/.gemini/config/skills"),
            subagent_format="builtin_and_define_subagent",
        )


class ClaudeCode(Host):
    def __init__(self):
        super().__init__(
            "claude-code", "Claude Code CLI", "2.1.332", (),
            ("skill:native-invoke", "skill:local-discovery", "worktree:native"),
            ("mcp:handshake", "subagent:delegation"),
            ("config/cli_registry.json", "config/mcp_registry.json"),
            compliance_level="ADAPTER_BACKED",
            skill_dirs=(".claude/skills", ".agents/skills", "~/.claude/skills"),
            subagent_format=".claude/agents/<name>.md",
        )


class OpenCode(Host):
    def __init__(self):
        super().__init__(
            "opencode", "OpenCode CLI", "2.4.3", (),
            ("skill:local-discovery",),
            ("skill:native-invoke", "mcp:handshake", "subagent:delegation"),
            ("config/cli_registry.json",),
            compliance_level="ADAPTER_BACKED",
            skill_dirs=(".agents/skills", ".opencode/skills"),
            subagent_format=".opencode/agents/<name>.md",
        )


class VSCode(Host):
    def __init__(self):
        super().__init__(
            "vscode", "VS Code", "1.148.0", (),
            ("skill:local-discovery", "agents-md:useAgentsMdFile"),
            ("skill:native-invoke", "mcp:handshake", "subagent:delegation"),
            ("config/cli_registry.json",),
            compliance_level="INSTRUCTION_BACKED",
            skill_dirs=(".github/skills", ".claude/skills", ".agents/skills"),
            subagent_format=".github/agents/<name>.agent.md",
        )


class Cursor(Host):
    def __init__(self):
        super().__init__(
            "cursor", "Cursor", None, (),
            ("skill:local-discovery",),
            ("skill:native-invoke", "mcp:handshake", "subagent:delegation"),
            ("config/cli_registry.json",),
            compliance_level="REFERENCE_ONLY",
            skill_dirs=(".agents/skills", ".cursor/skills"),
            subagent_format=".cursor/agents/<name>.md",
        )


class ChatGPT(Host):
    def __init__(self):
        super().__init__(
            "chatgpt", "ChatGPT", None, (),
            ("main-router-plugin", "design-plugin"),
            ("skill:local-read", "skill:local-discovery", "skill:native-invoke",
             "mcp:handshake", "subagent:delegation"),
            ("https://learn.chatgpt.com/docs/build-skills",),
            compliance_level="LEGACY_BRIDGE",
        )


ADAPTERS = {
    "antigravity": Antigravity,
    "claude-code": ClaudeCode,
    "codex": Codex,
    "opencode": OpenCode,
    "vscode": VSCode,
    "cursor": Cursor,
    "chatgpt": ChatGPT,
}


_ENV_HOST_MARKERS = (
    ("antigravity", ("ANTIGRAVITY_AGENT", "ANTIGRAVITY_SESSION", "AGY_SESSION_ID")),
    ("claude-code", ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")),
    ("codex", ("CODEX_CI", "CODEX_THREAD_ID", "CODEX_SANDBOX")),
    ("opencode", ("OPENCODE", "OPENCODE_SESSION")),
    ("cursor", ("CURSOR_TRACE_ID", "CURSOR_AGENT")),
)


def resolve_host(explicit_host=None, *, env=None):
    """Resolve active ADE host transparently without silent unspecified defaults."""
    if explicit_host is not None:
        if explicit_host not in ADAPTERS:
            raise ValueError(f"unsupported host: {explicit_host!r}")
        return explicit_host, "EXPLICIT_CLI"
    environ = os.environ if env is None else env
    raw_env_host = environ.get("WORKBENCH_HOST")
    if raw_env_host is not None and raw_env_host.strip():
        normalized = raw_env_host.strip().casefold()
        if normalized not in ADAPTERS:
            raise ValueError(f"invalid WORKBENCH_HOST: {raw_env_host!r}")
        return normalized, "ENV_WORKBENCH_HOST"
    for host_id, keys in _ENV_HOST_MARKERS:
        if any(str(environ.get(key, "")).strip() for key in keys):
            return host_id, "DETECTED_ENV"
    term_program = str(environ.get("TERM_PROGRAM", "")).strip().casefold()
    if str(environ.get("VSCODE_PID", "")).strip() or term_program == "vscode":
        return "vscode", "DETECTED_ENV"
    return "codex", "LEGACY_FALLBACK_UNSPECIFIED"


def adapter(name, root=None):
    profile = ADAPTERS[name]()
    if root is None:
        return profile
    root_path = Path(root)
    cfg_dir = detect_layout(root_path).config_dir
    if not (root_path / cfg_dir / "cli_registry.json").is_file():
        return profile

    tables = inventory(root_path, include_local=True)
    cli_rows = [
        row for row in tables["cli"].get("entries", [])
        if row.get("host") == name and row.get("role", "agent_runtime") == "agent_runtime"
    ]
    observed_version = None
    for row in cli_rows:
        if row.get("version_status") == "OBSERVED" and row.get("version"):
            observed_version = row["version"]
            break

    enabled_mcps = [
        row for row in tables["mcp"].get("entries", [])
        if row.get("host") == name and row.get("enabled")
    ]
    verified = []
    declared = list(profile.declared)
    for cap in profile.verified:
        if cap not in declared:
            declared.append(cap)
    unknown = list(profile.unknown)
    evidence = list(profile.evidence)
    if cli_rows:
        cli_ev = f"{cfg_dir}/cli_registry"
        if cli_ev not in evidence:
            evidence.append(cli_ev)
    if any(row.get("handshake") == "VERIFIED" for row in enabled_mcps):
        if "mcp:handshake" not in verified:
            verified.append("mcp:handshake")
        declared = [item for item in declared if item != "mcp:handshake"]
        unknown = [item for item in unknown if item != "mcp:handshake"]
        mcp_ev = f"{cfg_dir}/mcp_registry"
        if mcp_ev not in evidence:
            evidence.append(mcp_ev)
    elif any(row.get("handshake") == "PROTOCOL_OK" for row in enabled_mcps):
        if "mcp:handshake" not in verified and "mcp:handshake" not in declared:
            declared.append("mcp:handshake")
        unknown = [item for item in unknown if item != "mcp:handshake"]
        mcp_ev = f"{cfg_dir}/mcp_registry"
        if mcp_ev not in evidence:
            evidence.append(mcp_ev)

    return Host(
        id=profile.id,
        runtime=profile.runtime,
        version=observed_version,
        verified=tuple(verified),
        declared=tuple(declared),
        unknown=tuple(unknown),
        evidence=tuple(evidence),
        unavailable=profile.unavailable,
        compliance_level=profile.compliance_level,
        skill_dirs=profile.skill_dirs,
        subagent_format=profile.subagent_format,
        evidence_provenance="LOCAL_INVENTORY_OVERLAY",
        historical_verified=profile.verified,
    )


def _valid_iso_date(value):
    if not isinstance(value, str) or not _ISO_DATE_RE.fullmatch(value):
        return False
    try:
        if "T" in value:
            datetime.fromisoformat(value)
        else:
            date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _validate_mcp_table(table):
    version = table.get("schema_version")
    if version not in {1, 2}:
        raise ValueError("unsupported mcp_registry schema_version")
    seen = set()
    computed = {}
    for entry in table["entries"]:
        host = entry.get("host")
        name = entry.get("name")
        if not isinstance(host, str) or not host or not isinstance(name, str) or not name:
            raise ValueError("mcp entry requires non-empty host and name")
        key = (host.casefold(), name.casefold())
        if key in seen:
            raise ValueError(f"duplicate mcp identity: {host}:{name}")
        seen.add(key)
        enabled = entry.get("enabled")
        if type(enabled) is not bool:
            raise ValueError(f"mcp enabled must be boolean: {host}:{name}")
        if entry.get("type") not in MCP_TYPES:
            raise ValueError(f"invalid mcp transport type {entry.get('type')!r}: {host}:{name}")
        handshake = entry.get("handshake")
        if handshake not in MCP_HANDSHAKES:
            raise ValueError("unexpected handshake claim in snapshot")
        if enabled is False and handshake in {"VERIFIED", "PROTOCOL_OK"}:
            raise ValueError(f"disabled mcp cannot claim {handshake}: {host}:{name}")
        evidence = entry.get("evidence")
        for text in (name, evidence):
            if isinstance(text, str) and SENSITIVE.search(text):
                raise ValueError("sensitive token-like text rejected in mcp inventory")
        if "identity_hash" in entry and entry["identity_hash"] is not None:
            id_hash = entry["identity_hash"]
            if not isinstance(id_hash, str) or not _SHA256_HEX_RE.fullmatch(id_hash):
                raise ValueError(f"invalid mcp identity_hash: {host}:{name}")
        if version >= 2:
            if entry.get("source") not in MCP_SOURCES:
                raise ValueError(f"invalid mcp source: {host}:{name}")
            if "verified_at" not in entry or "evidence" not in entry:
                raise ValueError(f"mcp v2 entry requires verified_at and evidence keys: {host}:{name}")
            verified_at = entry["verified_at"]
            if verified_at is not None and not _valid_iso_date(verified_at):
                raise ValueError(f"invalid verified_at date: {host}:{name}")
            if evidence is not None and (not isinstance(evidence, str) or not evidence.strip()):
                raise ValueError(f"invalid evidence string: {host}:{name}")
            if handshake in {"PROTOCOL_OK", "VERIFIED", "FAILED"} and (not verified_at or not evidence):
                raise ValueError(f"mcp handshake {handshake} requires verified_at and evidence: {host}:{name}")
        bucket = computed.setdefault(host, {"configured": 0, "enabled": 0, "disabled": 0})
        bucket["configured"] += 1
        bucket["enabled" if enabled else "disabled"] += 1
    if table.get("totals") != computed:
        raise ValueError("mcp totals do not reconcile with entries")


def _validate_plugin_table(table):
    if table.get("schema_version") != 1:
        raise ValueError("unsupported plugin_registry schema_version")
    seen = set()
    computed = {}
    for entry in table["entries"]:
        host = entry.get("host")
        name = entry.get("name")
        if not isinstance(host, str) or not host or not isinstance(name, str) or not name:
            raise ValueError("plugin entry requires non-empty host and name")
        key = (host.casefold(), name.casefold())
        if key in seen:
            raise ValueError(f"duplicate plugin identity: {host}:{name}")
        seen.add(key)
        enabled = entry.get("enabled")
        if type(enabled) is not bool:
            raise ValueError(f"plugin enabled must be boolean: {host}:{name}")
        decls = entry.get("declarations")
        if decls is not None and (not isinstance(decls, list) or not all(isinstance(d, str) and d for d in decls)):
            raise ValueError(f"plugin declarations must be non-empty strings: {host}:{name}")
        bucket = computed.setdefault(host, {"total": 0, "enabled": 0, "disabled": 0})
        bucket["total"] += 1
        bucket["enabled" if enabled else "disabled"] += 1
    totals = table.get("totals")
    if not isinstance(totals, dict) or set(totals) != set(computed):
        raise ValueError("plugin totals hosts do not match entries")
    for host, counts in computed.items():
        host_totals = totals.get(host)
        if not isinstance(host_totals, dict):
            raise ValueError(f"plugin totals missing dict for host: {host}")
        for k, v in counts.items():
            if host_totals.get(k) != v:
                raise ValueError(f"plugin totals mismatch on {host}.{k}: expected {v}, got {host_totals.get(k)}")


def _validate_cli_table(table):
    if table.get("schema_version") != 1:
        raise ValueError("unsupported cli_registry schema_version")
    seen = set()
    for entry in table["entries"]:
        host = entry.get("host")
        executable = entry.get("executable")
        if not isinstance(host, str) or not host or not isinstance(executable, str) or not executable:
            raise ValueError("cli entry requires non-empty host and executable")
        key = (host.casefold(), executable.casefold())
        if key in seen:
            raise ValueError(f"duplicate cli identity: {host}:{executable}")
        seen.add(key)
        status = entry.get("version_status")
        if status not in CLI_VERSION_STATUSES:
            raise ValueError(f"invalid cli version_status {status!r}: {host}:{executable}")
        version = entry.get("version")
        evidence = entry.get("evidence")
        if status == "OBSERVED" and (not isinstance(version, str) or not version.strip()
                                     or not isinstance(evidence, str) or not evidence.strip()):
            raise ValueError(f"OBSERVED cli requires non-empty version and evidence: {host}:{executable}")
        if status == "NOT_FOUND_OR_FAILED" and version is not None:
            raise ValueError(f"NOT_FOUND_OR_FAILED cli must have null version: {host}:{executable}")
        if "role" in entry:
            role = entry["role"]
            if not isinstance(role, str) or role not in CLI_ROLES:
                raise ValueError(f"invalid cli role {role!r}: {host}:{executable}")
        for text in (executable, evidence):
            if isinstance(text, str) and SENSITIVE.search(text):
                raise ValueError("sensitive token-like text rejected in cli inventory")


def _load_and_validate_inventory_table(root, kind, rel_path):
    table = read_json(root, rel_path)
    if kind == "plugin":
        for row in table.get("entries", []):
            source = row.get("declarations_source")
            if source:
                manifest = read_json(root, source)
                if (manifest["name"], manifest["version"]) != (row["name"], row["version"]):
                    raise ValueError("plugin declaration source identity differs")
                row["declarations"] = sorted(item.rsplit("/", 1)[-1] for item in manifest["skills"])
            elif row.get("declarations_manifest"):
                manifest = read_json(root, row["declarations_manifest"])
                row["declarations"] = sorted(manifest["skill_ids"])
    allowed = {
        "plugin": {"host", "name", "version", "enabled", "installed", "declarations",
                   "declarations_source", "declarations_manifest", "version_scope"},
        "mcp": {"host", "name", "type", "source", "enabled", "auth_kind",
                "handshake", "verified_at", "evidence", "identity_hash"},
        "cli": {"host", "executable", "version", "version_status", "evidence", "role"},
    }
    if set(table) - {"schema_version", "totals", "inventory_evidence", "entry_coverage", "entries"}:
        raise ValueError(f"unexpected snapshot record type: {kind}")
    if any(set(row) - allowed[kind] for row in table["entries"]):
        raise ValueError(f"unexpected or sensitive inventory field: {kind}")
    validators = {
        "plugin": _validate_plugin_table,
        "mcp": _validate_mcp_table,
        "cli": _validate_cli_table,
    }
    validators[kind](table)
    return table


def inventory(root, *, include_local=True):
    root_path = Path(root)
    cfg_dir = detect_layout(root_path).config_dir
    tables = {}
    for kind in ("plugin", "mcp", "cli"):
        baseline = _load_and_validate_inventory_table(root, kind, f"{cfg_dir}/{kind}_registry.json")
        local_rel = f"{cfg_dir}/{kind}_registry.local.json"
        if include_local and (root_path / local_rel).is_file():
            tables[kind] = _load_and_validate_inventory_table(root, kind, local_rel)
        else:
            tables[kind] = baseline
    return tables
