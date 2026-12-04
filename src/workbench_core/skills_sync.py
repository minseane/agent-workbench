"""Stdlib-only sync utility for curated external skill packs into local_catalog/."""
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import stat
import urllib.parse
import urllib.request
import uuid
import zipfile

from .layout import detect_layout
from .ledger import _lock
from .paths import HEX, is_junction, json_bytes, read_json, relative, safe_path

_MAX_ARCHIVE_BYTES = 50 * 1024 * 1024
_MAX_EXTRACTED_BYTES = 100 * 1024 * 1024
_MAX_ARCHIVE_FILES = 2000
_MAX_PATH_DEPTH = 12
_UNSAFE_URL_CHARS = frozenset(" \t\r\n\0'\"<>")
_ALLOWED_REDIRECT_HOSTS = frozenset({
    "github.com",
    "codeload.github.com",
    "objects.githubusercontent.com",
    "release-assets.githubusercontent.com",
})


class _SafeGitHubRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Enforce HTTPS and allowlisted GitHub hosts across every HTTP redirect."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        resolved = urllib.parse.urljoin(req.full_url, newurl)
        _validate_archive_url(resolved, allow_codeload=True)
        return super().redirect_request(req, fp, code, msg, headers, resolved)


def _sanitize_archive_url(url):
    parsed = urllib.parse.urlsplit(url)
    host = (parsed.hostname or "").lower()
    return urllib.parse.urlunsplit((parsed.scheme, host, parsed.path, "", ""))


def _validate_archive_url(url, *, allow_codeload=False):
    if not isinstance(url, str) or any(ch in _UNSAFE_URL_CHARS for ch in url):
        raise ValueError("unsafe archive URL")
    parsed = urllib.parse.urlsplit(url)
    host = (parsed.hostname or "").lower()
    allowed_hosts = _ALLOWED_REDIRECT_HOSTS if allow_codeload else {"github.com", "codeload.github.com"}
    if parsed.scheme != "https" or host not in allowed_hosts or parsed.port not in {None, 443}:
        raise ValueError("disallowed archive host or scheme")
    return url


def load_curated_sources(root):
    """Validate and return curated_skill_sources.json entries."""
    layout = detect_layout(root)
    data = read_json(root, layout.curated_sources_path)
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("curated_skill_sources.json schema_version must be 1")
    sources = data.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ValueError("curated_skill_sources.json must define a non-empty sources list")
    seen = set()
    validated = []
    for entry in sources:
        if not isinstance(entry, dict):
            raise ValueError("curated source entry must be an object")
        for key in ("id", "repo", "url", "ref", "license"):
            val = entry.get(key)
            if not isinstance(val, str) or not val.strip():
                raise ValueError(f"curated source entry missing non-empty {key!r}")
        if type(entry.get("vendored")) is not bool:
            raise ValueError(f"curated source {entry['id']!r} vendored field must be boolean")
        sid = entry["id"].strip()
        if sid in seen:
            raise ValueError(f"duplicate curated source id: {sid}")
        seen.add(sid)
        url = entry["url"].strip()
        if not url.startswith("https://github.com/") or any(ch in _UNSAFE_URL_CHARS for ch in url):
            raise ValueError(f"curated source URL must start with https://github.com/: {sid}")
        if "commit" in entry and entry["commit"] is not None:
            commit = entry["commit"]
            if not isinstance(commit, str) or not commit.strip() or any(ch in _UNSAFE_URL_CHARS for ch in commit):
                raise ValueError(f"invalid commit revision for curated source {sid}")
        if "sha256" in entry and entry["sha256"] is not None:
            if not isinstance(entry["sha256"], str) or not HEX.fullmatch(entry["sha256"]):
                raise ValueError(f"invalid sha256 digest for curated source {sid}")
        validated.append(dict(entry))
    return validated


def list_curated_sources(root):
    """Return all curated external skill sources with archive URLs sanitized."""
    layout = detect_layout(root)
    sources = []
    for entry in load_curated_sources(root):
        row = dict(entry)
        if isinstance(row.get("archive_url"), str) and row["archive_url"].strip():
            row["archive_url"] = _sanitize_archive_url(_validate_archive_url(row["archive_url"]))
        sources.append(row)
    return {
        "status": "OK",
        "sources_path": layout.curated_sources_path,
        "count": len(sources),
        "sources": sources,
    }


def _archive_url(entry):
    explicit = entry.get("archive_url")
    if explicit is not None:
        return _validate_archive_url(explicit)
    repo = entry["repo"].strip().strip("/")
    ref = entry["ref"].strip()
    commit = (entry.get("commit") or "").strip()
    if any(ch in _UNSAFE_URL_CHARS for ch in repo + ref + commit) or "/" not in repo:
        raise ValueError(f"invalid repo/ref for {entry['id']}")
    if commit:
        return _validate_archive_url(f"https://github.com/{repo}/archive/{commit}.zip")
    return _validate_archive_url(f"https://github.com/{repo}/archive/refs/heads/{ref}.zip")


def _strip_common_root(names):
    top_segments = {name.split("/", 1)[0] for name in names if name and not name.endswith("/")}
    return next(iter(top_segments)) if len(top_segments) == 1 else None


def _make_inherited_temp_dir(parent, prefix):
    """Create a unique staging directory inheriting parent NTFS ACLs and POSIX umask."""
    parent_path = Path(parent)
    while True:
        candidate = parent_path / f"{prefix}{uuid.uuid4().hex[:12]}"
        try:
            candidate.mkdir(mode=0o755)
            return candidate
        except FileExistsError:
            continue


def _recover_orphaned_backup(backup_dir, target_dir):
    """Recover a real backup directory left by an interrupted swap, rejecting links/reparse points."""
    try:
        binfo = backup_dir.lstat()
    except FileNotFoundError:
        return
    if (backup_dir.is_symlink()
            or stat.S_ISLNK(binfo.st_mode)
            or is_junction(backup_dir)
            or getattr(binfo, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
            or not stat.S_ISDIR(binfo.st_mode)):
        raise ValueError(f"unsafe sync backup entry rejected: {backup_dir.name}")
    if not target_dir.exists() and not target_dir.is_symlink():
        os.replace(backup_dir, target_dir)


def _default_urlopen(url, timeout=30):
    _validate_archive_url(url)
    opener = urllib.request.build_opener(_SafeGitHubRedirectHandler)
    return opener.open(url, timeout=timeout)


def sync_curated_source(root, source_id, *, dry_run=False, urlopen_fn=None):
    """Download and atomically replace local_catalog/<source_id>/ with lock & rollback safety."""
    root_path = Path(root).resolve(strict=True)
    layout = detect_layout(root_path)
    sources = {entry["id"]: entry for entry in load_curated_sources(root_path)}
    entry = sources.get(source_id)
    if entry is None:
        raise ValueError(f"unknown curated skill source: {source_id!r}")
    if any(ch in _UNSAFE_URL_CHARS or ch in {"/", "\\", "."} for ch in source_id):
        raise ValueError(f"invalid curated source id: {source_id!r}")

    archive_url = _archive_url(entry)
    safe_archive_url = _sanitize_archive_url(archive_url)
    target_rel = f"{layout.local_catalog_dir}/{source_id}"
    if dry_run:
        return {
            "status": "DRY_RUN",
            "activation": "DRY_RUN_STAGED_ONLY",
            "source_id": source_id,
            "repo": entry["repo"],
            "ref": entry["ref"],
            "commit": entry.get("commit"),
            "license": entry["license"],
            "vendored": entry["vendored"],
            "archive_url": safe_archive_url,
            "target": target_rel,
        }

    base_catalog = safe_path(root_path, layout.local_catalog_dir)
    base_catalog.mkdir(parents=True, exist_ok=True)
    target_dir = safe_path(root_path, target_rel)
    lock_path = base_catalog / f".sync-{source_id}.lock"
    backup_dir = base_catalog / f".backup-{source_id}.tmp"

    # Recover any orphaned backup left by an interrupted swap under lock BEFORE any network call.
    with lock_path.open("a+b", buffering=0) as pre_lock_stream, _lock(pre_lock_stream):
        _recover_orphaned_backup(backup_dir, target_dir)

    opener = urlopen_fn or _default_urlopen
    with opener(archive_url, timeout=30) as response:
        payload = response.read(_MAX_ARCHIVE_BYTES + 1)
    if len(payload) > _MAX_ARCHIVE_BYTES:
        raise ValueError(f"archive exceeds {_MAX_ARCHIVE_BYTES} byte limit")

    actual_archive_sha = hashlib.sha256(payload).hexdigest()
    expected_archive_sha = entry.get("sha256")
    if expected_archive_sha and actual_archive_sha != expected_archive_sha.lower():
        raise ValueError(f"archive SHA-256 mismatch for {source_id}")

    with lock_path.open("a+b", buffering=0) as lock_stream, _lock(lock_stream):
        # Re-check orphaned backup under the swap lock before mutating target_dir.
        _recover_orphaned_backup(backup_dir, target_dir)

        staging_dir = _make_inherited_temp_dir(base_catalog, f".sync-{source_id}-")
        file_hashes = {}
        seen_casefolded = set()
        extracted_bytes = 0
        moved_backup = False
        try:
            with zipfile.ZipFile(io.BytesIO(payload)) as archive:
                infos = [info for info in archive.infolist() if not info.is_dir()]
                if len(infos) > _MAX_ARCHIVE_FILES:
                    raise ValueError(f"archive file count exceeds {_MAX_ARCHIVE_FILES} limit")
                if not infos:
                    raise ValueError("archive contains no extractable files")
                prefix = _strip_common_root([info.filename.replace("\\", "/") for info in infos])
                for info in infos:
                    mode = (info.external_attr >> 16) & 0o170000
                    if stat.S_ISLNK(mode):
                        raise ValueError(f"symlink entry rejected in zip archive: {info.filename}")
                    raw_name = info.filename.replace("\\", "/").lstrip("/")
                    if prefix and raw_name.startswith(prefix + "/"):
                        raw_name = raw_name[len(prefix) + 1:]
                    if not raw_name:
                        continue
                    rel = relative(raw_name)
                    if len(rel.parts) > _MAX_PATH_DEPTH:
                        raise ValueError(f"archive entry exceeds max path depth: {rel.as_posix()}")
                    rel_posix = rel.as_posix()
                    folded = rel_posix.casefold()
                    if folded == "local_sync_manifest.json":
                        raise ValueError("archive contains reserved LOCAL_SYNC_MANIFEST.json entry")
                    if folded in seen_casefolded:
                        raise ValueError(f"archive contains duplicate or case-colliding path: {rel_posix}")
                    seen_casefolded.add(folded)
                    extracted_bytes += info.file_size
                    if extracted_bytes > _MAX_EXTRACTED_BYTES:
                        raise ValueError("extracted archive size exceeds limit")
                    data = archive.read(info)
                    dest = staging_dir.joinpath(*rel.parts)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(data)
                    file_hashes[rel_posix] = hashlib.sha256(data).hexdigest()

            if not file_hashes:
                raise ValueError("archive contains no extractable files")

            manifest = {
                "schema_version": 1,
                "source_id": source_id,
                "repo": entry["repo"],
                "ref": entry["ref"],
                "commit": entry.get("commit"),
                "archive_sha256": actual_archive_sha,
                "license": entry["license"],
                "archive_url": safe_archive_url,
                "file_count": len(file_hashes),
                "files": dict(sorted(file_hashes.items())),
            }
            (staging_dir / "LOCAL_SYNC_MANIFEST.json").write_bytes(json_bytes(manifest))

            if target_dir.exists():
                if backup_dir.exists():
                    shutil.rmtree(backup_dir)
                os.replace(target_dir, backup_dir)
                moved_backup = True
            os.replace(staging_dir, target_dir)
            if moved_backup and backup_dir.exists():
                shutil.rmtree(backup_dir, ignore_errors=True)
        except Exception as exc:
            if moved_backup and backup_dir.exists() and not target_dir.exists():
                try:
                    os.replace(backup_dir, target_dir)
                except OSError as rb_exc:
                    raise RuntimeError(
                        f"sync failed and rollback left prior catalog in {backup_dir}: {rb_exc}"
                    ) from exc
            if staging_dir.exists():
                shutil.rmtree(staging_dir, ignore_errors=True)
            raise

    return {
        "status": "SYNCED",
        "activation": "STAGED_ONLY_NOT_AUTO_ROUTED",
        "source_id": source_id,
        "repo": entry["repo"],
        "ref": entry["ref"],
        "commit": entry.get("commit"),
        "archive_sha256": actual_archive_sha,
        "license": entry["license"],
        "target": target_rel,
        "file_count": len(file_hashes),
    }
