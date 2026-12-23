from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import python_constraints as tool
import release_all
from packaging.requirements import Requirement

MANIFEST = (
    'runtime:\n  python:\n    minimum_version: "3.13"\n\nprofile:\n  id: infra-01\n'
)

PACKAGES = {
    "uvicorn": (
        "0.58.0",
        [
            "click>=7",
            'colorama>=0.4; sys_platform == "win32" and extra == "standard"',
            'uvloop>=0.15; sys_platform != "win32" and extra == "standard"',
            'typing_extensions>=4; python_version < "3.11"',
        ],
    ),
    "click": ("8.5.1", ['colorama; platform_system == "Windows"']),
}
REQUIREMENTS = [Requirement("uvicorn[standard]>=0.50")]
PINS = {"uvicorn": "0.58.0", "click": "8.5.1", "uvloop": "0.24.0"}


def requires(name: str) -> list[str] | None:
    return PACKAGES[name][1] if name in PACKAGES else None


def version(name: str) -> str | None:
    return PACKAGES[name][0] if name in PACKAGES else None


def problems(pins: dict[str, str], requirements=REQUIREMENTS) -> list[str]:
    return tool.problems(pins, requirements, requires=requires, version=version)


class ConstraintFileTests(unittest.TestCase):
    def test_list_is_created_then_replaced(self) -> None:
        created = tool.write_constraints(MANIFEST, {"b": "2", "a": "1"})
        replaced = tool.write_constraints(created, {"c": "3"})

        self.assertEqual(tool.read_constraints(created), {"a": "1", "b": "2"})
        self.assertEqual(tool.read_constraints(replaced), {"c": "3"})
        self.assertEqual(replaced.count("constraints:"), 1)
        self.assertTrue(replaced.endswith("\n\nprofile:\n  id: infra-01\n"))

    def test_missing_or_ambiguous_list_is_refused(self) -> None:
        broken = tool.write_constraints(MANIFEST, {"a": "1"})
        for text in (
            MANIFEST,
            broken.replace("a==1", "a>=1"),
            broken.replace("      - a==1\n", "      - a==1\n      - A==2\n"),
        ):
            with self.subTest(text=text), self.assertRaises(tool.ConstraintError):
                tool.read_constraints(text)

    def test_show_needs_no_third_party_package(self) -> None:
        """La CI lit la liste avant d'installer quoi que ce soit."""
        result = subprocess.run(
            [sys.executable, "-I", "-S", str(Path(tool.__file__)), "show"],
            capture_output=True,
            text=True,
            check=True,
        )

        self.assertIn("fastapi==", result.stdout)


class ClosureTests(unittest.TestCase):
    def test_markers_are_those_of_infra_01(self) -> None:
        closure = tool.target_closure(REQUIREMENTS, requires)

        self.assertEqual(set(closure), {"uvicorn", "click", "uvloop"})

    def test_complete_list_is_accepted(self) -> None:
        with patch.object(sys, "platform", "win32"):
            found = [line for line in problems(PINS) if not line.startswith("uvloop")]
        self.assertEqual(found, [])

    def test_every_gap_is_reported(self) -> None:
        cases = (
            ({"uvicorn": "0.58.0", "uvloop": "0.24.0"}, "click n'est pas figé"),
            ({**PINS, "click": "8.0.0"}, "click : 8.5.1 installé, 8.0.0 figé"),
            ({**PINS, "uvicorn": "0.40.0"}, "ne respecte pas"),
            ({**PINS, "requests": "2.0"}, "requests est figé sans être utilisé"),
        )
        for pins, expected in cases:
            with self.subTest(expected=expected):
                self.assertIn(expected, "\n".join(problems(pins)))

    def test_missing_unconditional_package_is_reported(self) -> None:
        self.assertIn(
            "dnspython n'est pas installé dans cet environnement",
            problems(
                {**PINS, "dnspython": "2.9"},
                [*REQUIREMENTS, Requirement("dnspython>=2")],
            ),
        )

    def test_resolution_adds_packages_pip_skips_on_this_computer(self) -> None:
        calls: list[list[str]] = []

        def report(wanted: list[str]) -> dict[str, tuple[str, list[str]]]:
            calls.append(wanted)
            found = {**PACKAGES, "colorama": ("0.4.6", [])}
            if any(line.startswith("uvloop") for line in wanted):
                found["uvloop"] = ("0.24.0", [])
            return found

        with patch.object(tool, "_pip_report", report):
            self.assertEqual(tool.resolve(REQUIREMENTS), PINS)
        self.assertEqual(len(calls), 2)


class ReleaseGateTests(unittest.TestCase):
    def test_platform_release_needs_the_sandbox_environment(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            repository = release_all.Repository(
                "platform", "Ohana-Platform", "cedric-HAOS/Ohana-Platform", "platform"
            )
            with (
                patch.object(release_all, "ROOT", Path(directory)),
                self.assertRaisesRegex(release_all.ReleaseError, "Sandbox absent"),
            ):
                release_all.check_python_constraints(repository)


if __name__ == "__main__":
    unittest.main()
