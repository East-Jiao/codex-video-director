"""Validate and execute editable Video IR projects."""
import argparse
import json
from pathlib import Path
import sys

from core.plan import compile_plan, preview_plan
from core.project import atomic_json, issue, load_json, report
from media.tools import probe
from analysis.quality import quality_report
from analysis.review import build_review
from rendering.pipeline import RenderFailure, execute
from validation.environment import BACKENDS, inspect_environment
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
        ("render", "Render and technically verify an MP4 in a new directory"),
        ("qa", "Compare an existing export with the IR and optionally extract exact review frames"),
    ):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("project", type=Path)
        if name == "validate":
            command.add_argument("--structure-only", action="store_true", help="Allow assets not yet staged")
        elif name == "plan":
            command.add_argument("--output", type=Path, help="Write the plan to a separate JSON file")
        elif name == "render":
            command.add_argument("output", type=Path)
        elif name == "qa":
            command.add_argument("media", type=Path)
            command.add_argument("--review-dir", type=Path)
    preview = commands.add_parser("preview", help="Render one cut or a project frame range to a new directory")
    preview.add_argument("project", type=Path)
    preview.add_argument("output", type=Path)
    selection = preview.add_mutually_exclusive_group(required=True)
    selection.add_argument("--clip", metavar="ID", help="Video clip ID")
    selection.add_argument("--frames", nargs=2, type=int, metavar=("START", "END"),
                           help="Zero-based project frames, excluding END")
    commands.add_parser("probe", help="Read media metadata as JSON").add_argument("media", type=Path)
    doctor = commands.add_parser("doctor", help="Inspect local render dependencies without installing them")
    doctor.add_argument("--backend", choices=BACKENDS, action="append",
                        help="Require selected backends. Omit to require all four.")
    doctor.add_argument("--smoke-test", type=Path, metavar="DIRECTORY",
                        help="Render bundled samples in a temporary subfolder of a writable directory")
    args = parser.parse_args(argv)

    try:
        if args.command == "doctor":
            result = inspect_environment(args.backend, args.smoke_test)
            emit(result)
            return int(not result["ok"])
        if args.command == "probe":
            emit(probe(args.media.resolve(strict=True)))
            return 0
        path, project, problems = verified_project(args.project,
                                                  check_files=args.command not in {"qa", "preview"} and
                                                  not getattr(args, "structure_only", False))
        if problems or args.command == "validate":
            emit(report(problems, phase="validation"))
            return int(bool(problems))
        plan = compile_plan(project)
        if args.command == "preview":
            plan = preview_plan(plan, clip_id=args.clip, frames=args.frames)
            emit(execute(plan, path, args.output))
            return 0
        if args.command == "render":
            emit(execute(plan, path, args.output))
            return 0
        if args.command == "qa":
            media = args.media.resolve(strict=True)
            result = quality_report(plan, media)
            if result["ok"] and args.review_dir:
                result["visualReview"]["index"] = str(build_review(plan, media, args.review_dir.resolve()))
            emit(result)
            return int(not result["ok"])
        if args.output:
            output = args.output.resolve()
            if output == path:
                raise ValueError("Choose a plan output separate from the project document.")
            atomic_json(output, plan)
        else:
            emit(plan)
    except RenderFailure as exc:
        emit(report(exc.problems, phase=args.command))
        return 1
    except (OSError, ValueError) as exc:
        emit(report([issue("input", "", str(exc))], phase=args.command))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
