#!/usr/bin/env python3
"""Install FDE skills locally. No network, agent configuration or third-party packages."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
PACKS = sorted(p.name for p in ROOT.glob("fde-*") if (p / "skills").is_dir())
STARTER = {"fde-orient", "context-strategy", "repo-recon", "requirements-to-spec",
           "feasibility-probe", "trace-the-flow", "blast-radius", "stakeholder-brief"}
CORE_DISCOVERY = {"fde-orient", "access-and-onboarding", "ownership-map", "knowledge-interview",
                  "workflow-discovery", "use-case-selection", "requirements-to-spec",
                  "outcome-measurement", "adoption-plan", "stakeholder-brief",
                  "escalation-and-renegotiation"}
CORE_DISCOVERY_ONLY = {"workflow-discovery", "use-case-selection", "outcome-measurement", "adoption-plan"}
PROFILES = {
    "starter": ["fde-core"],
    "core-delivery": ["fde-core"],
    "core-discovery": ["fde-core"],
    "core": ["fde-core"],
    "enterprise": ["fde-core", "fde-data", "fde-platform", "fde-migration", "fde-operate"],
    "ai-delivery": ["fde-core", "fde-ai"],
    "full": PACKS,
}
MANIFEST = ".fde-install.json"
REFERENCE = re.compile(r"`((?:\.\./|references/)[\w./-]+\.md)`")


def catalog():
    skills = {}
    for pack in PACKS:
        for file in sorted((ROOT / pack / "skills").glob("*/SKILL.md")):
            name = file.parent.name
            if name in skills or name == "_shared":
                raise ValueError(f"Duplicate skill: {name}")
            skills[name] = file.parent
    return skills


def render(text, aliases):
    """Change skill identifiers, keeping artifact names and the source checkout intact."""
    if not aliases:
        return text
    for name, alias in aliases.items():
        text = text.replace(f"`{name}`", f"`{alias}`")
        text = text.replace(f"{name}/references/", f"{alias}/references/")
    if text.startswith("---\n"):
        header, body = text.split("\n---\n", 1)
        header = re.sub(r"(?<![\w-])[\w-]+(?![\w-])",
                        lambda m: aliases.get(m[0], m[0]), header)
        text = header + "\n---\n" + body
    return text


def snapshot(folder, aliases=None):
    """Fingerprint the complete tree, including extra files and empty directories."""
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f"File or symlink conflicts with {folder}")
    entries = []
    for file in sorted(folder.rglob("*")):
        if file.is_symlink():
            raise ValueError(f"Unexpected symlink: {file}")
        digest = None
        if file.is_file():
            data = file.read_bytes()
            if aliases and file.suffix == ".md":
                data = render(data.decode("utf-8"), aliases).encode("utf-8")
            digest = hashlib.sha256(data).hexdigest()
        elif not file.is_dir():
            raise ValueError(f"Unexpected entry: {file}")
        entries.append((file.relative_to(folder).as_posix(), file.stat().st_mode & 0o777, digest))
    return hashlib.sha256(json.dumps(entries).encode()).hexdigest()


def read_manifest(path, namespace):
    if path.is_symlink():
        raise ValueError(f"Unexpected symlink: {path}")
    if not path.exists():
        return {"schema": 1, "namespace": namespace, "folders": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(data, dict) or data.get("schema") != 1
            or not isinstance(data.get("folders"), dict)
            or not all(isinstance(v, dict) for v in data["folders"].values())):
        raise ValueError(f"Invalid FDE installation record: {path}")
    if data.get("namespace") != namespace:
        raise ValueError("Use the same --namespace setting as the existing installation")
    return data


def plan(dest, sources, record, aliases, args):
    pending = {}
    conflicts = []
    for name, src in sources.items():
        target = dest / name
        if target.is_relative_to(src.resolve()) or src.resolve().is_relative_to(target):
            raise ValueError(f"Destination overlaps source: {name}")
        if target.is_symlink():
            raise ValueError(f"Existing symlink conflicts with {name}")
        digest = snapshot(src, aliases)
        old = snapshot(target) if target.exists() else None
        if old == digest:
            continue
        previous = record["folders"].get(name, {})
        if old is not None and old != previous.get("sha256"):
            conflicts.append(f"{name} (local changes or unmanaged)")
            continue
        if old is not None and not (args.update or args.check or args.dry_run):
            conflicts.append(f"{name} (new version available, review --dry-run then use --update)")
            continue
        print(f"{'update' if old else 'add'} {name}")
        pack = src.parent.parent
        version = json.loads((pack / ".claude-plugin/plugin.json").read_text())["version"]
        record["folders"][name] = {"sha256": digest, "pack": pack.name, "version": version}
        pending[name] = (src, old)
    if conflicts:
        raise ValueError("Existing files conflict: " + ", ".join(conflicts) + ". Nothing installed.")
    return pending


def apply(dest, pending, record, aliases):
    # Stage outside skill discovery. Keep originals until the manifest is published.
    stage = Path(tempfile.mkdtemp(prefix=".fde-install-", dir=dest.parent))
    backup = stage / "originals"
    changed = []
    try:
        backup.mkdir()
        for name, (src, _) in pending.items():
            copy = stage / name
            shutil.copytree(src, copy, symlinks=True)
            if aliases:
                for file in copy.rglob("*.md"):
                    if file.is_symlink():
                        raise ValueError(f"Unexpected symlink: {file}")
                    file.write_bytes(render(file.read_bytes().decode("utf-8"), aliases).encode("utf-8"))
            if snapshot(copy) != record["folders"][name]["sha256"]:
                raise ValueError(f"Source changed while copying {name}")
        manifest = stage / MANIFEST
        manifest.write_text(json.dumps(record, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        for name, (_, old) in pending.items():
            target = dest / name
            if old is not None:
                if snapshot(target) != old:
                    raise ValueError(f"Destination changed during update: {target}")
                target.rename(backup / name)
            elif target.exists() or target.is_symlink():
                raise ValueError(f"New conflict during installation: {target}")
            changed.append(name)
            (stage / name).rename(target)
        manifest.replace(dest / MANIFEST)
    except BaseException:
        # If recovery itself fails, retain the staged originals for manual recovery.
        try:
            for name in reversed(changed):
                if not (stage / name).exists():
                    (dest / name).rename(stage / name)
                if (backup / name).exists():
                    (backup / name).rename(dest / name)
        except OSError as exc:
            raise OSError(f"Recovery incomplete. Inspect {stage}: {exc}") from exc
        shutil.rmtree(stage)
        raise
    shutil.rmtree(stage)


def run(args):
    skills = catalog()
    if args.find is not None:
        terms = args.find.casefold().split()
        if not terms:
            raise ValueError("Provide a search term")
        hits = 0
        for name, folder in sorted(skills.items()):
            pack = folder.parent.parent.name
            header = (folder / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
            summary = header.partition("description:")[2].strip().strip('"')
            if all(term in f"{name} {pack} {summary}".casefold() for term in terms):
                print(f"{pack}/{name}  {summary.split('. ')[0]}")
                hits += 1
        if not hits:
            print("No matches. Try a shorter term or use --list.")
        return int(not hits)
    if args.list:
        for name, packs in PROFILES.items():
            if name == "starter":
                summary = ", ".join(sorted(STARTER))
            elif name == "core-discovery":
                summary = ", ".join(sorted(CORE_DISCOVERY))
            elif name == "core-delivery":
                summary = "fde-core minus " + ", ".join(sorted(CORE_DISCOVERY_ONLY))
            else:
                summary = ", ".join(packs)
            print(f"{name}: {summary}")
        for pack in PACKS:
            print(f"{pack}: " + ", ".join(n for n, p in skills.items() if p.parent.parent.name == pack))
        return 0
    dest = args.dest.expanduser()
    if dest.is_symlink():
        raise ValueError(f"Destination is a symlink: {dest}")
    dest = dest.resolve()
    if any(dest.is_relative_to((ROOT / pack / "skills").resolve()) for pack in PACKS):
        raise ValueError("Destination overlaps source skill directory")
    packs = args.packs or PROFILES[args.profile]
    aliases = {n: "fde-" + n for n in skills if not n.startswith("fde-")} if args.namespace else {}
    sources = {"_shared": ROOT / "fde-core/skills/_shared"}
    for name, src in skills.items():
        if src.parent.parent.name not in packs:
            continue
        if args.profile == "starter" and name not in STARTER:
            continue
        if args.profile == "core-discovery" and name not in CORE_DISCOVERY:
            continue
        if args.profile == "core-delivery" and name in CORE_DISCOVERY_ONLY:
            continue
        key = aliases.get(name, name)
        if key in sources:
            raise ValueError(f"Duplicate installed name: {key}")
        sources[key] = src
    if len(sources) == 1:
        raise ValueError("Selected packs contain no skills")
    for name, src in sources.items():
        if name == "_shared":
            continue
        for ref in REFERENCE.findall((src / "SKILL.md").read_text(encoding="utf-8")):
            # Resolve against the flattened installation, including shared resources
            # supplied by core for standalone optional packs.
            base, relative = src, ref
            if ref.startswith("../"):
                _, sibling, relative = ref.split("/", 2)
                base = sources.get(aliases.get(sibling, sibling))
            if base is None or ".." in Path(relative).parts or not (base / relative).is_file():
                raise ValueError(f"Missing resource for {name}: {ref}")
    personal = Path.home() / ".agents/skills"
    if dest != personal.resolve():
        collisions = sorted(n for n in sources if (personal / n / "SKILL.md").is_file())
        if collisions:
            print(f"User skill collision: {', '.join(collisions)}. Review before use or choose --namespace.",
                  file=sys.stderr)
    previous = read_manifest(dest / MANIFEST, args.namespace)
    record = {**previous, "folders": previous["folders"].copy()}
    pending = plan(dest, sources, record, aliases, args)
    if args.check or args.dry_run:
        print(f"{len(pending)} pending folder(s) at {dest}. No changes made.")
        return int(args.check and bool(pending))
    if pending:
        dest.mkdir(parents=True, exist_ok=True)
        lock = dest / ".fde-install.lock"
        try:
            lock.mkdir()
        except FileExistsError:
            raise ValueError(f"Another install may be running. Check {lock}") from None
        try:
            if read_manifest(dest / MANIFEST, args.namespace) != previous:
                raise ValueError("Installation changed since preview. Run again.")
            apply(dest, pending, record, aliases)
        finally:
            lock.rmdir()
    print(f"{len(sources) - 1} skills available at {dest}. {len(pending)} folders written.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, help="Skill directory, e.g. .agents/skills")
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--packs", nargs="+", choices=PACKS)
    selection.add_argument("--profile", choices=PROFILES, default="core")
    parser.add_argument("--namespace", action="store_true", help="Prefix local skill names with fde-")
    parser.add_argument("--update", action="store_true", help="Refresh unmodified installer-owned copies")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--find", help="Find skills by words in their name, pack or description")
    mode.add_argument("--list", action="store_true", help="List available profiles and packs")
    mode.add_argument("--check", action="store_true", help="Exit 1 if selected folders differ or are missing")
    mode.add_argument("--dry-run", action="store_true", help="Show planned changes without writing")
    args = parser.parse_args()
    if not args.list and args.find is None and args.dest is None:
        parser.error("--dest is required unless using --list or --find")
    try:
        return run(args)
    except (OSError, ValueError, KeyError) as exc:
        print(f"Install failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
