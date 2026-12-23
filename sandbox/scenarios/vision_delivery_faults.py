"""Agent keeps delivering to Vision through cuts, refusals and a locked database.

Three faults each stopped the chain until a restart: a connection cut while
waiting for the response killed the delivery thread, a refused observation was
resent forever ahead of all the others, and an observation stored without its
incident (locked database) passed for a mere duplicate when resent.

Real HTTP client, SQLite outbox, delivery thread and Vision/uvicorn. A local
TCP relay cuts the connections; the locked database is simulated once.
"""

from __future__ import annotations

import asyncio
import socket
import sqlite3
import tempfile
import threading
import time
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import uvicorn
from ohana_agent.observation.exporters.durable_vision_client import DurableVisionClient
from ohana_agent.observation.exporters.http_vision_client import HttpVisionClient
from ohana_agent.observation.exporters.vision_client_error import VisionClientError
from ohana_agent.observation.exporters.vision_observation_outbox import (
    VisionObservationOutbox,
)
from ohana_vision.web.app import create_app
from ohana_vision.web.bootstrap import build_application_context


class CuttingRelay:
    """Relay TCP to Vision, closing the next ``cuts`` connections unanswered."""

    def __init__(self, target: tuple[str, int]) -> None:
        self.target = target
        self.cuts = 0
        self.cut_count = 0
        self._listener = socket.create_server(("127.0.0.1", 0))
        self.port = self._listener.getsockname()[1]
        threading.Thread(target=self._accept, daemon=True).start()

    def _accept(self) -> None:
        while True:
            try:
                client, _ = self._listener.accept()
            except OSError:
                return
            threading.Thread(target=self._serve, args=(client,), daemon=True).start()

    def _serve(self, client: socket.socket) -> None:
        with client:
            if self.cuts > 0:
                self.cuts -= 1
                client.recv(65536)
                self.cut_count += 1
                return
            try:
                with socket.create_connection(self.target) as upstream:
                    sender = threading.Thread(
                        target=self._pump, args=(client, upstream), daemon=True
                    )
                    sender.start()
                    self._pump(upstream, client)
            except OSError:
                return

    @staticmethod
    def _pump(source: socket.socket, sink: socket.socket) -> None:
        try:
            while data := source.recv(65536):
                sink.sendall(data)
        except OSError:
            return

    def close(self) -> None:
        self._listener.close()


def _wait(predicate, timeout: float = 5.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if result := predicate():
            return result
        time.sleep(0.02)
    return None


def _payload(status: str, capability: str) -> dict:
    return {
        "observation_id": str(uuid4()),
        "capability_id": capability,
        "service_id": "dns-primary",
        "node_id": "infra-01",
        "status": status,
        "observed_at": datetime.now(UTC).isoformat(),
        "metadata": {},
    }


def run() -> dict:
    checks: list[tuple[str, bool]] = []
    with tempfile.TemporaryDirectory(prefix="ohana-vision-faults-") as tmp:
        root = Path(tmp)
        context = build_application_context(database_path=root / "vision.db")
        listener = socket.create_server(("127.0.0.1", 0))
        server = uvicorn.Server(
            uvicorn.Config(create_app(context=context), log_level="critical")
        )
        vision = threading.Thread(
            target=lambda: asyncio.run(
                server.serve(sockets=[listener]), loop_factory=asyncio.SelectorEventLoop
            ),
            daemon=True,
        )
        vision.start()
        relay = CuttingRelay(listener.getsockname())
        base = f"http://127.0.0.1:{relay.port}/api"
        http = HttpVisionClient(
            f"{base}/observations", f"{base}/infrastructure", timeout_seconds=5
        )
        delivery = DurableVisionClient(
            http, VisionObservationOutbox(root / "outbox.db"), retry_seconds=0.05
        )

        def stored() -> set[str]:
            return {
                str(item.observation_id) for item in context.observation_store.history()
            }

        try:
            assert _wait(lambda: server.started)
            relay.cuts = 1
            first = _payload("healthy", "dns.resolve")
            delivery.start()
            delivery.send_observation(first)
            arrived = _wait(lambda: first["observation_id"] in stored())
            checks.append(
                (
                    "Connexion coupée avant la réponse : l'observation arrive quand même",
                    relay.cut_count == 1 and bool(arrived),
                )
            )

            relay.cuts = 1
            try:
                http.send_infrastructure({})
                outcome = None
            except Exception as error:  # noqa: BLE001 - its type is the check.
                outcome = error
            checks.append(
                (
                    "Instantané d'infrastructure coupé : erreur que l'Agent sait traiter",
                    isinstance(outcome, VisionClientError),
                )
            )

            refused = _payload("statut-inconnu", "dns.resolve")
            following = _payload("healthy", "ntp.offset")
            delivery.send_observation(refused)
            delivery.send_observation(following)
            passed = _wait(lambda: following["observation_id"] in stored())
            checks.append(
                (
                    "Observation refusée (422) : abandonnée, la suivante est livrée",
                    bool(passed)
                    and refused["observation_id"] not in stored()
                    and bool(_wait(lambda: delivery.pending_count == 0)),
                )
            )

            apply = context.incident_store.process
            failures = []

            def locked_once(observation):
                if not failures:
                    failures.append(observation.observation_id)
                    raise sqlite3.OperationalError("database is locked")
                return apply(observation)

            context.incident_store.process = locked_once
            outage = _payload("unavailable", "dns.resolve")
            delivery.send_observation(outage)
            incidents = _wait(context.incident_store.list) or ()
            checks.append(
                (
                    "Base verrouillée après l'enregistrement : le renvoi ouvre l'incident",
                    len(failures) == 1
                    and len(incidents) == 1
                    and incidents[0].occurrence_count == 1,
                )
            )
            checks.append(
                (
                    "Fin de parcours : file vide, chaque observation présente une fois",
                    bool(_wait(lambda: delivery.pending_count == 0))
                    and stored()
                    == {item["observation_id"] for item in (first, following, outage)},
                )
            )
        finally:
            delivery.stop()
            relay.close()
            server.should_exit = True
            vision.join(timeout=10)
            listener.close()
            context.observation_store.close()
            context.incident_store.close()
    return {
        "passed": all(value for _, value in checks),
        "checks": checks,
        "details": {
            "portée": "Client HTTP, file SQLite, fil d'envoi et Vision réels",
            "limites": "Coupures par un relais TCP local, verrou SQLite simulé une fois",
        },
    }
