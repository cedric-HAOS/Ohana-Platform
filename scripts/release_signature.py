#!/usr/bin/env python3
"""Clé et signature des releases Ohana.

`release_all.py` signe chaque release avec une clé qui reste sur ce PC.
Ohana-Installer et Katsuyu refusent toute release sans cette signature : prendre la
main sur le compte GitHub ne suffit plus pour installer un programme à la maison.

    python scripts/release_signature.py create-key           # une seule fois
    python scripts/release_signature.py show                 # clé publique
    python scripts/release_signature.py sign platform=1.0.169   # release déjà publiée

`sign platform=X.Y.Z` signe aussi les composants de cette composition.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path
from types import ModuleType

import release_all
from release_all import ReleaseError, Repository

KEY_PATH = Path.home() / ".ssh" / "ohana-release"
KEY_MODULES = (
    release_all.ROOT / "Ohana-Installer/src/ohana_installer/release_keys.py",
    release_all.ROOT / "Ohana-Katsuyu/ohana_katsuyu/release_keys.py",
)
VERIFIER_PATH = KEY_MODULES[0].with_name("release_signature.py")
KEYS_BLOCK = re.compile(r"(?ms)^RELEASE_KEYS: tuple\[str, \.\.\.\] = \(.*?\)\n")


def load_verifier() -> ModuleType:
    """Le code de vérification d'Ohana-Installer : signer et vérifier ne divergent pas."""
    spec = importlib.util.spec_from_file_location("ohana_verifier", VERIFIER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


VERIFIER = load_verifier()


def known_keys(path: Path) -> tuple[str, ...]:
    return runpy.run_path(str(path))["RELEASE_KEYS"]


def public_key() -> str:
    public = KEY_PATH.with_name(f"{KEY_PATH.name}.pub")
    if not KEY_PATH.is_file() or not public.is_file():
        raise ReleaseError(
            f"Clé de signature absente ({KEY_PATH}) : lancez "
            "release_signature.py create-key, ou remettez votre copie de la clé."
        )
    return " ".join(public.read_text(encoding="ascii").split()[:2])


def create_key() -> str:
    """Créer la clé (OpenSSH demande la phrase secrète) et la déclarer aux programmes."""
    if KEY_PATH.exists():
        raise ReleaseError(f"{KEY_PATH} existe déjà : rien n'a été modifié.")
    KEY_PATH.parent.mkdir(mode=0o700, exist_ok=True)
    command = [VERIFIER.find_ssh_keygen(), "-t", "ed25519", "-C", VERIFIER.IDENTITY]
    if subprocess.run([*command, "-f", str(KEY_PATH)], check=False).returncode:
        raise ReleaseError("La clé n'a pas été créée.")
    key = public_key()
    for path in KEY_MODULES:
        declare_key(path, key)
    return key


def declare_key(path: Path, key: str) -> None:
    """Ajouter la clé ; les précédentes restent valables jusqu'à leur retrait manuel."""
    keys = (*known_keys(path), key)
    block = "".join(f'    "{item}",\n' for item in dict.fromkeys(keys))
    text, count = KEYS_BLOCK.subn(
        f"RELEASE_KEYS: tuple[str, ...] = (\n{block})\n",
        path.read_text(encoding="utf-8"),
    )
    if count != 1:
        raise ReleaseError(f"{path} : RELEASE_KEYS introuvable")
    release_all.write_utf8(path, text)


def needs_passphrase(key: str) -> bool:
    """Vrai si signer demandera une phrase secrète au clavier."""
    keygen = Path(VERIFIER.find_ssh_keygen())
    for command, expected in (
        ([str(keygen), "-y", "-P", "", "-f", str(KEY_PATH)], ""),
        ([str(keygen.with_name(f"ssh-add{keygen.suffix}")), "-L"], key),
    ):
        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=15)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if result.returncode == 0 and expected in result.stdout:
            return False
    return True


def require_key() -> None:
    """À appeler avant de modifier quoi que ce soit : la signature sera-t-elle possible ?"""
    key = public_key()
    for path in KEY_MODULES:
        if key not in known_keys(path):
            raise ReleaseError(f"La clé de {KEY_PATH} n'est pas déclarée dans {path}.")
    if needs_passphrase(key) and not sys.stdin.isatty():
        raise ReleaseError(
            "La clé de signature demande sa phrase secrète : lancez la release "
            "depuis votre terminal."
        )


def sign(repository: Repository, version: str, sums: Path) -> Path:
    """Signer ``sums`` pour cette release, puis vérifier comme le fera l'Installer."""
    signature = sums.with_name(VERIFIER.SIGNATURE_FILENAME)
    signature.unlink(missing_ok=True)
    release = VERIFIER.signature_namespace(repository.github, f"v{version}")
    print(f"Signature de {release}")
    command = [VERIFIER.find_ssh_keygen(), "-q", "-Y", "sign", "-f", str(KEY_PATH)]
    # Sans capture : OpenSSH peut demander la phrase secrète.
    result = subprocess.run([*command, "-n", release, str(sums)], check=False)
    if result.returncode or not signature.is_file():
        raise ReleaseError(f"{release} n'a pas été signée.")
    verify(repository, version, sums, signature)
    return signature


def verify(
    repository: Repository, version: str, sums: Path, signature: Path
) -> dict[str, str]:
    try:
        return VERIFIER.signed_sums(
            sums.read_bytes(),
            signature.read_bytes(),
            repository=repository.github,
            release_tag=f"v{version}",
            keys=known_keys(KEY_MODULES[0]),
        )
    except VERIFIER.SignatureError as error:
        raise ReleaseError(str(error)) from error


def gh_release(action: str, repository: Repository, version: str, *options: str) -> str:
    command = ["gh", "release", action, f"v{version}", "--repo", repository.github]
    return release_all.run([*command, *options], release_all.ROOT, capture=True)


def is_signed(repository: Repository, version: str) -> bool:
    """La release publiée porte-t-elle une signature valable ?"""
    listing = json.loads(gh_release("view", repository, version, "--json", "assets"))
    if VERIFIER.SIGNATURE_FILENAME not in {item["name"] for item in listing["assets"]}:
        return False
    with tempfile.TemporaryDirectory(prefix="ohana-signature-") as temporary:
        pattern = f"{VERIFIER.SUMS_FILENAME}*"
        gh_release(
            "download", repository, version, "--dir", temporary, "--pattern", pattern
        )
        sums = Path(temporary, VERIFIER.SUMS_FILENAME)
        verify(repository, version, sums, Path(temporary, VERIFIER.SIGNATURE_FILENAME))
    return True


def sign_published(repository: Repository, version: str) -> None:
    """Signer une release antérieure aux signatures, telle que GitHub la sert ce jour."""
    if is_signed(repository, version):
        print(f"✓ {repository.directory} {version} : déjà signée")
        return
    with tempfile.TemporaryDirectory(prefix="ohana-signature-") as temporary:
        gh_release("download", repository, version, "--dir", temporary)
        directory = Path(temporary)
        sums = directory / VERIFIER.SUMS_FILENAME
        if not sums.is_file():
            raise ReleaseError(f"{repository.directory} {version} : SHA256SUMS absent")
        try:
            expected = VERIFIER.parse_sums(sums.read_bytes())
        except VERIFIER.SignatureError as error:
            raise ReleaseError(f"{repository.directory} {version} : {error}") from error
        actual = {
            path.name: release_all.sha256sum(path)
            for path in directory.iterdir()
            if path != sums
        }
        if actual != expected:
            raise ReleaseError(
                f"{repository.directory} {version} : les fichiers publiés ne "
                "correspondent pas à SHA256SUMS, rien n'est signé."
            )
        signature = sign(repository, version, sums)
        gh_release("upload", repository, version, str(signature))
    print(f"✓ {repository.directory} {version} : signature publiée")


def composition(version: str) -> dict[str, str]:
    """Versions des composants d'une release Platform publiée."""
    platform = find_repository("platform")
    with tempfile.TemporaryDirectory(prefix="ohana-signature-") as temporary:
        name = "release-manifest.yaml"
        gh_release("download", platform, version, "--dir", temporary, "--pattern", name)
        text = Path(temporary, name).read_text(encoding="utf-8")
    return release_all.manifest_component_versions(text)


def require_signed_components(manifest: str) -> None:
    """Une composition dont un composant n'est pas signé serait refusée à la maison."""
    for key, version in release_all.manifest_component_versions(manifest).items():
        if not is_signed(find_repository(key), version):
            raise ReleaseError(
                f"{key} {version} n'est pas signé : lancez "
                f"release_signature.py sign {key}={version}"
            )


def find_repository(key: str) -> Repository:
    return next(item for item in release_all.REPOSITORIES if item.key == key)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("create-key", help="créer la clé de signature")
    commands.add_parser("show", help="afficher la clé publique")
    signing = commands.add_parser("sign", help="signer une release déjà publiée")
    signing.add_argument("releases", nargs="+", metavar="DÉPÔT=X.Y.Z")
    arguments = parser.parse_args()
    try:
        if arguments.command == "create-key":
            create_key()
            print("Gardez une copie de la clé et de sa phrase secrète hors de ce PC.")
        if arguments.command == "sign":
            versions = release_all.parse_version_options(arguments.releases)
            require_key()
            if "platform" in versions:
                versions = {**composition(versions["platform"]), **versions}
            for key, version in versions.items():
                sign_published(find_repository(key), version)
        else:
            print(VERIFIER.allowed_signers([public_key()]), end="")
    except (OSError, ReleaseError) as error:
        print(f"ARRÊT : {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
