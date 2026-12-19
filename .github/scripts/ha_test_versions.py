"""The Home Assistant versions CI tests against, in .github/ha-test-versions.json.

The file lists one test leg per line, oldest first:

- {"homeassistant": "2026.8.0", "phcc": "0.13.354"}: Home Assistant 2026.10 and older,
  tested with pytest-homeassistant-custom-component at that version. That package
  stopped at 2026.10.4, so these legs are only ever dropped, never added.
- {"homeassistant": "2026.12.2"}: Home Assistant 2026.11 and newer, tested with
  pytest-homeassistant, which has the same version as Home Assistant.

The legs are the minimum declared in hacs.json, which is never dropped, plus the
ROTATING newest versions. Raising the minimum is a manual change: hacs.json and a
leg for the new minimum, in the same pull request.

Commands:
  matrix   Check the file and print the GitHub Actions matrix.
  newest   Print the pip requirement of the newest leg (mypy runs against it).
  rotate   Add the newest Home Assistant release once it is two months newer than
           the newest leg, and drop the oldest leg above the minimum. Prints
           key=value lines for $GITHUB_OUTPUT.

Standard library only: the rotation workflow runs it without installing anything.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
VERSIONS_FILE = ROOT / ".github" / "ha-test-versions.json"
HACS_FILE = ROOT / "hacs.json"

# Legs above the minimum.
ROTATING = 2
# Months between the newest leg and a release before the rotation adds it.
ROTATE_AFTER_MONTHS = 2
# The first Home Assistant version that pytest-homeassistant exists for.
NEW_HARNESS_FROM = (2026, 11)
PYPI_URL = "https://pypi.org/pypi/pytest-homeassistant/json"
_RELEASE = re.compile(r"^\d+\.\d+\.\d+$")

Leg = dict[str, str]


def parse(version: str) -> tuple[int, ...]:
    """Return a release version as a tuple of ints."""
    if not _RELEASE.match(version):
        raise ValueError(f"not a release version: {version!r}")
    return tuple(int(part) for part in version.split("."))


def months(version: str) -> int:
    """Return the month count of a Home Assistant version (year.month.patch)."""
    year, month, _ = parse(version)
    return year * 12 + month


def harness(leg: Leg) -> str:
    """Return the pip requirement of the test package for a leg."""
    if "phcc" in leg:
        return f"pytest-homeassistant-custom-component=={leg['phcc']}"
    return f"pytest-homeassistant=={leg['homeassistant']}"


def load(path: Path = VERSIONS_FILE) -> list[Leg]:
    """Return the legs in the versions file."""
    legs: list[Leg] = json.loads(path.read_text())["versions"]
    return legs


def minimum(path: Path = HACS_FILE) -> str:
    """Return the minimum Home Assistant version declared in hacs.json."""
    value: str = json.loads(path.read_text())["homeassistant"]
    return value


def check(legs: list[Leg], minimum_version: str) -> list[str]:
    """Return the problems in a list of legs, empty when there are none."""
    problems = []
    versions = [leg.get("homeassistant", "") for leg in legs]
    try:
        keys = [parse(version) for version in versions]
    except ValueError as err:
        return [str(err)]
    if keys != sorted(keys) or len(set(keys)) != len(keys):
        problems.append(f"legs must be in ascending order without repeats: {versions}")
    if minimum_version not in versions:
        problems.append(f"no leg for the minimum in hacs.json, {minimum_version}")
    problems.extend(
        f"{version} is below the minimum in hacs.json, {minimum_version}"
        for version in versions
        if parse(version) < parse(minimum_version)
    )
    for leg in legs:
        old_harness = parse(leg["homeassistant"])[:2] < NEW_HARNESS_FROM
        if old_harness != ("phcc" in leg):
            problems.append(
                f"{leg['homeassistant']}: phcc is needed before 2026.11 and not allowed after"
            )
        if set(leg) - {"homeassistant", "phcc"}:
            problems.append(f"{leg['homeassistant']}: unknown keys {sorted(leg)}")
    return problems


def rotate(legs: list[Leg], latest: str, minimum_version: str) -> tuple[list[Leg], Leg | None]:
    """Return the legs after a rotation to the latest release, and the leg added.

    Legs below the minimum are dropped, and so are the oldest legs above it beyond
    ROTATING. The minimum's own leg is always kept.
    """
    added = None
    if months(latest) - months(legs[-1]["homeassistant"]) >= ROTATE_AFTER_MONTHS:
        added = {"homeassistant": latest}
        legs = [*legs, added]
    floor = parse(minimum_version)
    kept = [leg for leg in legs if parse(leg["homeassistant"]) == floor]
    above = [leg for leg in legs if parse(leg["homeassistant"]) > floor]
    return kept + above[-ROTATING:], added


def write(legs: list[Leg], path: Path = VERSIONS_FILE) -> None:
    """Write the versions file, one leg per line (Renovate's regex reads it that way)."""
    data = json.loads(path.read_text())
    lines = [json.dumps(leg, separators=(", ", ": ")) for leg in legs]
    body = ",\n    ".join(lines)
    comment = json.dumps(data["_comment"])
    path.write_text(f'{{\n  "_comment": {comment},\n  "versions": [\n    {body}\n  ]\n}}\n')


def latest_release(pypi: dict[str, Any]) -> tuple[str, str]:
    """Return the newest release of pytest-homeassistant and its Python requirement.

    Pre-releases, and releases whose every file is yanked, are skipped.
    """
    releases = {
        version: files
        for version, files in pypi["releases"].items()
        if _RELEASE.match(version) and files and not all(f.get("yanked") for f in files)
    }
    version = max(releases, key=parse)
    requires = next((f["requires_python"] for f in releases[version] if f.get("requires_python")), "")
    return version, requires


def fetch_pypi() -> dict[str, Any]:
    """Return PyPI's JSON for pytest-homeassistant."""
    request = urllib.request.Request(PYPI_URL, headers={"User-Agent": "ha-test-versions"})
    # PYPI_URL is a fixed https:// constant, so no file:// or other scheme can get here.
    with urllib.request.urlopen(request, timeout=30) as response:  # nosec B310 # nosemgrep
        data: dict[str, Any] = json.load(response)
    return data


def main(argv: list[str] | None = None) -> int:
    """Run a command."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["matrix", "newest", "rotate"])
    args = parser.parse_args(argv)

    legs = load()
    minimum_version = minimum()
    if problems := check(legs, minimum_version):
        print("\n".join(f"error: {problem}" for problem in problems), file=sys.stderr)
        return 1

    if args.command == "matrix":
        include = [{"homeassistant": leg["homeassistant"], "harness": harness(leg)} for leg in legs]
        print(json.dumps({"include": include}))
    elif args.command == "newest":
        print(harness(legs[-1]))
    else:
        latest, requires_python = latest_release(fetch_pypi())
        rotated, added = rotate(legs, latest, minimum_version)
        dropped = [leg["homeassistant"] for leg in legs if leg not in rotated]
        if rotated != legs:
            write(rotated)
        print(f"latest={latest}")
        print(f"requires_python={requires_python}")
        print(f"added={added['homeassistant'] if added else ''}")
        print(f"dropped={', '.join(dropped)}")
        print(f"changed={'true' if rotated != legs else 'false'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
