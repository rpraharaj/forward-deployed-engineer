"""Check a local FDE project selection and identify workspace ambiguity without writing."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TRACKS = {
    "assessment": ["--profile", "starter"],
    "engagement": ["--packs", "fde-core", "fde-engage"],
    "core": ["--profile", "core"],
    "ai": ["--packs", "fde-core", "fde-ai", "fde-data", "fde-engage"],
    "integration": ["--profile", "enterprise"],
    "full": ["--profile", "full"],
}


def destination(project):
    if (project / ".agents").is_symlink() or (project / ".agents/skills").is_symlink():
        raise ValueError("Linked skill directory. Review its target or use manual mode.")
    return project / ".agents/skills"


def installation(project, track, namespace, mode):
    dest = destination(project)
    cmd = [sys.executable, str(ROOT / "scripts/install-skills.py"), "--dest", str(dest),
           *TRACKS[track]]
    if namespace:
        cmd.append("--namespace")
    if mode:
        cmd.append(mode)
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.stderr:
        print(result.stderr.strip(), file=sys.stderr)
    if result.returncode:
        print(result.stdout.strip())
        raise ValueError("Check the selection, differences and docs/integrations.md before retrying.")
    lines = result.stdout.strip().splitlines()
    if mode == "--dry-run":
        if any(line.startswith("update ") for line in lines):
            raise ValueError("Existing copies need an update. Follow docs/integrations.md first.")
        additions = [line[4:] for line in lines if line.startswith("add ")]
        if additions:
            print("Adding " + ", ".join(additions))
    print(lines[-1])
    return "User skill collision:" in result.stderr


def naming(project):
    record = destination(project) / ".fde-install.json"
    if record.is_symlink():
        raise ValueError("Linked installation record. Review it before continuing.")
    if not record.exists():
        return None
    data = json.loads(record.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or type(data.get("namespace")) is not bool:
        raise ValueError("Invalid installation record")
    return data["namespace"]


def workspace(project):
    configured = os.environ.get("FDE_WORKSPACE")
    if configured:
        chosen = project / configured
        if not chosen.is_dir():
            raise ValueError("FDE_WORKSPACE unavailable. Resolve it before starting.")
    else:
        candidates = [p for p in (project / ".fde", project.with_name(project.name + "-fde"))
                      if p.is_dir()]
        if len(candidates) > 1:
            raise ValueError("Ambiguous workspace. Choose .fde or the exact sibling explicitly.")
        if not candidates:
            if (project / ".fde").exists() or (project / ".fde").is_symlink():
                raise ValueError("The default .fde path is occupied or unavailable.")
            print("No workspace yet. Agree the location with fde-orient.")
            return
        chosen = candidates[0]
    print(f"Workspace candidate {chosen}. Verify repository and location with fde-orient.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--track", choices=TRACKS, required=True)
    args = parser.parse_args()
    project = args.project.expanduser().resolve()
    try:
        if not project.is_dir() or not project.name:
            raise ValueError("Choose an existing project directory.")
        installation(project, args.track, naming(project), "--check")
        workspace(project)
    except (OSError, ValueError) as error:
        print(f"Check failed. {error}", file=sys.stderr)
        return 1
    print(f"{args.track} files match. Confirm discovery and permissions in your agent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
