from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import release_all
import release_signature as tool
from release_all import ReleaseError

AGENT = tool.find_repository("agent")


class SignatureTests(unittest.TestCase):
    """Vraie clé OpenSSH jetable, copies des modules de clés et faux GitHub."""

    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.key = self.root / "keys" / "ohana-release"
        self.modules = []
        for index, source in enumerate(tool.KEY_MODULES):
            copy = self.root / f"keys-{index}.py"
            text = tool.KEYS_BLOCK.sub(
                "RELEASE_KEYS: tuple[str, ...] = ()\n",
                source.read_text(encoding="utf-8"),
            )
            copy.write_text(text, encoding="utf-8", newline="\n")
            self.modules.append(copy)
        for name, value in (
            ("KEY_PATH", self.key),
            ("KEY_MODULES", tuple(self.modules)),
        ):
            patcher = patch.object(tool, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        output = redirect_stdout(StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def create_key(self, passphrase: str = "") -> str:
        original = subprocess.run

        def run(command, **options):
            if "-t" in command:
                command = [*command, "-q", "-N", passphrase]
            return original(command, **options)

        with patch.object(tool.subprocess, "run", run):
            return tool.create_key()

    def publish(self, *names: str) -> dict[str, bytes]:
        files = {name: f"contenu de {name}".encode() for name in names}
        directory = self.root / "published"
        shutil.rmtree(directory, ignore_errors=True)
        directory.mkdir()
        for name, content in files.items():
            (directory / name).write_bytes(content)
        (directory / "SHA256SUMS").write_text(
            "".join(
                f"{release_all.sha256sum(directory / name)}  {name}\n" for name in names
            ),
            encoding="utf-8",
            newline="\n",
        )

        def gh(action, _repository, _version, *options):
            if action == "view":
                return json.dumps(
                    {"assets": [{"name": path.name} for path in directory.iterdir()]}
                )
            if action == "upload":
                shutil.copy2(options[0], directory)
                return ""
            pattern = options[3] if len(options) > 2 else "*"
            for path in directory.glob(pattern):
                shutil.copy2(path, options[1])
            return ""

        patcher = patch.object(tool, "gh_release", gh)
        patcher.start()
        self.addCleanup(patcher.stop)
        return directory

    def test_key_is_declared_in_both_programs_and_older_keys_are_kept(self) -> None:
        first = self.create_key()
        self.key.unlink()
        self.key.with_name("ohana-release.pub").unlink()
        second = self.create_key()

        for module in self.modules:
            self.assertEqual(tool.known_keys(module), (first, second))
        with self.assertRaisesRegex(ReleaseError, "existe déjà"):
            tool.create_key()
        tool.require_key()

    def test_release_is_refused_without_a_usable_key(self) -> None:
        with self.assertRaisesRegex(ReleaseError, "create-key"):
            tool.require_key()
        self.create_key("phrase secrète d'essai")
        with (
            patch.object(tool.sys, "stdin", StringIO()),
            self.assertRaisesRegex(ReleaseError, "phrase secrète"),
        ):
            tool.require_key()
        text = self.modules[1].read_text(encoding="utf-8")
        self.modules[1].write_text(
            tool.KEYS_BLOCK.sub("RELEASE_KEYS: tuple[str, ...] = ()\n", text),
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ReleaseError, "pas déclarée"):
            tool.require_key()

    def test_signature_is_bound_to_the_release_and_replaced_on_retry(self) -> None:
        self.create_key()
        sums = self.publish("agent.whl") / "SHA256SUMS"

        for _ in range(2):
            signature = tool.sign(AGENT, "1.64.0", sums)

        self.assertEqual(
            set(tool.verify(AGENT, "1.64.0", sums, signature)), {"agent.whl"}
        )
        with self.assertRaises(ReleaseError):
            tool.verify(AGENT, "1.65.0", sums, signature)
        with self.assertRaises(ReleaseError):
            tool.verify(tool.find_repository("vision"), "1.64.0", sums, signature)

    def test_published_release_is_signed_only_if_its_files_match(self) -> None:
        self.create_key()
        published = self.publish("agent.whl", "dns.example.yaml")
        self.assertFalse(tool.is_signed(AGENT, "1.63.0"))

        (published / "agent.whl").write_bytes(b"remplace")
        with self.assertRaisesRegex(ReleaseError, "rien n'est signé"):
            tool.sign_published(AGENT, "1.63.0")
        self.assertFalse((published / "SHA256SUMS.sig").exists())

        (published / "agent.whl").write_bytes(b"contenu de agent.whl")
        tool.sign_published(AGENT, "1.63.0")
        self.assertTrue(tool.is_signed(AGENT, "1.63.0"))

    def test_platform_release_requires_signed_components(self) -> None:
        manifest = (
            release_all.ROOT / "Ohana-Platform/release-manifest.yaml"
        ).read_text(encoding="utf-8")
        asked = []

        def is_signed(repository, _version):
            asked.append(repository.key)
            return repository.key != "shizune"

        with (
            patch.object(tool, "is_signed", is_signed),
            self.assertRaisesRegex(ReleaseError, "sign shizune="),
        ):
            tool.require_signed_components(manifest)
        self.assertIn("agent", asked)

    def test_a_release_that_cannot_be_signed_changes_nothing(self) -> None:
        state = release_all.GitState(" M x", 0, 0)
        with (
            patch.object(release_all, "begin_log"),
            patch.object(release_all, "progress"),
            patch.object(release_all, "inspect_git_state", return_value=state),
            patch.object(release_all, "ask_yes_no", return_value=True),
            patch.object(release_all, "ensure_one_release_a_day"),
            patch.object(release_all, "update_version_references") as update,
            patch.object(release_all, "run") as run,
            self.assertRaisesRegex(ReleaseError, "create-key"),
        ):
            release_all.process_repository(AGENT)
        update.assert_not_called()
        run.assert_not_called()

    def test_installer_and_katsuyu_share_the_same_verification(self) -> None:
        programs = (
            release_all.ROOT / "Ohana-Installer/src/ohana_installer",
            release_all.ROOT / "Ohana-Katsuyu/ohana_katsuyu",
        )
        for name in ("release_signature.py", "release_keys.py"):
            first, second = ((item / name).read_text("utf-8") for item in programs)
            self.assertEqual(first, second, name)


if __name__ == "__main__":
    unittest.main()
