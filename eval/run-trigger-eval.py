#!/usr/bin/env python3
"""Trigger discrimination eval. Same prompt as CONTRIBUTING.md.

Judges: grok --single (default) or claude -p (--judge claude).
Skills are presented only as name+description; no SKILL.md bodies, no tools.

    python3 eval/run-trigger-eval.py
    python3 eval/run-trigger-eval.py --judge claude --out eval/trigger-results-claude.json
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
QUERIES = Path(__file__).resolve().parent / "trigger-queries.json"
SKILL_GLOB = "fde-*/skills/*/SKILL.md"
KNOWN = set()


def load_skills() -> str:
    lines = []
    KNOWN.clear()
    for f in sorted(ROOT.glob(SKILL_GLOB)):
        source = f.read_text(encoding="utf-8").splitlines()
        label = f.relative_to(ROOT)
        if not source or source[0] != "---":
            raise ValueError(f"{label}: missing YAML frontmatter")
        try:
            end = source.index("---", 1)
        except ValueError as exc:
            raise ValueError(f"{label}: missing YAML frontmatter closing delimiter") from exc
        try:
            metadata = yaml.safe_load("\n".join(source[1:end]))
        except yaml.YAMLError as exc:
            raise ValueError(f"{label}: invalid YAML frontmatter") from exc
        if not isinstance(metadata, dict):
            raise ValueError(f"{label}: frontmatter must be a mapping")
        name, desc = metadata.get("name"), metadata.get("description")
        if not isinstance(name, str) or name != f.parent.name:
            raise ValueError(f"{label}: name must match the skill directory")
        if not isinstance(desc, str) or not desc.strip():
            raise ValueError(f"{label}: description must be a nonempty string")
        if name in KNOWN:
            raise ValueError(f"{label}: duplicate skill name {name}")
        KNOWN.add(name)
        lines.append(f"- {name}: {' '.join(desc.split())}")
    if not lines:
        raise ValueError("No skills found")
    return "\n".join(lines)


def build_prompt(skills: str, query: str) -> str:
    return (
        "You are a coding agent. These skills are available:\n\n"
        f"{skills}\n\n"
        "A user says:\n"
        f'"{query}"\n\n'
        "Which skill(s) would you invoke? Reply with ONLY skill names, "
        "comma-separated, most relevant first (max 2). If none apply, "
        "reply exactly NONE. No explanation."
    )


def parse_reply(raw: str) -> list[str]:
    """Require the answer format requested by build_prompt; never guess from prose."""
    text = re.sub(r"[*`]", "", raw).strip()
    if text.upper() == "NONE":
        return []
    picked = [part.strip() for part in text.split(",")]
    if not 1 <= len(picked) <= 2 or len(set(picked)) != len(picked):
        raise ValueError("Judge must return at most two distinct skill names or NONE")
    if any(name not in KNOWN for name in picked):
        raise ValueError("Judge returned an empty, unknown, or malformed answer")
    return picked


def ask_grok(prompt: str) -> tuple[str, str]:
    proc = subprocess.run(
        [
            "grok",
            "--single",
            prompt,
            "--output-format",
            "plain",
            "--disallowed-tools",
            "run_terminal_command,read_file,search_replace,write,grep,list_dir,"
            "web_search,web_fetch,spawn_subagent,use_tool,open_page,image_gen",
        ],
        cwd=tempfile.gettempdir(),
        capture_output=True,
        text=True,
        timeout=180,
        check=True,
    )
    stdout = proc.stdout or ""
    return stdout, stdout


def ask_claude(prompt: str) -> tuple[str, str]:
    # Bare: no skills, no CLAUDE.md, no tools. Description list is the only context.
    proc = subprocess.run(
        [
            "claude",
            "-p",
            prompt,
            "--bare",
            "--output-format",
            "text",
            "--disallowed-tools",
            "Bash,Read,Edit,Write,Glob,Grep,WebSearch,WebFetch,Agent,Skill",
        ],
        cwd=tempfile.gettempdir(),
        capture_output=True,
        text=True,
        timeout=180,
        env=os.environ.copy(),
        check=True,
    )
    stdout = proc.stdout or ""
    return stdout, stdout


def ask(skills: str, query: str, judge: str) -> tuple[str, list[str]]:
    prompt = build_prompt(skills, query)
    if judge == "claude":
        raw, stdout = ask_claude(prompt)
    else:
        raw, stdout = ask_grok(prompt)
    return raw, parse_reply(stdout)


def score_item(kind: str, item: dict, picked: list[str]) -> dict:
    expect = item.get("expect") or []
    accept_second = item.get("accept_second") or []
    first = picked[0] if picked else None
    if not expect:
        verdict = "pass" if not picked else "fail"
    elif "then" in item:
        verdict = "pass" if first in expect and picked[1:] == [item["then"]] else "fail"
    elif first in expect:
        verdict = "pass"
    else:
        verdict = "acceptable" if first in accept_second else "fail"
    return {
        "id": item["id"],
        "kind": kind,
        "query": item["query"],
        "expect": expect + ([item["then"]] if "then" in item else []),
        "picked": picked,
        "verdict": verdict,
        "note": item.get("note", ""),
    }


def revision():
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, timeout=5,
                              check=True, text=True, capture_output=True).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def publish(out, results, overwrite):
    # Keep a partial write invisible. Hard-link publication refuses a concurrent writer.
    with tempfile.NamedTemporaryFile(mode="w", dir=out.parent, delete=False,
                                     encoding="utf-8") as stream:
        temp = Path(stream.name)
        try:
            json.dump(results, stream, indent=2)
            stream.write("\n")
            stream.close()
            if overwrite:
                temp.replace(out)
            else:
                os.link(temp, out)
        finally:
            temp.unlink(missing_ok=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Trigger discrimination eval")
    ap.add_argument(
        "--judge",
        choices=("grok", "claude"),
        default="grok",
        help="grok --single (default) or claude -p. Claude needs a working Anthropic path.",
    )
    ap.add_argument("--out", type=Path, help="Output JSON (default: timestamped file in eval/runs)")
    ap.add_argument("--overwrite", action="store_true", help="Replace an explicit result after a complete run")
    ap.add_argument("--model-version", default="unknown",
                    help="Record the judge model/version configured externally, without changing it")
    args = ap.parse_args()
    if args.overwrite and not args.out:
        ap.error("--overwrite requires --out")
    started = datetime.now(timezone.utc)
    runs = ROOT / "eval/runs"
    out = args.out or runs / f"{args.judge}-{started:%Y%m%dT%H%M%S%fZ}.json"
    if out.is_symlink() or out.suffix != ".json":
        ap.error("Choose a regular JSON result path")
    target = out.resolve()
    if (target.is_relative_to((ROOT / "eval").resolve()) and target.exists()
            and not target.is_relative_to(runs.resolve())):
        ap.error("Existing evaluation fixtures and archived results are protected. Choose a new output.")
    if out.exists() and (not args.overwrite or not out.is_file()):
        ap.error(f"Output exists: {out}. Use a new path or --overwrite for a previous run.")
    if out.exists():
        try:
            previous = json.loads(out.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            ap.error("Cannot verify previous result file")
        if not isinstance(previous, list) or any(
            not isinstance(row, dict) or "verdict" not in row or "id" not in row for row in previous
        ):
            ap.error("--overwrite is only for previous trigger results")
    if args.out is None:
        runs.mkdir(exist_ok=True)
    if not out.parent.is_dir():
        ap.error(f"Missing output directory: {out.parent}")
    query_bytes = QUERIES.read_bytes()
    spec = json.loads(query_bytes)
    try:
        skills = load_skills()
    except (OSError, ValueError) as exc:
        ap.error(str(exc))
    jobs = []
    for kind in ("positives", "negatives", "collisions", "regressions"):
        for item in spec[kind]:
            jobs.append((kind, item))

    if not jobs:
        ap.error("Empty query suite")
    run = {
        "started_utc": started.isoformat(), "model_version": args.model_version,
        "revision": revision(), "planned": len(jobs),
        "queries_sha256": hashlib.sha256(query_bytes).hexdigest(),
        "catalog_sha256": hashlib.sha256(skills.encode()).hexdigest(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    print(f"Checking {args.judge} with the first of {len(jobs)} cases…", flush=True)

    def run_one(pair):
        kind, item = pair
        try:
            raw, picked = ask(skills, item["query"], args.judge)
            row = score_item(kind, item, picked)
            row["raw"] = raw.strip()[:400]
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            # Never include subprocess arguments, output or environment in errors.
            if isinstance(exc, subprocess.CalledProcessError):
                note = f"Judge exited with status {exc.returncode}"
            elif isinstance(exc, subprocess.TimeoutExpired):
                note = "Judge timed out"
            elif isinstance(exc, FileNotFoundError):
                note = "Judge executable unavailable"
            else:
                note = "Invalid judge reply" if isinstance(exc, ValueError) else type(exc).__name__
            row = score_item(kind, item, [])
            row.update(verdict="error", note=note, raw="")
        row.update(judge=args.judge, run=run)
        print(f"{row['id']} {row['verdict']}: {row['picked'] or ['NONE']}", flush=True)
        return row

    # A wrong but well-formed first answer is a scoring failure, not an outage.
    results = [run_one(jobs[0])]
    if results[0]["verdict"] == "error":
        print("Judge probe failed. Remaining cases were not run.", file=sys.stderr)
    else:
        with ThreadPoolExecutor(max_workers=4) as pool:
            results.extend(pool.map(run_one, jobs[1:]))
    results.sort(key=lambda r: r["id"])
    run["completed"] = len(results)
    if out.exists() and any(r["verdict"] == "error" for r in results):
        print("Judge error. Preserved existing output.", file=sys.stderr)
        return 1
    try:
        publish(out, results, args.overwrite)
    except OSError as exc:
        print(f"Unable to write {out}: {exc}", file=sys.stderr)
        return 1

    by = {}
    for r in results:
        by.setdefault(r["kind"], []).append(r)

    def tally(rows, include_acceptable=True):
        p = sum(1 for r in rows if r["verdict"] == "pass")
        a = sum(1 for r in rows if r["verdict"] == "acceptable")
        f = sum(1 for r in rows if r["verdict"] == "fail")
        e = sum(1 for r in rows if r["verdict"] == "error")
        n = len(rows)
        first_ok = p + (a if include_acceptable else 0)
        return n, p, a, f, e, first_ok

    print("\n=== SUMMARY ===")
    for kind, rows in by.items():
        n, p, a, f, e, first_ok = tally(rows, include_acceptable=(kind != "positives"))
        # positives: intended first only; acceptable only for collisions/R10
        if kind == "positives":
            print(f"{kind}: {p}/{n} first-choice  fail={f} error={e}")
        else:
            print(f"{kind}: {first_ok}/{n} ok (pass={p} acceptable={a} fail={f} error={e})")

    fails = [r for r in results if r["verdict"] in ("fail", "error")]
    if fails:
        print("\n=== FAILURES ===")
        for r in fails:
            print(f"{r['id']} expect={r['expect'] or ['NONE']} got={r['picked'] or ['NONE']}")
            print(f"  {r['query']}")
            if r["verdict"] == "error":
                print(f"  {r['note']}")
    print(f"\nWrote {out}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
