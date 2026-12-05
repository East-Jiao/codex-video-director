#!/usr/bin/env python3
"""Install the committed Video Director skill bundle into a Codex skills directory."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

SKILL_NAME = "video-director"
SOURCE_REPO = Path(__file__).resolve().parents[1]


def default_skills_dir():
    codex_home = Path(os.environ.get("CODEX_HOME") or (Path.home() / ".codex"))
    return codex_home / "skills"


def require_new_destination(path):
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"{path} already exists. Use it as-is, or choose a different --skills-dir.")


def stage_skill(source, branch, checkout):
    source_path = Path(source).expanduser()
    if source_path.is_dir():
        git = ["git", "-C", str(source_path.resolve())]
        revision = subprocess.check_output(
            [*git, "rev-parse", "--verify", "--end-of-options", f"{branch or 'HEAD'}^{{commit}}"],
            text=True,
        ).strip()
        bundle = checkout.parent / "skill.zip"
        subprocess.run([*git, "archive", "--format=zip", f"--output={bundle}", revision], check=True)
        with ZipFile(bundle) as archive:
            archive.extractall(checkout)
        return

    clone = ["git", "clone", "--depth", "1"]
    if branch:
        clone.append(f"--branch={branch}")
    subprocess.run([*clone, "--", source, str(checkout)], check=True)


def install(source, skills_dir, branch=None):
    skills_dir = skills_dir.expanduser().resolve()
    destination = skills_dir / SKILL_NAME
    require_new_destination(destination)
    skills_dir.mkdir(parents=True, exist_ok=True)

    # Stage beside the skills directory so discovery sees a complete skill.
    with TemporaryDirectory(prefix=".video-director-install-", dir=skills_dir.parent) as temporary:
        checkout = Path(temporary) / SKILL_NAME
        stage_skill(source, branch, checkout)

        body = (checkout / "SKILL.md").read_text(encoding="utf-8-sig")
        opening, _, remaining = body.partition("\n")
        metadata, delimiter, _ = remaining.partition("\n---\n")
        if opening != "---" or not delimiter or f"name: {SKILL_NAME}" not in metadata.splitlines():
            raise ValueError(f"The source checkout must contain a root SKILL.md named {SKILL_NAME}.")
        require_new_destination(destination)
        checkout.rename(destination)
    return destination


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default=str(SOURCE_REPO), help="Git URL or local checkout (default: this checkout)")
    parser.add_argument("--branch", help="Install a specified branch or tag")
    parser.add_argument("--skills-dir", type=Path, default=default_skills_dir(),
                        help="Parent folder for the installed skill (default: CODEX_HOME/skills or ~/.codex/skills)")
    args = parser.parse_args(argv)
    try:
        destination = install(args.source, args.skills_dir, args.branch)
    except subprocess.CalledProcessError as exc:
        print(f"Installation failed. Git exited with status {exc.returncode}.", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:
        print(f"Installation failed. {exc}", file=sys.stderr)
        return 1
    print(f"Installed {SKILL_NAME} at {destination}")
    print("Open a new Codex chat and type $video-director.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
