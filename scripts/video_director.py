"""Validate and execute editable Video IR projects."""
import argparse
import json
from pathlib import Path
import sys

from core.plan import compile_plan
from core.project import atomic_json, issue, load_json, report
from validation.project import validate


def emit(value):
    # ASCII JSON stays readable through shells using a legacy code page.
    print(json.dumps(value, indent=2))


def verified_project(path, *, check_files=True):
    path = path.resolve()
    project = load_json(path)
    problems = validate(project, path.parent, check_files=check_files)
    return path, project, problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("validate", "Validate schema, references, timing and local asset paths"),
        ("plan", "Compile a deterministic, ordered render plan"),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("project", type=Path)
        if name == "validate":
            command.add_argument("--structure-only", action="store_true", help="Allow assets not yet staged")
        else:
            command.add_argument("--output", type=Path, help="Write the plan to a separate JSON file")
    args = parser.parse_args(argv)

    try:
        path, project, problems = verified_project(args.project,
                                                  check_files=not getattr(args, "structure_only", False))
        if problems or args.command == "validate":
            emit(report(problems, phase="validation"))
            return int(bool(problems))
        plan = compile_plan(project)
        if args.output:
            output = args.output.resolve()
            if output == path:
                raise ValueError("Choose a plan output separate from the project document.")
            atomic_json(output, plan)
        else:
            emit(plan)
    except (OSError, ValueError) as exc:
        emit(report([issue("input", "", str(exc))], phase=args.command))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
