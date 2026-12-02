"""Read selected bytes and requested local documentation from approved roots."""
from pathlib import Path, PurePosixPath
import re
from urllib.parse import unquote

from .paths import HEX, relative, resolve_library_root, stable_read, within

LINK = re.compile(r"(?<!!)\[[^\]\n]+\]\(\s*(?:<([^>\n]+)>|([^\s)\n]+))(?:\s+\"[^\"\n]*\")?\s*\)")
INLINE_PATH = re.compile(r"(?<!\x60)\x60([^\x60\s]+)\x60(?!\x60)")
LINK_DEF = re.compile(r"^[ ]{0,3}\[[^\]\n]+\]:[ \t]*(?:<([^>\n]+)>|([^\s\n]+))", re.MULTILINE)
REF_TYPES = {".md", ".txt", ".rst", ".adoc", ".markdown"}

def _link_paths(data):
    text = data.decode("utf-8-sig")
    fenced = None
    visible = []
    for line in text.splitlines():
        marker = re.match(r"^[ ]{0,3}(\x60{3,}|~{3,})(.*)$", line)
        if fenced:
            if marker and marker[1][0] == fenced[0] and len(marker[1]) >= len(fenced) and not marker[2].strip():
                fenced = None
            continue
        if marker:
            fenced = marker[1]
        elif not line.startswith(("    ", "\t")):
            visible.append(line)
    text = re.sub(r"<!--.*?-->", "", "\n".join(visible), flags=re.DOTALL)
    inline = INLINE_PATH.findall(text)
    prose = re.sub(r"\x60+[^\x60]*\x60+", "", text)
    targets = inline + [first or second for pattern in (LINK, LINK_DEF) for first, second in pattern.findall(prose)]
    found = set()
    for value in targets:
        target = unquote(value.split("#", 1)[0]).removeprefix("./")
        try:
            found.add(relative(target).as_posix())
        except ValueError:
            continue
    return found

def load(root, selection, *, approved_roots, references=(), contract=None):
    if selection["status"] not in {"selected", "canonical"} or selection.get("route_enabled") is False:
        raise ValueError("Skill is not an enabled selection")
    path = relative(selection["path"])
    expected = selection["sha256"]
    if path.name != "SKILL.md" or not isinstance(expected, str) or not HEX.fullmatch(expected):
        raise ValueError("invalid Skill path or hash")

    def check(artifact):
        if not within(artifact, approved_roots) or (contract and not contract.allows(artifact)):
            raise ValueError(f"path is outside approved read scope: {artifact}")

    check(path.as_posix())
    read_root = root
    if path.as_posix().startswith(("02_SKILL_LIBRARY/local_catalog/", "skills/local_catalog/")) and not (Path(root) / path.as_posix()).is_file():
        read_root = resolve_library_root(root)
    data, checksum = stable_read(read_root, path.as_posix(), expected)
    requested = sorted({relative(ref.removeprefix("./")).as_posix() for ref in references})
    links = _link_paths(data) if requested else set()
    loaded = []
    for ref in requested:
        if ref not in links or PurePosixPath(ref).suffix.lower() not in REF_TYPES:
            raise ValueError(f"reference is not an approved linked document: {ref}")
        full = (path.parent / ref).as_posix()
        check(full)
        ref_data, ref_hash = stable_read(read_root, full)
        loaded.append({"path":full, "sha256":ref_hash, "bytes":ref_data})
    return {"path":path.as_posix(), "sha256":checksum, "bytes":data, "references":loaded, "status":"read"}
