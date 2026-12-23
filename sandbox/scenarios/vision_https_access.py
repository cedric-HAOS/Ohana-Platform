"""Vision in HTTPS behind a password, without cutting off the programs.

The certificate comes from Ohana-Installer, the service is the real
``ohana-vision`` process on its two listeners, and the Agent delivers with its
real HTTP client. A person needs the password; the Agent and Home Assistant do
not notice anything; a new password closes the sessions of a running service.
"""

from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from ohana_agent.observation.exporters.http_vision_client import HttpVisionClient
from ohana_agent.tsunade.preventive_expiry import read_certificate_file
from production.recette import HOST, open_vision_session

REPOSITORIES = Path(__file__).resolve().parents[3]
INSTALLER_SOURCE = REPOSITORIES / "Ohana-Installer" / "src"
NAME = "vision.ohana.lan"
PASSWORD = "mot de passe de la Sandbox"
NEXT_PASSWORD = "un autre mot de passe"


def _free_port() -> int:
    with socket.create_server(("127.0.0.1", 0)) as listener:
        return listener.getsockname()[1]


def _status(url: str, opener=urllib.request.urlopen, **options) -> int:
    try:
        with opener(urllib.request.Request(url, **options), timeout=5) as response:
            return response.status
    except urllib.error.HTTPError as error:
        return error.code


def _observation() -> dict:
    return {
        "observation_id": str(uuid4()),
        "capability_id": "dns.resolve",
        "service_id": "dns-primary",
        "node_id": "infra-01",
        "status": "healthy",
        "observed_at": datetime.now(UTC).isoformat(),
        "metadata": {},
    }


class VisionProcess:
    """The real command, started and stopped as systemd does."""

    def __init__(self, root: Path, http_port: int) -> None:
        self.command = [
            *(sys.executable, "-m", "ohana_vision.main"),
            *("--config", str(root / "vision.yaml")),
        ]
        self.environment = {
            **os.environ,
            "PYTHONPATH": os.pathsep.join(path for path in sys.path if path),
            "PYTHONIOENCODING": "utf-8",
        }
        self.log = root / "vision.log"
        self.vitals = f"http://127.0.0.1:{http_port}/api/runtime/vitals"
        self.process: subprocess.Popen | None = None

    def set_password(self, password: str) -> bool:
        completed = subprocess.run(
            [*self.command, "--set-password"],
            input=f"{password}\n",
            env=self.environment,
            capture_output=True,
            encoding="utf-8",
            timeout=30,
            check=False,
        )
        return completed.returncode == 0

    def start(self) -> None:
        with self.log.open("ab") as log:
            self.process = subprocess.Popen(
                self.command, env=self.environment, stdout=log, stderr=log
            )
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                break
            try:
                if _status(self.vitals) == 200:
                    return
            except OSError:
                time.sleep(0.1)
        raise RuntimeError(self.log.read_text(encoding="utf-8", errors="replace")[-2000:])

    def stop(self) -> None:
        if self.process is not None:
            self.process.terminate()
            self.process.wait(timeout=15)
            self.process = None


def run() -> dict:
    if str(INSTALLER_SOURCE) not in sys.path:
        sys.path.insert(0, str(INSTALLER_SOURCE))
    from ohana_installer.vision_access import (  # noqa: PLC0415
        VisionCertificates,
        add_security_section,
    )

    openssl = shutil.which("openssl")
    if openssl is None:
        return {
            "passed": False,
            "checks": [("openssl est installé", False)],
            "details": {},
        }

    checks: list[tuple[str, bool]] = []
    with tempfile.TemporaryDirectory(
        prefix="ohana-vision-https-", ignore_cleanup_errors=True
    ) as temporary:
        root = Path(temporary)
        http_port, https_port = _free_port(), _free_port()
        plain = f"http://127.0.0.1:{http_port}"
        secure = f"https://127.0.0.1:{https_port}"
        certificates = VisionCertificates(
            tls_directory=root / "tls",
            authority_directory=root / "authority",
            openssl_path=Path(openssl),
            secure_ownership=False,
        )
        certificates.issue(name=NAME, address="127.0.0.1")
        configuration = root / "vision.yaml"
        configuration.write_text(
            f"environment: production\nserver:\n  host: 127.0.0.1\n  port: {http_port}\n"
            f"storage:\n  database_path: {(root / 'vision.db').as_posix()}\n",
            encoding="utf-8",
        )
        add_security_section(configuration, name=NAME, certificates=certificates)
        configuration.write_text(
            configuration.read_text(encoding="utf-8")
            .replace("https_port: 8443", f"https_port: {https_port}")
            .replace("/var/lib/ohana-vision/access.db", (root / "access.db").as_posix()),
            encoding="utf-8",
        )
        authority = certificates.public_authority.read_text(encoding="ascii")
        vision = VisionProcess(root, http_port)
        delivered = _observation()
        try:
            checks.append(("Mot de passe défini par la commande", vision.set_password(PASSWORD)))
            vision.start()

            HttpVisionClient(
                f"{plain}/api/observations", f"{plain}/api/infrastructure", timeout_seconds=5
            ).send_observation(delivered)
            checks.append(
                (
                    "HTTP : l'Agent livre, Home Assistant lit l'état, rien d'autre ne passe",
                    _status(vision.vitals) == 200
                    and _status(f"{plain}/api/observations") == 403
                    and _status(
                        f"{plain}/api/administration/agent/system-updates/reboot",
                        method="POST",
                    )
                    == 403,
                )
            )

            try:
                open_vision_session(secure, authority, "mauvais mot de passe")
                refused = False
            except urllib.error.HTTPError as error:
                refused = error.code == 401
            checks.append(("HTTPS : un mauvais mot de passe est refusé", refused))

            session = open_vision_session(secure, authority, PASSWORD)
            with session.open(f"{secure}/api/observations", timeout=5) as response:
                visible = delivered["observation_id"] in response.read().decode()
            checks.append(
                ("HTTPS : une fois connecté, l'observation de l'Agent est visible", visible)
            )

            vision.stop()
            vision.start()
            checks.append(
                (
                    "Redémarrage de Vision : l'appareil reste connecté",
                    _status(f"{secure}/api/observations", session.open) == 200,
                )
            )

            changed = vision.set_password(NEXT_PASSWORD)
            checks.append(
                (
                    "Nouveau mot de passe, service en marche : l'ancienne session est fermée",
                    changed and _status(f"{secure}/api/observations", session.open) == 401,
                )
            )
        finally:
            vision.stop()

        days = (read_certificate_file(certificates.certificate) - datetime.now(UTC)).days
        checks.append(("L'Agent lit la fin du certificat (825 jours)", 823 <= days <= 825))
    return {
        "passed": all(value for _, value in checks),
        "checks": checks,
        "details": {
            "portée": "Certificat d'Installer, commande ohana-vision, client de l'Agent et "
            f"connexion de la recette (en production : {HOST})",
            "limites": "Tout vient de cette machine : le refus d'un autre appareil en HTTP "
            "est couvert par les tests de Vision",
        },
    }
