"""Tests for .github/scripts/ha_test_versions.py, the CI Home Assistant versions."""

from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location(
    "ha_test_versions", ROOT / ".github" / "scripts" / "ha_test_versions.py"
)
assert _spec is not None and _spec.loader is not None
htv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(htv)

OLD = {"homeassistant": "2026.8.0", "phcc": "0.13.354"}
MID = {"homeassistant": "2026.10.4", "phcc": "0.13.375"}
NEW = {"homeassistant": "2026.12.2"}


def test_repository_file_is_valid():
    """The checked-in file passes the checks against the hacs.json minimum."""
    assert htv.check(htv.load(), htv.minimum()) == []


def test_renovate_regex_matches_only_new_harness_legs():
    """Renovate's regex finds the pytest-homeassistant legs and none of the old ones."""
    config = (ROOT / ".github" / "renovate.json5").read_text()
    manager = config.split('depNameTemplate: "pytest-homeassistant"')[0]
    patterns = re.findall(r"matchStrings: \['(.+?)'\]", manager)
    assert patterns
    regex = patterns[-1].replace("\\\\", "\\").replace("?<currentValue>", "?P<currentValue>")
    text = (ROOT / ".github" / "ha-test-versions.json").read_text()
    found = [m.group("currentValue") for m in re.finditer(regex, text)]
    assert found == [leg["homeassistant"] for leg in htv.load() if "phcc" not in leg]


def test_harness():
    assert htv.harness(OLD) == "pytest-homeassistant-custom-component==0.13.354"
    assert htv.harness(NEW) == "pytest-homeassistant==2026.12.2"


@pytest.mark.parametrize(
    ("legs", "minimum", "problem"),
    [
        ([NEW, OLD], "2026.8.0", "ascending"),
        ([OLD, OLD], "2026.8.0", "ascending"),
        ([MID, NEW], "2026.8.0", "no leg for the minimum"),
        ([OLD, MID], "2026.10.4", "below the minimum"),
        ([OLD, {"homeassistant": "2026.10.4"}], "2026.8.0", "phcc is needed"),
        ([OLD, {**NEW, "phcc": "0.13.400"}], "2026.8.0", "phcc is needed"),
        ([OLD, {**NEW, "python": "3.14"}], "2026.8.0", "unknown keys"),
        ([{"homeassistant": "2026.12"}], "2026.8.0", "not a release version"),
    ],
)
def test_check_problems(legs, minimum, problem):
    assert any(problem in found for found in htv.check(legs, minimum))


def test_rotate_waits_two_months():
    """A release one month newer than the newest leg is left to the next run."""
    legs, added = htv.rotate([OLD, MID, NEW], "2027.1.1", "2026.8.0")
    assert (legs, added) == ([OLD, MID, NEW], None)


def test_rotate_adds_newest_and_drops_oldest_above_minimum():
    legs, added = htv.rotate([OLD, MID, NEW], "2027.2.1", "2026.8.0")
    assert added == {"homeassistant": "2027.2.1"}
    assert legs == [OLD, NEW, added]


def test_rotate_drops_legs_below_a_raised_minimum():
    """After the minimum is raised to the newest leg, the legs below it go."""
    legs, added = htv.rotate([OLD, MID, NEW], "2026.12.3", "2026.12.2")
    assert (legs, added) == ([NEW], None)


def test_rotate_keeps_a_minimum_between_legs():
    newer = {"homeassistant": "2027.2.0"}
    legs, added = htv.rotate([MID, NEW, newer], "2027.4.1", "2026.10.4")
    assert legs == [MID, newer, {"homeassistant": "2027.4.1"}]
    assert added == {"homeassistant": "2027.4.1"}


def test_latest_release_skips_prereleases_and_yanked():
    pypi = {
        "releases": {
            "2026.12.2": [{"requires_python": ">=3.14.2", "yanked": False}],
            "2027.1.0b3": [{"requires_python": ">=3.14.2", "yanked": False}],
            "2027.1.0": [{"requires_python": ">=3.14.2", "yanked": True}],
            "2026.12.10": [{"requires_python": ">=3.14.2", "yanked": False}],
            "2027.2.0": [],
        }
    }
    assert htv.latest_release(pypi) == ("2026.12.10", ">=3.14.2")


def test_write_round_trips_one_leg_per_line(tmp_path):
    path = tmp_path / "versions.json"
    path.write_text(json.dumps({"_comment": "c", "versions": []}))
    htv.write([OLD, NEW], path)
    assert htv.load(path) == [OLD, NEW]
    assert '    {"homeassistant": "2026.12.2"}\n' in path.read_text()


def test_write_keeps_the_repository_file_unchanged(tmp_path):
    """Writing the current legs back gives the same bytes, so the format is stable."""
    source = ROOT / ".github" / "ha-test-versions.json"
    path = tmp_path / "versions.json"
    path.write_text(source.read_text())
    htv.write(htv.load(source), path)
    assert path.read_text() == source.read_text()
