"""Read a bounded, inert subset of YAML frontmatter."""
import csv
import json
import re

KEY = re.compile(r"([A-Za-z][\w.-]*):(?:[ \t]+(.*)|$)")
FIELDS = ("name", "description", "license", "compatibility", "allowed-tools", "metadata")

def scalar(value):
    value = value.strip()
    if not value or value.startswith(("&", "*", "!", "{", "}", "[", "]", ">","|", "@", "\x60")):
        raise ValueError("unsupported scalar")
    if value.startswith('"'):
        parsed = json.loads(value)
        if not isinstance(parsed, str):
            raise ValueError("expected string")
        return parsed
    if value.startswith("'"):
        if not re.fullmatch(r"'(?:[^']|'')*'", value):
            raise ValueError("unterminated quoted string")
        return value[1:-1].replace("''", "'")
    for idx in range(len(value) - 1):
        if value[idx].isspace() and value[idx + 1] == "#":
            return value[:idx].strip()
    return value.strip()

def block(value, children):
    if value in {">", ">-", ">+", "|", "|-", "|+"}:
        if not children:
            raise ValueError("empty block")
        lines = [line.strip() for line in children]
        content = "\n".join(lines) if value.startswith("|") else " ".join(lines)
        return content if value.endswith("-") else content + "\n"
    return scalar(" ".join([value] + [line.strip() for line in children]))

def field(key, value, children):
    if key == "metadata":
        if value or not children:
            raise ValueError("expected a flat metadata map")
        result = {}
        for line in children:
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            entry = KEY.fullmatch(line.strip())
            if not entry or entry[1] in result:
                raise ValueError("invalid metadata key")
            result[entry[1]] = scalar(entry[2] or "")
        return result
    if key == "allowed-tools":
        if value.startswith("[") and value.endswith("]") and not children:
            return [scalar(item) for item in next(csv.reader([value[1:-1]], skipinitialspace=True))]
        if not value and children and all(line.strip().startswith("- ") for line in children):
            return [scalar(line.strip()[2:]) for line in children]
    return block(value, children)

_MAX_FRONTMATTER_BYTES = 65536


def parse(data):
    result = dict.fromkeys(FIELDS)
    issues = result["issues"] = []
    head_bytes = b"\n".join(data.splitlines()[:258])[:_MAX_FRONTMATTER_BYTES]
    lines = head_bytes.decode("utf-8-sig").splitlines()
    if not lines or lines[0].strip() != "---":
        issues.append("no_frontmatter")
    else:
        end = next((i for i, line in enumerate(lines[1:257], 1) if line.rstrip() == "---"), None)
        if end is None:
            issues.append("unclosed")
        else:
            seen = set()
            i = 1
            while i < end:
                line = lines[i]
                i += 1
                if not line.strip() or line.lstrip().startswith("#"):
                    continue
                entry = KEY.fullmatch(line)
                if entry is None:
                    issues.append(f"malformed_line:{i}")
                    continue
                children = []
                while i < end and (not lines[i].strip() or lines[i].startswith((" ", "\t"))):
                    children.append(lines[i])
                    i += 1
                while children and not children[-1].strip():
                    children.pop()
                key, value = entry.groups()
                if key not in FIELDS:
                    continue
                if key in seen:
                    issues.append(f"duplicate:{key}")
                    result[key] = None
                    continue
                seen.add(key)
                try:
                    result[key] = field(key, value or "", children)
                except (ValueError, csv.Error):
                    issues.append(f"malformed:{key}")
    issues.extend(f"missing:{key}" for key in FIELDS if result[key] is None)
    return result
