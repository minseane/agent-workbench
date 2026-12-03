"""Portable workspace paths and readback primitives."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess

HEX = re.compile(r"[0-9a-fA-F]{64}\Z")


def is_junction(path):
    """Return True if path is a Windows directory junction (Python 3.11+ compatible)."""
    candidate = Path(path)
    if hasattr(candidate, "is_junction"):
        return candidate.is_junction()
    if os.name == "nt":
        try:
            info = candidate.lstat()
        except OSError:
            return False
        return bool(getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT) and not stat.S_ISLNK(info.st_mode)
    return False

def digest(data):
    return hashlib.sha256(data).hexdigest()

def relative(value):
    if not isinstance(value, str) or not value:
        raise ValueError("expected a workspace-relative path")
    value = value.replace("\\", "/")
    parts = value.split("/")
    if any(
        not part or part in {".", ".."} or part.endswith((" ", "."))
        or re.search(r'[:<>|"*?\x00-\x1f]', part)
        or re.fullmatch(r"(?i)(CON|PRN|AUX|NUL|COM[0-9¹²³]|LPT[0-9¹²³])(?:\..*)?", part)
        for part in parts
    ):
        raise ValueError(f"unsafe relative path: {value!r}")
    return PurePosixPath(*parts)

def within(path, roots):
    path = relative(path)
    normalized_roots = [relative(root) for root in roots]
    if os.name == "nt":
        path = PurePosixPath(path.as_posix().casefold())
        normalized_roots = [PurePosixPath(root.as_posix().casefold()) for root in normalized_roots]
    return any(path.is_relative_to(root) for root in normalized_roots)

def safe_path(root, path):
    root = Path(root).resolve(strict=True)
    cursor = root
    for part in relative(path).parts:
        cursor = cursor / part
        if cursor.is_symlink() or is_junction(cursor):
            raise ValueError(f"symlink or junction rejected: {path}")
    if not cursor.resolve().is_relative_to(root):
        raise ValueError(f"path escapes workspace: {path}")
    return cursor

def stable_read(root, path, expected=None):
    first = safe_path(root, path).read_bytes()
    checksum = digest(first)
    if expected is not None and (not HEX.fullmatch(expected) or checksum != expected.lower()):
        raise ValueError(f"hash mismatch: {path}")
    second = safe_path(root, path).read_bytes()
    if second != first:
        raise ValueError(f"hash drift during read: {path}")
    return second, checksum

def read_json(root, path):
    return json.loads(safe_path(root, path).read_text(encoding="utf-8-sig"))

def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def _has_library_dirs(path):
    return (path / "02_SKILL_LIBRARY/local_catalog").is_dir() and (path / "02_SKILL_LIBRARY/source_archives").is_dir()


def _is_clean_dir(path):
    return (
        path.is_absolute()
        and path.is_dir()
        and not any(part.is_symlink() or is_junction(part) for part in (path, *path.parents))
    )


def resolve_library_root(root):
    """Resolve immutable skill library root, falling back via git common dir for worktrees."""
    root_path = Path(root).resolve(strict=True)
    if _has_library_dirs(root_path):
        return root_path

    env_root = os.environ.get("WORKBENCH_LIBRARY_ROOT")
    if env_root:
        candidate = Path(env_root)
        if _is_clean_dir(candidate):
            resolved = candidate.resolve(strict=True)
            if _has_library_dirs(resolved):
                return resolved

    try:
        proc = subprocess.run(
            ["git", "-C", str(root_path), "rev-parse", "--path-format=absolute", "--git-common-dir"],
            shell=False,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return root_path

    if proc.returncode == 0 and proc.stdout.strip():
        common_dir = Path(proc.stdout.strip())
        if common_dir.is_dir():
            candidate = common_dir.resolve(strict=True).parent
            if _is_clean_dir(candidate) and _has_library_dirs(candidate):
                return candidate
    return root_path
