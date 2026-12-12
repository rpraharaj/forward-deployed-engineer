"""Preview or set up an FDE project. Run without arguments for a guided session."""
import argparse
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from doctor import ROOT, TRACKS, destination, installation, naming, workspace

PRACTICE = {"billing-refunds": "assessment", "ai-support-assistant": "ai",
            "enterprise-integration": "integration"}


LESSON_FILES = ("BRIEF.md", "app.py", "test_app.py", "DECISION.md", "acceptance.py")


def choose(question, options):
    print(question)
    for number, item in enumerate(options, 1):
        print(f"  {number}. {item}")
    answer = input("Number [1] ").strip() or "1"
    if not answer.isdecimal() or not 1 <= int(answer) <= len(options):
        raise ValueError("Choose a number in the list.")
    return list(options)[int(answer) - 1]


def guided(args):
    case = choose("What will you work on?", [*PRACTICE, "existing project"])
    if case in PRACTICE:
        args.practice = case
        default = str(ROOT.parent / ("practice-" + case))
        args.project = Path(input(f"New practice folder [{default}] ").strip() or default)
    else:
        args.track = choose("Which workflow?", TRACKS)
        value = input("Existing project folder ").strip()
        if not value:
            raise ValueError("A project folder is required.")
        args.project = Path(value)
    args.agent = choose("Which agent?", ["codex", "claude", "other"])
    if args.agent == "codex":
        args.manual = choose("Where may skills live?", [
            "project .agents/skills (visible to Git unless ignored)",
            "library only (manual reading, no skill copies)"]).startswith("library")
    if not args.practice:
        args.external = choose("Where may engagement notes live?", [
            "outside the project", "in .fde/ after team agreement"]).startswith("outside")


def run(args, interactive):
    if interactive:
        guided(args)
    if args.project is None:
        raise ValueError("Supply --project or run without arguments.")
    raw = args.project.expanduser()
    if raw.is_symlink():
        raise ValueError("Choose the actual project directory.")
    project = raw.resolve()
    if project.is_relative_to(ROOT) or not project.name or project == Path.home().resolve():
        raise ValueError("Choose a separate working project outside the library and home root.")
    if args.practice:
        if project.exists() or not project.parent.is_dir():
            raise ValueError("Practice needs a new directory in an existing parent. Nothing overwritten.")
        args.track = PRACTICE[args.practice]
        source = ROOT / "examples" / args.practice / "project"
        if (os.environ.get("FDE_WORKSPACE") or project.with_name(project.name + "-fde").exists()
                or any((parent / ".git").exists() for parent in project.parents)):
            raise ValueError("Use a separate practice location outside Git projects, without "
                             "FDE_WORKSPACE or an existing sibling workspace.")
        if any(not (source / name).is_file() or (source / name).is_symlink() for name in LESSON_FILES):
            raise ValueError("Missing practice files. Check your library checkout.")
        print(f"Copy synthetic {args.practice} files to {project}")
    elif not project.is_dir():
        raise ValueError("Choose an existing working directory.")
    print(f"Project {project}\nTrack {args.track}")
    workspace(project)
    manual = args.manual or args.agent != "codex"
    if manual and args.namespace:
        raise ValueError("--namespace applies to installed copies only.")
    if manual:
        print("Manual mode. No skill copies or host configuration changes.")
    else:
        print(f"Install at {destination(project)}. Review Git visibility before applying.")
        current = naming(project)
        if current is None and interactive:
            args.namespace = choose("Skill names?", ["standard", "fde- prefix"]) != "standard"
        if current is not None:
            if args.namespace and not current:
                raise ValueError("Existing installation uses standard names.")
            args.namespace = current
        collision = installation(project, args.track, args.namespace, "--dry-run")
        if collision and interactive and current is None and not args.namespace:
            if input("Preview prefixed names instead? [Y/n] ").lower() in ("", "y", "yes"):
                args.namespace = True
                installation(project, args.track, True, "--dry-run")
        print("Namespaced skills. Use $fde-repo-recon after orientation."
              if args.namespace else "Standard names.")
    if args.practice or not manual:
        if interactive:
            args.apply = input("Apply the preview? [y/N] ").strip().lower() in ("y", "yes")
        if not args.apply:
            print("Preview only. No writes. Use --apply with the same options to proceed.")
            return
        if args.practice:
            project.mkdir()
            for name in LESSON_FILES:
                with (project / name).open("xb") as copy:
                    copy.write((source / name).read_bytes())
        if not manual:
            installation(project, args.track, args.namespace, "")
            installation(project, args.track, args.namespace, "--check")
    print(f"Open {project} in your agent. Read team instructions first.")
    if args.practice:
        print("In that directory run python3 -B -m unittest -v and python3 -B app.py")
    if manual:
        print(f"Read {ROOT}/fde-core/skills/fde-orient/SKILL.md and its references. "
              f"Use the checkout for follow-ups ({' '.join(TRACKS[args.track])}).")
    else:
        print("$fde-orient", end=" ")
    print("Read BRIEF.md. Use .fde/ for local practice notes. Stop after the charter. "
          "Leave DECISION.md and acceptance.py for round two."
          if args.practice else "Help scope this engagement. Ask for my goal, access and authority.")
    print("Confirm an external workspace before writing notes." if args.external else
          "Confirm workspace and Git policy before writing notes.")
    if args.practice:
        print(f"Exercise guide {source.parent / 'README.md'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--practice", choices=PRACTICE, help="Copy a lesson into a NEW project")
    group.add_argument("--track", choices=TRACKS, default="engagement")
    parser.add_argument("--agent", choices=["codex", "claude", "other"], default="codex")
    parser.add_argument("--manual", action="store_true", help="Use checkout directly")
    parser.add_argument("--external", action="store_true", help="Request external notes in prompt")
    parser.add_argument("--namespace", action="store_true", help="Prefix fresh skill names")
    parser.add_argument("--apply", action="store_true", help="Write previewed files")
    try:
        run(parser.parse_args(), len(sys.argv) == 1)
    except (ValueError, OSError, EOFError, KeyboardInterrupt) as error:
        print(f"Setup stopped. {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
