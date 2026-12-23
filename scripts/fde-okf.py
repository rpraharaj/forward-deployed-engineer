#!/usr/bin/env python3
"""Validate, index, and report on OKF v0.3 FDE engagement workspaces.

Zero third-party dependencies (Python 3.10+ standard library only).
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import sys

RESERVED_FILENAMES = {"index.md", "log.md"}
NON_CONCEPT_NAMES = {"STATUS.md", "repo-guide.md", "README.md", "AGENTS.md", "CLAUDE.md", "SKILL.md"}
RFC3339_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}(?:[Tt ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:[Zz]|[+-]\d{2}:\d{2}))?$"
)
LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)#\s]+)(?:#[^)\s]+)?\)")
SECRET_PATTERNS = [
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b")),
    ("generic-secret", re.compile(r"(?i)\b(?:api_key|secret_key|password|bearer)\s*[:=]\s*['\"]?[A-Za-z0-9_\-./+=]{16,}['\"]?")),
]


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def _strip_comment(line: str) -> str:
    in_quote = None
    for idx, ch in enumerate(line):
        if ch in ("'", '"'):
            if in_quote is None:
                in_quote = ch
            elif in_quote == ch:
                in_quote = None
        elif ch == "#" and in_quote is None and (idx == 0 or line[idx - 1].isspace()):
            return line[:idx].rstrip()
    return line.rstrip()


def _parse_inline(raw: str):
    text = raw.strip()
    if not text or text in ("null", "~"):
        return None
    if text.startswith("[") and text.endswith("]"):
        inner = text[1:-1].strip()
        if not inner:
            return []
        return [_parse_inline(part) for part in _split_csv(inner)]
    if text.startswith("{") and text.endswith("}"):
        inner = text[1:-1].strip()
        result = {}
        if not inner:
            return result
        for part in _split_csv(inner):
            if ":" in part:
                k, v = part.split(":", 1)
                result[k.strip()] = _parse_inline(v)
        return result
    return _unquote(text)


def _split_csv(text: str) -> list[str]:
    parts, current, quote, depth = [], [], None, 0
    for ch in text:
        if ch in ("'", '"'):
            if quote is None:
                quote = ch
            elif quote == ch:
                quote = None
            current.append(ch)
        elif quote is None and ch in "[{":
            depth += 1
            current.append(ch)
        elif quote is None and ch in "]}":
            depth = max(0, depth - 1)
            current.append(ch)
        elif quote is None and depth == 0 and ch == ",":
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(ch)
    if current:
        parts.append("".join(current).strip())
    return parts


def parse_frontmatter(text: str) -> tuple[dict | None, str, list[str]]:
    """Parse a practical YAML 1.2 subset used by OKF v0.3 frontmatter."""
    errors: list[str] = []
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text, errors
    end = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end = idx
            break
    if end is None:
        return None, text, ["Unclosed YAML frontmatter delimiter '---'"]

    raw_lines = lines[1:end]
    body = "\n".join(lines[end + 1 :])
    data: dict = {}
    i = 0
    while i < len(raw_lines):
        cleaned = _strip_comment(raw_lines[i])
        if not cleaned.strip():
            i += 1
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        if indent != 0 or ":" not in cleaned:
            errors.append(f"Unexpected frontmatter line {i + 2}: {raw_lines[i]}")
            i += 1
            continue
        key, rest = cleaned.split(":", 1)
        key = key.strip()
        rest = rest.strip()
        if key in data:
            errors.append(f"Duplicate frontmatter key '{key}'")
        if rest:
            data[key] = _parse_inline(rest)
            i += 1
            continue
        # Block mapping or sequence
        i += 1
        block_lines = []
        while i < len(raw_lines):
            sub = _strip_comment(raw_lines[i])
            if not sub.strip():
                i += 1
                continue
            sub_indent = len(sub) - len(sub.lstrip(" "))
            if sub_indent == 0:
                break
            block_lines.append((sub_indent, sub.strip()))
            i += 1
        if not block_lines:
            data[key] = None
        elif block_lines[0][1].startswith("- "):
            items = []
            current_obj = None
            for _, item_text in block_lines:
                if item_text.startswith("- "):
                    payload = item_text[2:].strip()
                    if payload.startswith("{") and payload.endswith("}"):
                        items.append(_parse_inline(payload))
                        current_obj = None
                    elif ":" in payload:
                        k, v = payload.split(":", 1)
                        current_obj = {k.strip(): _parse_inline(v)}
                        items.append(current_obj)
                    else:
                        items.append(_parse_inline(payload))
                        current_obj = None
                elif ":" in item_text and current_obj is not None:
                    k, v = item_text.split(":", 1)
                    current_obj[k.strip()] = _parse_inline(v)
            data[key] = items
        else:
            mapping = {}
            for _, entry in block_lines:
                if ":" in entry:
                    k, v = entry.split(":", 1)
                    mapping[k.strip()] = _parse_inline(v)
            data[key] = mapping
    return data, body, errors


def parse_rfc3339(value: str | None) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    raw = value.strip()
    if not RFC3339_RE.match(raw):
        return None
    if len(raw) == 10:
        return datetime.fromisoformat(raw + "T00:00:00+00:00")
    if raw.endswith(("Z", "z")):
        raw = raw[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(raw)
    except ValueError:
        return None


def compute_trust_tier(meta: dict) -> str:
    """Compute OKF v0.3 trust tier using only current verifications (at >= generated.at)."""
    generated = meta.get("generated")
    gen_at = parse_rfc3339(generated.get("at")) if isinstance(generated, dict) else None
    verified = meta.get("verified")
    if not isinstance(verified, list) or not verified:
        return "unverified"
    best = "unverified"
    for entry in verified:
        if not isinstance(entry, dict):
            continue
        by = str(entry.get("by") or "")
        at = parse_rfc3339(entry.get("at"))
        if gen_at is not None and (at is None or at < gen_at):
            continue
        if by.startswith("human:"):
            return "human-reviewed"
        if by:
            best = "machine-confirmed"
    return best


def iter_markdown(workspace: Path) -> list[Path]:
    files = []
    for path in sorted(workspace.rglob("*.md")):
        rel_parts = path.relative_to(workspace).parts
        if any(part.startswith(".") for part in rel_parts):
            continue
        files.append(path)
    return files


def check_git_drift(workspace: Path, revision: str) -> str | None:
    if not revision or "no repository" in revision.lower() or "@" not in revision:
        return None
    sha = revision.rsplit("@", 1)[1].strip()
    if not re.fullmatch(r"[0-9a-fA-F]{6,40}", sha):
        return None
    repo_root = workspace.parent if workspace.name == ".fde" else workspace
    try:
        res = subprocess.run(
            ["git", "rev-list", "--count", f"{sha}..HEAD"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if res.returncode != 0:
        return None
    count = res.stdout.strip()
    if count.isdigit() and int(count) > 0:
        return f"{count} commits behind HEAD"
    return None


def inspect_workspace(workspace: Path) -> tuple[list[dict], list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    concepts: list[dict] = []
    now = datetime.now(timezone.utc)

    for path in iter_markdown(workspace):
        rel = path.relative_to(workspace).as_posix()
        text = path.read_text(encoding="utf-8")
        meta, body, fm_errors = parse_frontmatter(text)
        for err in fm_errors:
            errors.append(f"{rel}: {err}")

        if path.name == "log.md":
            if meta is not None:
                warnings.append(f"{rel}: OKF v0.3 log.md should not have frontmatter")
            continue

        if path.name == "index.md":
            if rel == "index.md" and (not meta or not meta.get("okf_version")):
                warnings.append("index.md: missing okf_version frontmatter (recommended '0.3')")
            continue

        if meta is None or not meta.get("type"):
            if path.name not in NON_CONCEPT_NAMES:
                warnings.append(f"{rel}: missing OKF frontmatter 'type' (skipped by OKF consumers)")
            continue

        concept_type = str(meta["type"]).strip()
        title = str(meta.get("title") or path.stem.replace("-", " ").title())
        desc = str(meta.get("description") or "")
        status = str(meta.get("status") or "draft")
        trust = compute_trust_tier(meta)

        # Timestamp checks
        gen = meta.get("generated")
        if isinstance(gen, dict) and gen.get("at") and parse_rfc3339(gen.get("at")) is None:
            errors.append(f"{rel}: invalid RFC 3339 timestamp in generated.at ({gen.get('at')})")

        stale_raw = meta.get("stale_after")
        is_stale = False
        if stale_raw:
            stale_dt = parse_rfc3339(str(stale_raw))
            if stale_dt is None:
                errors.append(f"{rel}: malformed stale_after timestamp ({stale_raw})")
            elif now >= stale_dt:
                is_stale = True
                warnings.append(f"{rel}: concept is stale (stale_after {stale_raw})")

        # Superseded check
        sup = meta.get("superseded_by")
        if sup:
            target = (workspace / sup.lstrip("/")) if str(sup).startswith("/") else (path.parent / str(sup))
            if not target.exists():
                warnings.append(f"{rel}: superseded_by target not found ({sup})")

        # Relative link check inside bundle
        for link in LINK_RE.findall(body):
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", link):
                continue
            target = (workspace / link.lstrip("/")) if link.startswith("/") else (path.parent / link)
            if not target.exists():
                warnings.append(f"{rel}: broken bundle link ({link})")

        # Secret hygiene scan
        for label, pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"{rel}: potential secret detected ({label})")

        unverified_count = len(re.findall(r"\[unverified\b", body, re.IGNORECASE))
        drift = check_git_drift(workspace, str(meta.get("x-fde-source-revision") or ""))
        if drift:
            warnings.append(f"{rel}: source revision is {drift}")

        concepts.append({
            "path": rel,
            "type": concept_type,
            "title": title,
            "description": desc,
            "status": status,
            "trust": trust,
            "stale": is_stale,
            "unverified_claims": unverified_count,
            "drift": drift or "current",
        })

    return concepts, errors, warnings


def build_index(workspace: Path, concepts: list[dict]) -> str:
    root_index = workspace / "index.md"
    frontmatter = (
        "---\n"
        'okf_version: "0.3"\n'
        f"title: {workspace.resolve().name} Knowledge Bundle\n"
        "description: Forward deployed engineering engagement artifacts, decisions, and evidence.\n"
        'license: "Proprietary — Internal Use Only"\n'
        "---\n\n"
    )
    if root_index.is_file():
        raw = root_index.read_text(encoding="utf-8")
        lines = raw.splitlines()
        if lines and lines[0].strip() == "---":
            for idx in range(1, len(lines)):
                if lines[idx].strip() == "---":
                    frontmatter = "\n".join(lines[: idx + 1]) + "\n\n"
                    break

    groups: dict[str, list[dict]] = {}
    for item in concepts:
        parent = Path(item["path"]).parent.as_posix()
        group = "Core Artifacts" if parent == "." else parent.replace("-", " ").title()
        groups.setdefault(group, []).append(item)

    sections = ["# Engagement Knowledge Index\n"]
    for group in sorted(groups, key=lambda g: (g != "Core Artifacts", g)):
        sections.append(f"## {group}\n")
        for item in sorted(groups[group], key=lambda x: x["path"]):
            summary = f" — {item['description']}" if item["description"] else ""
            badge = f" `{item['type']}` · `{item['status']}` · `{item['trust']}`"
            sections.append(f"- [{item['title']}](./{item['path']}){summary}{badge}")
        sections.append("")
    return frontmatter + "\n".join(sections).rstrip() + "\n"


def cmd_init(args: argparse.Namespace) -> int:
    ws = args.workspace.expanduser().resolve()
    ws.mkdir(parents=True, exist_ok=True)
    index_path = ws / "index.md"
    if not index_path.exists():
        index_path.write_text(
            "---\n"
            'okf_version: "0.3"\n'
            f'title: "{args.title}"\n'
            f'description: "{args.description}"\n'
            f'license: "{args.license}"\n'
            "---\n\n"
            "# Engagement Knowledge Index\n\n"
            "Run `fde-okf.py index <workspace> --write` after adding artifacts.\n",
            encoding="utf-8",
        )
    log_path = ws / "log.md"
    if not log_path.exists():
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        log_path.write_text(
            f"# Engagement Update Log\n\n## {today}\n\n- **Init**: Initialized OKF v0.3 engagement bundle.\n",
            encoding="utf-8",
        )
    print(f"Initialized OKF v0.3 workspace at {ws}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    ws = args.workspace.expanduser().resolve()
    if not ws.is_dir():
        print(f"Workspace not found: {ws}", file=sys.stderr)
        return 1
    concepts, errors, warnings = inspect_workspace(ws)
    print(f"Scanned {len(concepts)} OKF concept(s) in {ws}")
    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}", file=sys.stderr)
    if errors or (args.strict and warnings):
        return 1
    print("OKF v0.3 validation passed.")
    return 0


def cmd_index(args: argparse.Namespace) -> int:
    ws = args.workspace.expanduser().resolve()
    if not ws.is_dir():
        print(f"Workspace not found: {ws}", file=sys.stderr)
        return 1
    concepts, _, _ = inspect_workspace(ws)
    rendered = build_index(ws, concepts)
    if args.write:
        (ws / "index.md").write_text(rendered, encoding="utf-8")
        print(f"Updated {ws / 'index.md'} with {len(concepts)} concept(s).")
    else:
        print(rendered)
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    ws = args.workspace.expanduser().resolve()
    if not ws.is_dir():
        print(f"Workspace not found: {ws}", file=sys.stderr)
        return 1
    concepts, errors, warnings = inspect_workspace(ws)
    print("| Artifact | Type | Status | Trust Tier | Stale | Unverified Claims | Drift |")
    print("|---|---|---|---|---|---:|---|")
    for c in concepts:
        stale = "YES" if c["stale"] else "no"
        print(
            f"| {c['path']} | {c['type']} | {c['status']} | {c['trust']} | "
            f"{stale} | {c['unverified_claims']} | {c['drift']} |"
        )
    print(f"\nTotals: {len(concepts)} concepts, {len(warnings)} warnings, {len(errors)} errors.")
    return 1 if errors else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize index.md and log.md for an OKF v0.3 workspace")
    p_init.add_argument("workspace", type=Path)
    p_init.add_argument("--title", default="FDE Engagement Workspace")
    p_init.add_argument("--description", default="Artifacts, architecture notes, and decisions for an FDE engagement.")
    p_init.add_argument("--license", default="Proprietary — Customer Confidential")
    p_init.set_defaults(func=cmd_init)

    p_val = sub.add_parser("validate", help="Validate OKF v0.3 conformance, freshness, links, and secret hygiene")
    p_val.add_argument("workspace", type=Path)
    p_val.add_argument("--strict", action="store_true", help="Exit nonzero on warnings as well as errors")
    p_val.set_defaults(func=cmd_validate)

    p_idx = sub.add_parser("index", help="Preview or write root index.md while preserving frontmatter")
    p_idx.add_argument("workspace", type=Path)
    p_idx.add_argument("--write", action="store_true", help="Write generated index.md to the workspace")
    p_idx.set_defaults(func=cmd_index)

    p_rep = sub.add_parser("report", help="Print a Markdown health table of trust tiers, staleness, and unverified claims")
    p_rep.add_argument("workspace", type=Path)
    p_rep.set_defaults(func=cmd_report)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
