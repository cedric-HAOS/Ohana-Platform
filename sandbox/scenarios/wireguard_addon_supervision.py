"""WireGuard served by a Home Assistant add-on, and a retired server's incident.

On 4 December the Internet box changed: WireGuard moved from Freebox OS to the
Home Assistant add-on. The Agent could only query Freebox OS, and the incident
of the disabled Freebox service stayed active forever, since a disabled service
is never observed again.

The Agent's real WireGuard builder, plugin and Home Assistant client query a
local HTTP server standing in for Home Assistant; the incident is closed by the
production bootstrap, as at an Agent restart.
"""

from __future__ import annotations

import json
import os
import tempfile
import threading
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from unittest.mock import patch
from uuid import uuid4

import ohana_agent
import yaml
from ohana_agent.configuration.builders.infrastructure_builder import (
    InfrastructureBuilder,
)
from ohana_agent.configuration.builders.wireguard import (
    WireGuardConfigurationBuilder,
)
from ohana_agent.configuration.loaders.infrastructure_loader import (
    InfrastructureLoader,
)
from ohana_agent.configuration.wireguard import WireGuardPluginConfig
from ohana_agent.observation import Observation, ObservationStatus
from ohana_agent.plugins.wireguard.plugin import WireGuardPlugin
from ohana_agent.runtime.bootstrap import build_production_agent
from ohana_agent.runtime.plugin_catalog import build_wireguard_tasks
from ohana_agent.tsunade.expertise import TsunadeExpertiseService

SERVICE = "wireguard-sandbox"
ENTITY = "binary_sensor.wireguard_running"
TOKEN = "sandbox-token"


class HomeAssistant(BaseHTTPRequestHandler):
    state = "on"

    def do_GET(self) -> None:
        authorized = self.headers.get("Authorization") == f"Bearer {TOKEN}"
        found = self.path == f"/api/states/{ENTITY}"
        self.send_response(200 if authorized and found else 401)
        self.end_headers()
        if authorized and found:
            body = {"entity_id": ENTITY, "state": type(self).state}
            self.wfile.write(json.dumps(body).encode())

    def log_message(self, *args: Any) -> None:
        pass


class SilentVision:
    def send_infrastructure(self, payload: dict[str, Any]) -> None:
        del payload

    def send_observation(self, payload: dict[str, Any]) -> None:
        del payload


def _infrastructure(
    agent_root: Path, target: Path, *, port: int, enabled: bool
) -> None:
    data = yaml.safe_load(
        (agent_root / "config" / "infrastructure.yaml").read_text(encoding="utf-8")
    )
    services = data["services"]
    services[:] = [item for item in services if item.get("type") != "wireguard"]
    node = data["nodes"][0]
    node["endpoint"] = {"type": "ip", "address": "127.0.0.1"}
    services.append(
        {
            "id": SERVICE,
            "name": "WireGuard Home Assistant",
            "type": "wireguard",
            "node": node["id"],
            "port": port,
            "implementation": "Home Assistant",
            "enabled": enabled,
            "critical": True,
            "metadata": {"scheme": "http", "entity_id": ENTITY},
        }
    )
    target.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")


def _application(root: Path) -> Path:
    (root / "management.token").write_text("management-secret\n", encoding="utf-8")
    (root / "katsuyu.token").write_text("worker-secret\n", encoding="utf-8")
    application = root / "shikamaru.yaml"
    application.write_text(
        f"""\
version: 1

agent:
  name: Shikamaru
  environment: test

vision:
  enabled: true
  observation_url: http://127.0.0.1:8000/api/observations
  infrastructure_url: http://127.0.0.1:8000/api/infrastructure

administration:
  enabled: true
  token_file: {(root / "management.token").as_posix()}

  jobs:
    enabled: true
    database_path: {(root / "distributed-jobs.db").as_posix()}
    worker_token_file: {(root / "katsuyu.token").as_posix()}

  dhcp:
    enabled: false
""",
        encoding="utf-8",
    )
    return application


def run() -> dict:
    agent_root = Path(ohana_agent.__file__).resolve().parents[2]
    checks: list[tuple[str, bool]] = []
    details: dict[str, str] = {}
    server = ThreadingHTTPServer(("127.0.0.1", 0), HomeAssistant)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    previous_directory = Path.cwd()
    try:
        with tempfile.TemporaryDirectory(prefix="ohana-sandbox-wireguard-") as tmp:
            root = Path(tmp)
            infrastructure = root / "infrastructure.yaml"
            _infrastructure(
                agent_root, infrastructure, port=server.server_port, enabled=True
            )
            plugin_config = root / "wireguard.yaml"
            plugin_config.write_text(
                f"enabled: true\naccess_token: {TOKEN}\nretries: 0\n", encoding="utf-8"
            )

            config = WireGuardConfigurationBuilder().build(
                InfrastructureBuilder().build(
                    InfrastructureLoader().load(infrastructure)
                ),
                WireGuardPluginConfig(access_token=TOKEN, retries=0),
            )
            plugin = WireGuardPlugin(config=config)
            task = build_wireguard_tasks(
                wireguard_config=config,
                interval_seconds=60,
                start_at=datetime.now(UTC),
            )[0]
            running = plugin.execute(**task.arguments)
            HomeAssistant.state = "off"
            stopped = plugin.execute(**task.arguments)
            checks += [
                ("Module démarré (entité « on ») : WireGuard sain", running.success),
                (
                    "Module arrêté (entité « off ») : WireGuard en défaut",
                    not stopped.success,
                ),
            ]
            details["message à l'arrêt"] = stopped.message

            application = _application(root)

            def states(*, enabled: bool, incident_id: Any) -> tuple[Any, str]:
                """Start the Agent on this topology and read the incident."""
                _infrastructure(
                    agent_root,
                    infrastructure,
                    port=server.server_port,
                    enabled=enabled,
                )
                with patch.object(
                    TsunadeExpertiseService, "start", new=lambda *_a, **_k: None
                ):
                    agent = build_production_agent(
                        application_config_path=application,
                        infrastructure_config_path=infrastructure,
                        wireguard_config_path=plugin_config,
                        vision_client=SilentVision(),  # type: ignore[arg-type]
                    )
                service = agent.administration_runtime.service
                incidents = service.incident_repository
                try:
                    if incident_id is None:
                        opened = incidents.process(
                            Observation(
                                node=task.metadata["node_id"] or SERVICE,
                                service=SERVICE,
                                capability="wireguard.status",
                                status=ObservationStatus.DEGRADED,
                                success=False,
                                message=stopped.message,
                                source="wireguard.status",
                                id=uuid4(),
                                timestamp=datetime.now(UTC),
                            )
                        )
                        return opened.incident_id, opened.state
                    incident = incidents.get(incident_id)
                    return incident_id, incident.state
                finally:
                    service.job_repository.close()
                    incidents.close()
                    if getattr(service, "preventive_monitor", None) is not None:
                        service.preventive_monitor.close()

            os.chdir(agent_root)
            incident_id, opened_state = states(enabled=True, incident_id=None)
            _, kept_state = states(enabled=True, incident_id=incident_id)
            _, retired_state = states(enabled=False, incident_id=incident_id)
            os.chdir(previous_directory)
            checks += [
                (
                    "Redémarrage, serveur toujours déclaré : incident conservé",
                    opened_state == "active" and kept_state == "active",
                ),
                (
                    "Serveur désactivé : l'incident est clos au redémarrage",
                    retired_state == "resolved",
                ),
            ]
    finally:
        os.chdir(previous_directory)
        server.shutdown()
        server.server_close()

    details["portée"] = (
        "Builder, tâche, plugin, client Home Assistant et bootstrap Agent réels ; "
        "API Home Assistant simulée par un serveur HTTP local"
    )
    return {
        "passed": all(value for _, value in checks),
        "checks": checks,
        "details": details,
    }
