"""Versions exactes des dépendances Python d'Agent et de Vision sur INFRA-01.

La liste vit dans `release-manifest.yaml` (`runtime.python.constraints`). La Sandbox,
la CI et Ohana-Installer installent les mêmes versions : ce qui est livré est ce qui
a été contrôlé.

    python scripts/python_constraints.py show     # format « pip --constraint »
    python scripts/python_constraints.py check    # liste complète et installée ici ?
    python scripts/python_constraints.py update   # dernières versions autorisées

`check` et `update` s'exécutent avec le Python de la Sandbox. Après `update`, lancer
la Sandbox avant toute release.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import tomllib
from importlib import metadata
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    from packaging.requirements import Requirement

PLATFORM_DIRECTORY = Path(__file__).resolve().parents[1]
WORKSPACE = PLATFORM_DIRECTORY.parent
MANIFEST_PATH = PLATFORM_DIRECTORY / "release-manifest.yaml"
COMPONENTS = ("Ohana-Agent", "Ohana-Vision")

# Raspberry Pi OS Trixie 64 bits (glibc 2.41), Python 3.13. Les marqueurs sont évalués
# pour cette cible : uvloop, par exemple, n'existe pas sur le PC de développement.
TARGET_ENVIRONMENT = {
    "implementation_name": "cpython",
    "implementation_version": "3.13.0",
    "os_name": "posix",
    "platform_machine": "aarch64",
    "platform_python_implementation": "CPython",
    "platform_release": "",
    "platform_system": "Linux",
    "platform_version": "",
    "python_full_version": "3.13.0",
    "python_version": "3.13",
    "sys_platform": "linux",
}
TARGET_PLATFORMS = tuple(
    f"manylinux_2_{minor}_aarch64" for minor in range(41, 16, -1)
) + ("manylinux2014_aarch64",)

BLOCK = re.compile(r"(?m)^    constraints:\n((?:      - [^\n]+\n)+)")
MINIMUM_VERSION = re.compile(r'(?m)^    minimum_version: "[^"]+"\n')
COMMENT = (
    "    # Versions installées sur INFRA-01 ; voir scripts/python_constraints.py.\n"
)


class ConstraintError(RuntimeError):
    """Liste absente, incomplète ou différente de l'environnement contrôlé."""


def canonical(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def read_constraints(text: str) -> dict[str, str]:
    """Lire la liste sans PyYAML : la CI l'utilise avant toute installation."""

    match = BLOCK.search(text)
    if match is None:
        raise ConstraintError("runtime.python.constraints est absent du manifeste")
    pins: dict[str, str] = {}
    for line in match.group(1).splitlines():
        name, separator, version = line.removeprefix("      - ").partition("==")
        if not separator or not version or canonical(name) in pins:
            raise ConstraintError(f"contrainte invalide : {line.strip()}")
        pins[canonical(name)] = version
    return pins


def write_constraints(text: str, pins: dict[str, str]) -> str:
    """Remplacer la liste, ou la créer après `minimum_version`."""

    block = "    constraints:\n" + "".join(
        f"      - {name}=={version}\n" for name, version in sorted(pins.items())
    )
    if BLOCK.search(text):
        return BLOCK.sub(lambda _match: block, text, count=1)
    match = MINIMUM_VERSION.search(text)
    if match is None:
        raise ConstraintError("runtime.python.minimum_version est absent du manifeste")
    return text[: match.end()] + COMMENT + block + text[match.end() :]


def component_requirements(workspace: Path = WORKSPACE) -> list[Requirement]:
    from packaging.requirements import Requirement

    requirements = []
    for component in COMPONENTS:
        path = workspace / component / "pyproject.toml"
        try:
            project = tomllib.loads(path.read_text(encoding="utf-8"))["project"]
        except (OSError, KeyError, tomllib.TOMLDecodeError) as error:
            raise ConstraintError(f"{path} illisible : {error}") from error
        requirements.extend(Requirement(line) for line in project["dependencies"])
    return requirements


def target_closure(
    requirements: Iterable[Requirement],
    requires: Callable[[str], list[str] | None],
) -> dict[str, list[Requirement]]:
    """Toutes les dépendances installées sur INFRA-01, avec leurs exigences.

    `requires` rend les dépendances déclarées d'un paquet, ou None s'il est inconnu.
    """
    from packaging.requirements import Requirement

    found: dict[str, list[Requirement]] = {}
    visited: set[tuple[str, str]] = set()
    waiting = [(requirement, "") for requirement in requirements]
    while waiting:
        requirement, extra = waiting.pop()
        if requirement.marker is not None and not requirement.marker.evaluate(
            {**TARGET_ENVIRONMENT, "extra": extra}
        ):
            continue
        name = canonical(requirement.name)
        found.setdefault(name, []).append(requirement)
        for wanted in ("", *requirement.extras):
            if (name, wanted) in visited:
                continue
            visited.add((name, wanted))
            waiting.extend((Requirement(line), wanted) for line in requires(name) or ())
    return found


def installed_requires(name: str) -> list[str] | None:
    try:
        return metadata.requires(name) or []
    except metadata.PackageNotFoundError:
        return None


def installed_version(name: str) -> str | None:
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def problems(
    pins: dict[str, str],
    requirements: Iterable[Requirement],
    *,
    requires: Callable[[str], list[str] | None] = installed_requires,
    version: Callable[[str], str | None] = installed_version,
) -> list[str]:
    """Écarts entre la liste, les exigences des composants et ce Python."""

    closure = target_closure(requirements, requires)
    found = []
    for name, wanted in sorted(closure.items()):
        pin = pins.get(name)
        if pin is None:
            found.append(f"{name} n'est pas figé")
            continue
        found.extend(
            f"{name}=={pin} ne respecte pas « {requirement} »"
            for requirement in wanted
            if not requirement.specifier.contains(pin, prereleases=True)
        )
        current = version(name)
        if current is None:
            # Absent parce que réservé à Linux : normal sur le PC de développement.
            if any(
                requirement.marker is None or requirement.marker.evaluate({"extra": ""})
                for requirement in wanted
            ):
                found.append(f"{name} n'est pas installé dans cet environnement")
        elif current != pin:
            found.append(f"{name} : {current} installé, {pin} figé")
    found.extend(
        f"{name} est figé sans être utilisé" for name in sorted(pins.keys() - closure)
    )
    return found


def resolve(requirements: list[Requirement]) -> dict[str, str]:
    """Demander à pip les dernières versions ayant un wheel pour INFRA-01.

    pip évalue les marqueurs du PC, pas ceux de la cible : les paquets réservés à
    Linux sont ajoutés explicitement, jusqu'à ce que rien ne manque.
    """

    wanted = {str(_without_marker(requirement)) for requirement in requirements}
    while True:
        packages = _pip_report(sorted(wanted))
        closure = target_closure(
            requirements,
            lambda name, known=packages: known[name][1] if name in known else None,
        )
        missing = closure.keys() - packages.keys()
        if not missing:
            return {name: packages[name][0] for name in closure}
        wanted |= {
            str(_without_marker(requirement))
            for name in missing
            for requirement in closure[name]
        }


def _without_marker(requirement: Requirement) -> Requirement:
    from packaging.requirements import Requirement

    copy = Requirement(str(requirement))
    copy.marker = None
    return copy


def _pip_report(requirements: list[str]) -> dict[str, tuple[str, list[str]]]:
    with tempfile.TemporaryDirectory(prefix="ohana-constraints-") as directory:
        report = Path(directory) / "report.json"
        command = [sys.executable, "-m", "pip", "install", "--dry-run", "--quiet"]
        command += ["--ignore-installed", "--disable-pip-version-check"]
        command += ["--only-binary", ":all:", "--target", directory]
        command += ["--python-version", "3.13", "--implementation", "cp"]
        for platform in TARGET_PLATFORMS:
            command += ["--platform", platform]
        command += ["--report", str(report), *requirements]
        result = subprocess.run(command, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            raise ConstraintError(f"résolution impossible : {result.stderr.strip()}")
        document = json.loads(report.read_text(encoding="utf-8"))
    return {
        canonical(item["metadata"]["name"]): (
            item["metadata"]["version"],
            item["metadata"].get("requires_dist", []),
        )
        for item in document["install"]
    }


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").partition("\n")[0])
    parser.add_argument("action", choices=("show", "check", "update"))
    action = parser.parse_args(arguments).action
    text = MANIFEST_PATH.read_text(encoding="utf-8")
    try:
        if action == "show":
            for name, version in read_constraints(text).items():
                print(f"{name}=={version}")
            return 0
        if action == "check":
            found = problems(read_constraints(text), component_requirements())
            for problem in found:
                print(f"✗ {problem}")
            if not found:
                print("✓ Dépendances figées, complètes et installées ici.")
            return 1 if found else 0

        before = read_constraints(text) if BLOCK.search(text) else {}
        after = resolve(component_requirements())
        with MANIFEST_PATH.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(write_constraints(text, after))
        for name in sorted(before.keys() | after.keys()):
            old, new = before.get(name, "absent"), after.get(name, "retiré")
            if old != new:
                print(f"{name} : {old} → {new}")
        print("Lancer la Sandbox avant toute release.")
        return 0
    except ConstraintError as error:
        print(f"✗ {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
