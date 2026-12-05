"""Load the versioned project document and resolve its local media."""
from fractions import Fraction
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = ROOT / "templates"
WINDOWS_DEVICE = re.compile(r"(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[1-9¹²³])", re.IGNORECASE)


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON field: {key!r}")
        result[key] = value
    return result


def finite_number(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"Non-finite JSON number: {value}")
    return number


def load_json(path):
    with path.open(encoding="utf-8-sig") as source:
        return json.load(source, object_pairs_hook=unique_fields,
                         parse_float=finite_number, parse_constant=finite_number)


def rate(project):
    timebase = project["timebase"]
    return Fraction(timebase["numerator"], timebase["denominator"])


def asset_path(root, name):
    # Use a single portable spelling in IR. Reject traversal and redirected files.
    parts = name.split("/")
    if any(not part or part in {".", ".."} or part[-1] in " ." or
           WINDOWS_DEVICE.fullmatch(part.partition(".")[0].rstrip()) or
           any(char in '<>:"\\|?*' or ord(char) < 32 for char in part)
           for part in parts):
        raise ValueError("Use a portable, project-relative asset path with forward slashes.")
    path = root.joinpath(*parts).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Asset resolves outside the project directory.")
    return path


def issue(code, path, message, **location):
    return {"code": code, "path": path, "message": message, **location}


def report(issues, **details):
    return {"ok": not issues, "issues": issues, **details}


def atomic_json(path, value):
    from tempfile import NamedTemporaryFile

    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as temp:
        staged = Path(temp.name)
        try:
            json.dump(value, temp, indent=2, ensure_ascii=False, allow_nan=False)
            temp.write("\n")
        except BaseException:
            temp.close()
            staged.unlink(missing_ok=True)
            raise
    try:
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)
