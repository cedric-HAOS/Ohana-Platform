"""Real HTTPS worker, local llama.cpp inference and browser-driven Vision cycle."""

from __future__ import annotations

import asyncio
import json
import os
import re
import secrets
import socket
import subprocess
import sys
from collections import Counter
from contextlib import ExitStack
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic, sleep
from types import SimpleNamespace
from uuid import uuid4
from zoneinfo import ZoneInfo

import uvicorn
from ohana_agent.api.http import AdministrationHTTPServer
from ohana_agent.api.service import AdministrationService
from ohana_agent.host.dhcp import DnsmasqDHCPRepository
from ohana_agent.infrastructure.repository import InfrastructureConfigurationRepository
from ohana_agent.jobs.log_sources import LogSourceBroker
from ohana_agent.jobs.repository import DistributedJobRepository
from ohana_agent.observation import Observation, ObservationStatus
from ohana_agent.plugins.backup.archive_integrity import ArchiveIntegrityReporter
from ohana_agent.plugins.backup.archive_verifier import ArchiveVerifier
from ohana_agent.plugins.backup.config import BackupConfig, BackupTarget
from ohana_agent.plugins.backup.icloud_connectivity import ICloudConnectivityStatus
from ohana_agent.tsunade.companion_overview import services_overview
from ohana_agent.tsunade.expertise import TsunadeExpertiseService
from ohana_agent.tsunade.incidents import TsunadeIncidentRepository
from ohana_agent.tsunade.local_time import paris_now
from ohana_agent.tsunade.preventive import TsunadePreventiveMonitor
from ohana_vision.configuration import ApplicationConfiguration
from ohana_vision.web.bootstrap import build_application
from playwright.sync_api import expect, sync_playwright
from starlette.staticfiles import StaticFiles
from scenarios._archives import REMOTE, DirectoryRemote, age_body, publish_haos
from scenarios._support import NoProbes
from scenarios.supervised_repair_cycle import DnsmasqStopped
from ohana_agent.tsunade.incident_summary import incident_assessment

from integration.home_assistant import HomeAssistantHistory
from integration.lifecycle import certificate, stop_worker

DEFAULT_MODEL = "Ministral-3-14B-Reasoning-2512-Q4_K_M.gguf"
DEFAULT_SHA256 = "fe08ca2158cd7438211ec6a4e5256d31bc980f016e3f5b635fe91fe6848d461c"


class ObservedServer(AdministrationHTTPServer):
    """Observe response status without logging headers, tokens or journal bodies."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.responses = Counter()

    async def _dispatch(self, request):
        # Agent 1.30 serves its listeners with aiohttp: the former
        # http.server handler class no longer exists.
        response = await super()._dispatch(request)
        path = request.raw_path.split("?", 1)[0]
        self.responses[(request.method, path, response.status)] += 1
        return response


def _wait(label, predicate, *, timeout, worker=None, page=None):
    deadline = monotonic() + timeout
    next_update = monotonic() + 15
    while monotonic() < deadline:
        value = predicate()
        if value:
            return value
        if worker is not None and worker.poll() is not None:
            raise RuntimeError(f"Worker arrêté prématurément pendant : {label}")
        if monotonic() >= next_update:
            print(f"En cours : {label}", flush=True)
            next_update = monotonic() + 15
        if page is None:
            sleep(0.2)
        else:
            page.wait_for_timeout(200)
    raise TimeoutError(f"Délai dépassé ({timeout}s) : {label}")

def _open_incident(page, incident_id=None):
    """Vision's Tsunade incidents tab; with an incident, its row selected.

    Vision remembers the last Tsunade tab for the session, and an incident's
    card, its buttons and its dossier sit beside the table, for the selected
    row only: selecting the row also opens the dossier.
    """
    page.locator('[data-navigation-target="incidents"]').click()
    page.locator('[data-tsunade-tab="incidents"]').click()
    if incident_id is not None:
        row = page.locator(f'[data-tsunade-select="{incident_id}"]')
        expect(row).to_be_visible(timeout=20000)
        row.click()


def _serve_vision(server, listener):
    """Serve Vision on a selector loop, as it runs on Linux in production.

    Uvicorn picks the Windows Proactor loop by default. When a Chromium
    connection is reset (WinError 10054), CPython 3.13's
    ``_ProactorBasePipeTransport._call_connection_lost`` raises on
    ``socket.shutdown()`` before ``Server._detach()``: the server keeps a
    phantom connection and ``wait_closed()`` — awaited by Uvicorn even under
    ``force_exit`` — never returns. The selector transport only closes its
    socket, so every connection is detached and shutdown completes.
    """

    asyncio.run(server.serve(sockets=[listener]), loop_factory=asyncio.SelectorEventLoop)


def _stop_vision(server, thread):
    """Stop Uvicorn; the selector loop needs no wake-up of a pending accept."""

    server.should_exit = True
    thread.join(timeout=10)
    if thread.is_alive():
        server.force_exit = True
        thread.join(timeout=5)
    if thread.is_alive():
        raise RuntimeError("Vision ne s'est pas arrêté après arrêt forcé")


def _model_settings(args):
    cache = args.katsuyu.resolve() / ".benchmark-cache"
    runtime = args.ai_runtime or cache / "runtime-b10545" / "llama-server.exe"
    model = args.ai_model or cache / "models" / DEFAULT_MODEL
    digest = args.ai_model_sha256 or (DEFAULT_SHA256 if not args.ai_model else None)
    if not runtime.is_file() or not model.is_file():
        raise FileNotFoundError(
            "Moteur/modèle IA absent : préciser --ai-runtime et --ai-model"
        )
    if not digest:
        raise ValueError("Un modèle personnalisé exige --ai-model-sha256")
    if not 2048 <= args.ai_context_size <= 32768:
        raise ValueError("--ai-context-size doit être compris entre 2048 et 32768")
    return runtime.resolve(), model.resolve(), digest


def _preventive_views(page, context, browser, preventive, service, output, report, check):
    """Phase 4: detail and rules in Vision, the essential in Shizune."""
    today = datetime.now(ZoneInfo("Europe/Paris"))
    boot = today - timedelta(days=30)
    for day, disk in enumerate((70.0, 71.2, 72.1, 73.4, 74.5)):
        at = today - timedelta(days=4 - day)
        preventive.record_host_health(
            Observation(
                node="infra-01",
                service="ohana-host",
                capability="host.health",
                status=ObservationStatus.HEALTHY,
                success=True,
                message="Host healthy",
                source="host-health",
                timestamp=at,
                metadata={
                    "host_health": {
                        "disk_percent": disk,
                        "host_uptime_seconds": int((at - boot).total_seconds()),
                        "agent_restarts": 0,
                    }
                },
            )
        )
    title = "INFRA-01 : espace disque en hausse depuis 5 jours"
    page.reload(wait_until="networkidle")
    page.locator('[data-navigation-target="incidents"]').click()
    page.locator('[data-tsunade-tab="preventive"]').click()
    section = page.locator("#tsunade-preventive")
    expect(section).to_contain_text(title, timeout=15000)
    expect(section).to_contain_text("Aucune intervention nécessaire.")
    # Every rule opened at once: the page must stay navigable (the watch tab
    # scrolls on its own, and the incident table keeps its height).
    section.locator("details[data-check]").evaluate_all(
        "elements => elements.forEach((element) => { element.open = true; })"
    )
    expect(section).to_contain_text("hausse médiane d'au moins 0,5 point par jour")
    expect(section).to_contain_text("INFRA-01 : 74,5 %, +1,2 point/jour")
    layout = page.evaluate(
        """() => {
            const watch = document.querySelector("#tsunade-panel-preventive");
            watch.scrollTop = 120;
            return {
                watchScrolls: watch.scrollHeight > watch.clientHeight && watch.scrollTop > 0,
                panel: document.querySelector(".incidents-panel").offsetHeight,
                view: window.innerHeight,
            };
        }"""
    )
    section.scroll_into_view_if_needed()
    page.screenshot(path=str(output / "vision-preventive.png"))
    report["screenshots"].append("vision-preventive.png")
    page.locator('[data-tsunade-tab="incidents"]').click()
    layout["tableHeight"] = page.evaluate(
        "() => document.querySelector('.incidents-table-scroll').clientHeight"
    )
    page.locator('[data-tsunade-tab="preventive"]').click()
    check(
        "Vision détaille la maintenance préventive et ses règles sans bloquer la page",
        layout["tableHeight"] >= 200
        and layout["watchScrolls"]
        and layout["panel"] <= layout["view"],
    )

    # Shizune renders the real companion payload of the Agent service.
    service.incident_repository.process(
        Observation(
            node="zwave-01",
            service="dns-primary",
            capability="dns.resolve",
            status=ObservationStatus.HEALTHY,
            success=True,
            message="DNS resolution succeeded.",
            source="dns.resolve",
            timestamp=datetime.now(ZoneInfo("Europe/Paris")),
            latency_ms=4.6,
        )
    )
    summary = service.read_companion_summary()
    # The tile mapping needs the configured service types (unit-tested in Agent).
    summary["services"] = services_overview(
        service.incident_repository.capability_states(), {"dns-primary": "dns"}
    )
    shizune = browser.new_context(
        viewport={"width": 390, "height": 844}, service_workers="block"
    )
    try:
        phone = shizune.new_page()
        payloads = {
            "/summary": summary,
            "/requests": {"requests": []},
            "/activity": {"activity": []},
        }

        gateway_down = {"value": False}

        def fulfil(route):
            path = route.request.url.split("/api/shizune", 1)[1].split("?")[0]
            if gateway_down["value"]:
                route.fulfill(status=502, json={"detail": "Agent injoignable"})
                return
            route.fulfill(json=payloads.get(path, {}))

        phone.route("**/api/shizune/**", fulfil)
        base = page.url.split("/ui/")[0]
        phone.goto(base + "/shizune/", wait_until="networkidle")
        phone.evaluate(
            """() => new Promise((resolve, reject) => {
                localStorage.setItem('ohana-shizune-device-id', 'pwa-sandbox');
                const request = indexedDB.open('ohana-shizune', 1);
                request.onupgradeneeded = () => request.result.createObjectStore('secrets');
                request.onerror = () => reject(request.error);
                request.onsuccess = () => {
                    const tx = request.result.transaction('secrets', 'readwrite');
                    tx.objectStore('secrets').put('sandbox-token', 'companion-token');
                    tx.oncomplete = () => { request.result.close(); resolve(); };
                    tx.onerror = () => reject(tx.error);
                };
            })"""
        )
        phone.reload(wait_until="networkidle")
        card = phone.locator(".section.preventive")
        expect(card).to_contain_text(title, timeout=15000)
        expect(card).to_contain_text("Aucune intervention nécessaire.")
        phone.screenshot(path=str(output / "shizune-preventive.png"), full_page=True)
        report["screenshots"].append("shizune-preventive.png")
        check(
            "Shizune affiche la synthèse préventive courte, sans les preuves",
            "hausse médiane" not in card.inner_text()
            and phone.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth + 1"
            ),
        )
        _shizune_phase7(phone, payloads, gateway_down, summary, output, report, check)
    finally:
        shizune.close()


def _shizune_phase7(phone, payloads, gateway_down, summary, output, report, check):
    """Phase 7: plain Konoha state, decision follow-up, explicit sync loss."""
    state = {"healthy": "stable", "degraded": "dégradé", "critical": "critique"}[
        summary["konoha_state"]
    ]
    card = phone.locator(".state-card")
    expect(card).to_contain_text(f"Konoha : {state}", timeout=15000)
    check(
        "Shizune affiche l'état de Konoha avec son icône, sans détail technique",
        card.locator("img").count() == 1
        and "host.health" not in phone.locator("#app").inner_text(),
    )

    services = phone.locator(".tiles")
    expect(services).to_contain_text("DNS")
    expect(services).to_contain_text("4,6 ms")
    check(
        "Shizune montre les services essentiels avec la durée du test",
        services.locator(".tile").count() == 1,
    )
    logs = phone.locator("section:has-text('Journaux par équipement')")
    expect(logs).to_contain_text("INFRA-01")
    expect(logs).to_contain_text("LINKY-01")
    expect(logs.locator(".block-sub")).to_have_text(
        __import__("re").compile(r"Dernier contrôle|Aucun contrôle terminé")
    )
    check(
        "Shizune détaille les journaux par équipement",
        logs.locator(".log-row").count() == 4,
    )

    incident_id = "11111111-1111-1111-1111-111111111111"
    answered = {
        "request_id": "22222222-2222-2222-2222-222222222222",
        "incident_id": incident_id,
        "kind": "repair_authorization",
        "context": "x",
        "question": "Autoriser le redémarrage supervisé de chrony ?",
        "choices": ["AUTHORIZE", "REFUSE"],
        "state": "answered",
        "answer": "AUTHORIZE",
        "created_at": "2026-09-29T17:00:00+02:00",
        "expires_at": "2099-01-01T00:00:00+02:00",
        "answered_at": datetime.now(ZoneInfo("Europe/Paris")).isoformat(),
    }
    payloads["/requests/recent"] = {"requests": [answered]}
    payloads["/activity"] = {
        "activity": [
            {
                "activity_id": "a1",
                "occurred_at": datetime.now(ZoneInfo("Europe/Paris")).isoformat(),
                "kind": "result",
                "title": "chrony a redémarré : le service répond de nouveau.",
                "incident_id": incident_id,
            }
        ]
    }
    phone.locator('.nav-item[data-view="home"]').click()
    phone.locator('[data-action="refresh"]').click()
    phone.locator('.nav-item[data-view="decisions"]').click()
    recent = phone.locator("#app .decision-row")
    expect(recent).to_contain_text("Vous avez autorisé", timeout=15000)
    expect(recent).to_contain_text("le service répond de nouveau")
    phone.screenshot(path=str(output / "shizune-decision.png"), full_page=True)
    report["screenshots"].append("shizune-decision.png")
    check("Shizune relie une décision à son issue (Décisions récentes)", True)

    gateway_down["value"] = True
    phone.locator('.nav-item[data-view="home"]').click()
    phone.locator('[data-action="refresh"]').click()
    lost = phone.locator("#app .sync-warning")
    expect(lost).to_contain_text(
        re.compile(r"Connexion indisponible : données du \d\d/\d\d"), timeout=15000
    )
    phone.screenshot(path=str(output / "shizune-sync-lost.png"), full_page=True)
    report["screenshots"].append("shizune-sync-lost.png")
    check(
        "Shizune signale la perte de connexion et garde les dernières données",
        phone.locator(".state-card").is_visible(),
    )
    gateway_down["value"] = False
    lost.get_by_role("button", name="Réessayer").click()
    expect(lost).to_have_count(0, timeout=15000)
    expect(phone.locator(".state-card")).to_be_visible()
    check("Shizune reprend la synchronisation sans rechargement", True)


def _restore_views(page, preventive, service, output, report, check):
    """Phase 10: declare a restoration and verify an archive from Vision."""
    now = datetime.now(ZoneInfo("Europe/Paris"))
    preventive.record_backup_success("ha-01", now - timedelta(hours=2))
    with TemporaryDirectory(prefix="ohana-fullstack-archives-") as tmp:
        archives = Path(tmp)
        publish_haos(archives, "ha-01", "20261025T000000Z", age_body(512 * 1024))
        service.archive_integrity = ArchiveIntegrityReporter(
            ArchiveVerifier(
                BackupConfig(
                    targets=(
                        BackupTarget(
                            id="ha-01", label="HA-01", url="http://ha", schedule="0 2 * * 6"
                        ),
                    ),
                    rclone_remote=REMOTE,
                ),
                reader=DirectoryRemote(archives),
            ),
            record=preventive.record_archive_check,
            last_check=preventive.last_archive_check,
        )
        preventive.record_icloud_status(
            ICloudConnectivityStatus(
                state="session_expired",
                connected=False,
                remote="icloud:",
                checked_at=now.isoformat(timespec="seconds"),
                last_success_at=None,
                detail="Invalid global session",
            )
        )
        _restore_block(page, preventive, output, report, check)


def _restore_block(page, preventive, output, report, check):
    page.reload(wait_until="networkidle")
    page.locator('[data-navigation-target="incidents"]').click()
    page.locator('[data-tsunade-tab="preventive"]').click()
    section = page.locator("#tsunade-preventive")
    expect(section).to_contain_text("HA-01 : sauvegarde jamais testée en restauration", timeout=15000)
    expect(section).to_contain_text("session expirée : reconnectez iCloud", timeout=15000)
    check(
        "Vision signale la session iCloud expirée dans le bloc des sauvegardes",
        True,
    )
    expect(section).to_contain_text("Intégrité de l’archive pas encore contrôlée.")
    with page.expect_response(
        lambda response: (
            response.url.endswith("/tsunade/backups/archives/verify")
            and response.request.method == "POST"
        )
    ) as verify:
        section.locator('[data-tsunade-archive-verify="ha-01"]').click()
    verify_ok, verify_body = verify.value.ok, verify.value.json()
    deadline = monotonic() + 30
    while preventive.last_archive_check("ha-01") is None and monotonic() < deadline:
        sleep(0.2)
    page.reload(wait_until="networkidle")
    page.locator('[data-navigation-target="incidents"]').click()
    page.locator('[data-tsunade-tab="preventive"]').click()
    section = page.locator("#tsunade-preventive")
    expect(section).to_contain_text("archive relue, taille et empreinte conformes", timeout=15000)
    check(
        "Vérification d'archive lancée depuis Vision : archive HAOS relue et conforme",
        verify_ok
        and verify_body["started"] == ["ha-01"]
        and preventive.last_archive_check("ha-01")["outcome"] == "ok",
    )
    form = section.locator("[data-tsunade-restore-form]")
    expect(form).to_be_visible()
    form.locator('select[name="target"]').select_option("ha-01")
    form.locator('select[name="outcome"]').select_option("partial")
    form.locator('input[name="reference"]').fill("copie de HA-01 du Sandbox")
    with page.expect_response(
        lambda response: (
            response.url.endswith("/tsunade/backups/restore-tests")
            and response.request.method == "POST"
        )
    ) as refused:
        form.locator("button[type=submit]").click()
    # A partial restoration needs a note: the Agent refuses, Vision says so.
    check(
        "Vision relaie le refus de l'Agent : restauration partielle sans note",
        not refused.value.ok,
    )
    form.locator('input[name="note"]').fill("Les automatisations n'ont pas démarré.")
    with page.expect_response(
        lambda response: (
            response.url.endswith("/tsunade/backups/restore-tests")
            and response.request.method == "POST"
        )
    ) as accepted:
        form.locator("button[type=submit]").click()
    expect(section).to_contain_text("dernière restauration partielle", timeout=15000)
    form = section.locator("[data-tsunade-restore-form]")
    form.locator('select[name="outcome"]').select_option("ok")
    with page.expect_response(
        lambda response: (
            response.url.endswith("/tsunade/backups/restore-tests")
            and response.request.method == "POST"
        )
    ):
        form.locator("button[type=submit]").click()
    expect(section).to_contain_text("restaurée avec succès", timeout=15000)
    section.scroll_into_view_if_needed()
    page.screenshot(path=str(output / "vision-restore-tests.png"))
    report["screenshots"].append("vision-restore-tests.png")
    posture = preventive.backup_posture()[0]
    check(
        "Restauration déclarée dans Vision : conservée par l'Agent, cible vérifiée",
        accepted.value.ok
        and posture["target"] == "ha-01"
        and posture["state"] == "verified"
        and [t["outcome"] for t in posture["history"]] == ["ok", "partial"],
    )


def _preventive_backfill(page, jobs, home_assistant, worker, output, report, check):
    """Phase 4 lot 3: Vision → Agent → Katsuyu (HTTPS) → Home Assistant."""
    page.reload(wait_until="networkidle")
    page.locator('[data-navigation-target="incidents"]').click()
    page.locator('[data-tsunade-tab="preventive"]').click()
    section = page.locator("#tsunade-preventive")
    button = section.locator("[data-tsunade-preventive-backfill]")
    expect(button).to_be_enabled(timeout=15000)
    with page.expect_response(
        lambda response: (
            response.url.endswith("/tsunade/preventive/backfill")
            and response.request.method == "POST"
        )
    ) as response_info:
        button.click()
    job = _wait(
        "rattrapage Katsuyu",
        lambda: (
            job
            if (job := jobs.latest_for_incident("trends.history_backfill", None))
            and job.status.value in {"SUCCEEDED", "FAILED", "TIMEOUT"}
            else None
        ),
        timeout=60,
        worker=worker,
        page=page,
    )
    page.reload(wait_until="networkidle")
    page.locator('[data-navigation-target="incidents"]').click()
    expect(section).to_contain_text("Dernier rattrapage : terminé", timeout=15000)
    section.locator("details[data-check]").evaluate_all(
        "elements => elements.forEach((element) => { element.open = true; })"
    )
    expect(section).to_contain_text(
        "sur 7 jours (dont 2 reconstruit(s) depuis Home Assistant)"
    )
    section.scroll_into_view_if_needed()
    page.screenshot(path=str(output / "vision-preventive-backfill.png"))
    report["screenshots"].append("vision-preventive-backfill.png")
    report["backfill_job_id"] = str(job.job_id)
    check(
        "Rattrapage demandé dans Vision, exécuté par Katsuyu en HTTPS depuis HA",
        response_info.value.ok
        and job.status.value == "SUCCEEDED"
        and job.result["entity_id"] == "sensor.ohana_host_utilisation_disque_racine"
        and home_assistant.requests
        == [
            "auth",
            "config/entity_registry/list",
            "recorder/statistics_during_period",
        ],
    )


def _log_window_extension(
    page, jobs, incidents, service, worker, ai_job, incident_id, add_journal_line,
    post, timeout, output, report, check
):
    """A finished 2-hour follow-up is extended to 24 hours from the Vision button.

    The real worker runs both collections over HTTPS and the real model reviews
    each of them. Only the suggestion may come from a fixture, when the model's
    own text proposed no log collection.
    """
    terminal = {"SUCCEEDED", "FAILED", "TIMEOUT", "CANCELLED"}

    def pending():
        return [
            item
            for item in service.read_companion_requests().requests
            if item.kind == "investigation_authorization"
            and str(item.incident_id) == incident_id
        ]

    from_model = bool(pending())
    if not from_model:
        service.followups.consider(
            SimpleNamespace(
                job_id=ai_job.job_id,
                parameters=ai_job.parameters,
                result={
                    "recommended_investigation": [
                        "Collecter les journaux autour de l'erreur de modèle."
                    ]
                },
            )
        )
    request = _wait("demande de collecte", pending, timeout=15, worker=worker)[0]
    check("Une collecte de deux heures attend l'autorisation de l'opérateur", True)
    service.respond_companion_request(
        str(request.request_id), "sandbox-operator", {"choice": "AUTHORIZE"}
    )
    first = _wait(
        "collecte de deux heures par le worker HTTPS",
        lambda: (
            job
            if (job := jobs.latest_for_incident("logs.investigate", incident_id))
            and job.status.value in terminal
            else None
        ),
        timeout=120,
        worker=worker,
        page=page,
    )
    window = lambda job: (  # noqa: E731
        datetime.fromisoformat(job.parameters["window_ended_at"])
        - datetime.fromisoformat(job.parameters["window_started_at"])
    )
    check(
        "Collecte de deux heures exécutée par le vrai worker",
        first.status.value == "SUCCEEDED" and window(first) == timedelta(hours=2),
    )

    def reviewed():
        followup = incidents.latest_followup(incident_id)
        return followup["status"] in {"completed", "incomplete", "failed"} and followup

    followup = _wait(
        "réévaluation Katsuyu de la collecte",
        reviewed,
        timeout=timeout,
        worker=worker,
        page=page,
    )
    check("Réévaluation Katsuyu terminée", followup["status"] != "failed")
    assessment = incident_assessment(incidents.get(incident_id))
    button = page.locator(f'[data-tsunade-log-extend="{incident_id}"]')
    page.reload(wait_until="networkidle")
    _open_incident(page, incident_id)
    expect(button).to_be_visible(timeout=15000)
    check(
        "Vision propose d'étendre aux 24 h précédentes",
        assessment["state"] == "investigation_exhausted"
        and assessment["followup"]["window_extension_available"],
    )
    page.screenshot(path=str(output / "vision-window-extension-offer.png"))
    report["screenshots"].append("vision-window-extension-offer.png")

    # Only a 24-hour search can reach this line: it is older than two hours.
    older = (datetime.now(ZoneInfo("Europe/Paris")) - timedelta(hours=5)).isoformat()
    add_journal_line(
        f"{older} ERROR [homeassistant.components.template.template_entity] "
        f"Template error for {followup['plan']['pattern']}\n"
    )
    clicked_ok = post("/logs/investigate/extend", button)
    expect(button).to_have_count(0, timeout=15000)
    second = _wait(
        "collecte de 24 heures par le worker HTTPS",
        lambda: (
            job
            if (job := jobs.latest_for_incident("logs.investigate", incident_id))
            and job.job_id != first.job_id
            and job.status.value in terminal
            else None
        ),
        timeout=120,
        worker=worker,
        page=page,
    )
    check(
        "Extension autorisée depuis Vision : le vrai worker lit 24 heures",
        clicked_ok
        and second.status.value == "SUCCEEDED"
        and window(second) == timedelta(hours=24)
        and second.parameters["pattern"] == first.parameters["pattern"]
        and second.parameters["max_bytes"] == first.parameters["max_bytes"],
    )
    check(
        "Katsuyu trouve la ligne de 5 h absente de la première collecte",
        second.result["matched_lines"] == first.result["matched_lines"] + 1,
    )
    _wait(
        "réévaluation Katsuyu des 24 heures",
        lambda: (
            (latest := incidents.latest_followup(incident_id))
            and latest["plan"].get("window_hours") == 24
            and latest["status"] in {"completed", "incomplete", "failed"}
            and latest
        ),
        timeout=timeout,
        worker=worker,
        page=page,
    )
    latest = incidents.latest_followup(incident_id)
    final = incident_assessment(incidents.get(incident_id))
    check(
        "Réévaluation des 24 heures terminée, extension non reproposée",
        latest["status"] != "failed"
        and final["followup"]["window_hours"] == 24
        and final["followup"]["window_extension_available"] is False
        and jobs.count("logs.investigate") == 2,
    )
    page.reload(wait_until="networkidle")
    _open_incident(page)
    expect(page.locator("#incidents-error")).not_to_be_visible()
    expect(page.locator("#incidents-list .incident-card").first).to_be_visible()
    check(
        "Vision n'affiche plus le bouton après l'extension",
        page.locator("[data-tsunade-log-extend]").count() == 0,
    )
    page.screenshot(path=str(output / "vision-window-extension-done.png"))
    report["screenshots"].append("vision-window-extension-done.png")
    return "suggestion du modèle" if from_model else "suggestion enregistrée"


def run(*, args):
    stamp = datetime.now(ZoneInfo("Europe/Paris")).strftime("%Y%m%d-%H%M%S")
    output = args.report_dir.resolve() / f"{stamp}-{uuid4().hex[:8]}"
    output.mkdir(parents=True)
    checks, details = [], {"rapport": str(output / "report.json")}
    report = {
        "started_at": datetime.now(ZoneInfo("Europe/Paris")).isoformat(),
        "checks": checks,
        "details": details,
        "screenshots": [],
    }

    def check(label, passed):
        checks.append((label, bool(passed)))
        print(f"{'✓' if passed else '✗'} {label}", flush=True)
        if not passed:
            raise AssertionError(label)

    try:
        runtime, model, digest = _model_settings(args)
        report["sources"] = {
            "agent": str(args.agent.resolve()),
            "katsuyu": str(args.katsuyu.resolve()),
            "vision": str(args.vision.resolve()),
            "model": str(model),
            "sha256": digest,
        }
        with ExitStack() as stack:
            root = Path(
                stack.enter_context(TemporaryDirectory(prefix="ohana-full-stack-"))
            )
            jobs = DistributedJobRepository(root / "jobs.db")
            stack.callback(jobs.close)
            incidents = TsunadeIncidentRepository(root / "incidents.db")
            stack.callback(incidents.close)
            preventive = TsunadePreventiveMonitor(root / "incidents.db")
            stack.callback(preventive.close)
            infrastructure = root / "infrastructure.yaml"
            infrastructure.write_text(
                "infrastructure:\n  id: sandbox\n  name: Ohana Sandbox\n"
                "  environment: development\n"
                "nodes:\n  - id: infra-01\n    name: INFRA-01 Sandbox\n"
                "    endpoint:\n      type: ip\n      address: 127.0.0.1\n"
                "services:\n  - id: dhcp\n    name: DHCP\n    type: dhcp\n"
                "    node: infra-01\n    implementation: dnsmasq\n",
                encoding="utf-8",
            )
            # Only the physical journal source is supplied by the lab. Job-bound
            # authorization, HTTP transport and analysis use production code.
            log_time = datetime.now(ZoneInfo("Europe/Paris")).isoformat()
            journal = (
                f"{log_time} ERROR [homeassistant.components.template."
                "template_entity] TemplateError: ValueError: "
                "Template error: float got invalid input 'unavailable' "
                "when rendering template for sensor.pool_temperature\n"
                f"{log_time} ERROR [homeassistant.components.template."
                "template_entity] Error rendering template: "
                "sensor.pool_temperature cannot be converted with float "
                "because its state is unavailable\n"
            )

            # HA-01 for the Phase 4 history backfill: the two oldest days of
            # the window exist only there; the overlapping days (10 %) must
            # never replace what the Agent measured.
            today = datetime.now(ZoneInfo("Europe/Paris")).date()
            ha_token = secrets.token_urlsafe(24)
            home_assistant = HomeAssistantHistory(
                {
                    (today - timedelta(days=offset)).isoformat(): value
                    for offset, value in (
                        (6, 67.6),
                        (5, 68.8),
                        (4, 10.0),
                        (3, 10.0),
                        (2, 10.0),
                        (1, 10.0),
                    )
                },
                ha_token,
            )
            home_assistant.start()
            stack.callback(home_assistant.stop)

            def read_journal(_start, _end, limit):
                payload = journal.encode("utf-8")
                return payload[-limit:].decode("utf-8", errors="replace"), len(
                    payload
                ) > limit

            service = AdministrationService(
                infrastructure_repository=InfrastructureConfigurationRepository(
                    infrastructure
                ),
                job_repository=jobs,
                incident_repository=incidents,
                preventive_monitor=preventive,
                # Real dnsmasq executor; its restart request stays in the lab.
                dhcp_repository=DnsmasqDHCPRepository(
                    main_config_path=root / "dnsmasq.conf",
                    reservation_paths={},
                    leases_path=root / "dnsmasq.leases",
                    reload_request_path=root / "run" / "dhcp-reload.request",
                ),
                log_sources=("infra-01",),
                log_timeout_seconds=args.stack_timeout,
                wake_enabled=False,
                wake_shutdown_after_completion=False,
                log_source_broker=LogSourceBroker(
                    BackupConfig(
                        targets=(
                            BackupTarget(
                                id="ha-01",
                                label="HA-01 Sandbox",
                                url=home_assistant.url,
                                schedule="0 3 * * *",
                                token=ha_token,
                                timeout=10,
                            ),
                        )
                    ),
                    jobs,
                    read_journal,
                ),
                agent_node_id="infra-01",
                expertise_service=TsunadeExpertiseService(
                    incidents=incidents,
                    investigations=NoProbes(),
                    ai_dispatcher=jobs.create,
                ),
            )
            admin_token, worker_token = (
                secrets.token_urlsafe(32),
                secrets.token_urlsafe(32),
            )
            admin_file, worker_file = root / "admin.token", root / "worker.token"
            admin_file.write_text(admin_token, encoding="utf-8")
            worker_file.write_text(worker_token, encoding="utf-8")
            cert, key = certificate(root)
            admin = ObservedServer(service=service, token=admin_token, port=0)
            admin.start()
            stack.callback(admin.stop)
            worker_api = ObservedServer(
                service=service,
                token=admin_token,
                worker_token=worker_token,
                worker_only=True,
                port=0,
                tls_certificate_file=cert,
                tls_private_key_file=key,
            )
            worker_api.start()
            stack.callback(worker_api.stop)
            admin_url = f"http://127.0.0.1:{admin.address[1]}"
            worker_url = f"https://127.0.0.1:{worker_api.address[1]}"
            app = build_application(
                configuration=ApplicationConfiguration.model_validate(
                    {
                        "name": "Ohana Sandbox",
                        "storage": {"database_path": str(root / "vision.db")},
                        "agent": {
                            "administration_enabled": True,
                            "administration_url": admin_url,
                            "token_file": str(admin_file),
                        },
                    }
                )
            )
            stack.callback(app.state.context.observation_store.close)
            stack.callback(app.state.context.incident_store.close)
            shizune = args.vision.resolve().parent / "Ohana-Shizune" / "Shizune" / "PWA"
            if not shizune.is_dir():
                shizune = root / "shizune-unconfigured"
                shizune.mkdir()
            for route in app.routes:
                if getattr(route, "name", None) == "shizune":
                    route.app = StaticFiles(directory=shizune, html=True)
            listener = socket.socket()
            stack.callback(listener.close)
            listener.bind(("127.0.0.1", 0))
            listener.listen(128)
            vision_url = f"http://127.0.0.1:{listener.getsockname()[1]}"
            server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
            thread = Thread(target=_serve_vision, args=(server, listener), daemon=True)
            thread.start()
            stack.callback(_stop_vision, server, thread)
            _wait("démarrage Vision", lambda: server.started, timeout=20)

            stop_file = root / "worker.stop"
            config = {
                "checkout": str(args.katsuyu.resolve()),
                "url": worker_url,
                "token_file": str(worker_file),
                "ca": str(cert),
                "status_file": str(root / "worker-status.json"),
                "runtime": str(runtime),
                "model": str(model),
                "sha256": digest,
                "model_id": model.stem.lower(),
                "context_size": args.ai_context_size,
                "stop_file": str(stop_file),
            }
            config_file = root / "worker.json"
            config_file.write_text(json.dumps(config), encoding="utf-8")
            worker_log = stack.enter_context(
                (root / "worker.log").open("w", encoding="utf-8")
            )
            worker = subprocess.Popen(
                [
                    sys.executable,
                    "-X",
                    "utf8",
                    str(Path(__file__).with_name("worker.py")),
                    str(config_file),
                ],
                cwd=root,
                stdout=worker_log,
                stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                env={**os.environ, "PYTHONUNBUFFERED": "1"},
            )
            stack.callback(stop_worker, worker, stop_file)
            _wait(
                "enregistrement Katsuyu HTTPS",
                lambda: any(
                    path == "/v1/jobs/workers/register" and code == 200
                    for _, path, code in worker_api.responses
                ),
                timeout=20,
                worker=worker,
            )
            check("Worker enregistré par HTTPS avec certificat local vérifié", True)

            playwright = stack.enter_context(sync_playwright())
            browser = playwright.chromium.launch()
            stack.callback(browser.close)
            context = browser.new_context(viewport={"width": 1440, "height": 1000})
            page = context.new_page()
            errors, failed_responses = [], []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on(
                "response",
                lambda response: (
                    failed_responses.append(
                        {"url": response.url, "status": response.status}
                    )
                    if response.status >= 500
                    else None
                ),
            )
            page.goto(vision_url + "/ui/", wait_until="networkidle")
            page.locator('[data-navigation-target="incidents"]').click()
            expect(page.locator("#incidents-heading")).to_be_visible()
            expect(page.locator("#tsunade-log-check")).to_be_enabled(timeout=15000)
            with page.expect_response(
                lambda response: (
                    response.url.endswith("/tsunade/incidents/logs/check")
                    and response.request.method == "POST"
                )
            ) as response_info:
                page.locator("#tsunade-log-check").click()
            check("Contrôle des journaux demandé depuis Vision", response_info.value.ok)
            log_job = _wait(
                "contrôle des journaux réseau",
                lambda: (
                    job
                    if (job := jobs.latest_for_incident("logs.health_check", None))
                    and job.status.value in {"SUCCEEDED", "FAILED", "TIMEOUT"}
                    else None
                ),
                timeout=60,
                worker=worker,
                page=page,
            )
            check(
                "Collecte autorisée et analyse Katsuyu terminées",
                log_job.status.value == "SUCCEEDED",
            )
            report["logs_job_id"] = str(log_job.job_id)
            _wait("incident Tsunade", lambda: incidents.list(), timeout=15, page=page)
            incident = incidents.list()[0]
            incident_id = str(incident.incident_id)
            expect(page.locator("#incidents-list .incident-card")).to_have_count(
                1, timeout=15000
            )
            page.screenshot(path=str(output / "vision-before-ai.png"), full_page=True)
            report["screenshots"].append("vision-before-ai.png")
            incident = incidents.get(incident.incident_id)

            automatic_escalations = [
                event
                for event in incident.events
                if event.kind == "diagnostic"
                and event.payload.get("cycle_status") == "ai_queued"
                and event.payload.get("trigger") == "automatic_escalation"
            ]

            check(
                "Tsunade a automatiquement demandé Katsuyu sur l'incident ambigu",
                len(automatic_escalations) == 1,
            )
            ai_job = _wait(
                "inférence IA locale réelle",
                lambda: (
                    job
                    if (job := jobs.latest_for_incident("ai.inference", incident_id))
                    and job.status.value in {"SUCCEEDED", "FAILED", "TIMEOUT"}
                    else None
                ),
                timeout=args.stack_timeout,
                worker=worker,
                page=page,
            )
            report["ai_job"] = ai_job.model_dump(mode="json")
            check(
                "Inférence réelle terminée et résultat accepté",
                ai_job.status.value == "SUCCEEDED",
            )
            check(
                "Modèle vérifié et tokens générés",
                ai_job.result["model_sha256"] == digest
                and ai_job.result["metrics"]["completion_tokens"] > 0,
            )
            _wait(
                "traitement Tsunade",
                lambda: not jobs.pending_completions(),
                timeout=20,
                worker=worker,
                page=page,
            )
            diagnosed = incidents.get(incident.incident_id)
            assessment = incident_assessment(diagnosed)

            ai_diagnostics = [
                event
                for event in diagnosed.events
                if event.kind == "diagnostic"
                and event.payload.get("cycle_status") == "ai_completed"
            ]

            check(
                "Le vrai Katsuyu classe l'anomalie comme KO",
                ai_job.result.get("verdict") == "KO",
            )

            check(
                "Le vrai Katsuyu produit au moins une hypothèse",
                bool(ai_job.result.get("hypotheses")),
            )

            check(
                "Le vrai Katsuyu indique le contexte restant à vérifier",
                bool(ai_job.result.get("missing_context")),
            )

            check(
                "Tsunade conserve le résultat Katsuyu comme hypothèse PROBABLE",
                (
                    len(ai_diagnostics) == 1
                    and ai_diagnostics[0].payload.get("epistemic_status") == "hypothesis"
                    and ai_diagnostics[0].payload.get("diagnostic_level") == "PROBABLE"
                    and assessment["diagnostic_level"] == "PROBABLE"
                ),
            )

            check(
                "L'hypothèse Katsuyu demande une investigation sans autoriser d'action",
                (
                    assessment["decision"] == "investigate"
                    and assessment["decision"] != "action_required"
                ),
            )

            actions = [
                event
                for event in diagnosed.events
                if event.kind == "action"
                and event.payload.get("origin") == "katsuyu_ai"
            ]

            investigation_commands = (
                actions[-1].payload.get("investigation_commands", [])
                if actions
                else []
            )

            check(
                "Katsuyu conduit à une vérification concrète en lecture seule",
                any(
                    command.get("safety") == "Lecture seule"
                    and "sensor.pool_temperature" in command.get("command", "")
                    for command in investigation_commands
                ),
            )
            page.reload(wait_until="networkidle")
            _open_incident(page, incident_id)
            expect(page.locator("#incidents-error")).not_to_be_visible()
            katsuyu_analysis = page.locator(
                "#incidents-list .incident-katsuyu-analysis"
            )

            expect(katsuyu_analysis).to_have_count(
                1,
                timeout=15000,
            )

            expect(katsuyu_analysis).to_contain_text(
                "Analyse Katsuyu"
            )

            expect(katsuyu_analysis).to_contain_text(
                "Hypothèses à confirmer"
            )

            expect(page.locator("#incidents-list")).to_contain_text(
                "À approfondir"
            )

            check(
                "Analyse Katsuyu effectivement rendue dans le dossier Vision",
                True,
            )
            check("Résumé IA effectivement rendu dans le dossier Vision", True)

            # Phase 2: supervised repair decisions clicked in the real Vision.
            reload_request = root / "run" / "dhcp-reload.request"
            repairs = TsunadeExpertiseService(
                incidents=incidents, investigations=DnsmasqStopped()
            )
            repairs.set_repair_proposer(
                lambda repair_incident_id: service.propose_incident_repair(
                    str(repair_incident_id), {}, automatic=True
                )
            )

            def dnsmasq(status):
                return incidents.process(
                    Observation(
                        node="infra-01",
                        service="dhcp",
                        capability="dhcp.status",
                        status=status,
                        success=status is ObservationStatus.HEALTHY,
                        message=f"dnsmasq is {status.value}",
                        source="dhcp.status",
                        id=uuid4(),
                        timestamp=paris_now(),
                        metadata={"device_id": "infra-01"},
                    )
                )

            def proposal():
                repair_incident = dnsmasq(ObservationStatus.UNHEALTHY)
                repairs.diagnose(repair_incident.incident_id)
                proposed = incidents.get(repair_incident.incident_id).repairs[0]
                page.reload(wait_until="networkidle")
                _open_incident(page, repair_incident.incident_id)
                return repair_incident.incident_id, str(proposed.repair_id)

            def post(fragment, locator):
                with page.expect_response(
                    lambda response: response.url.endswith(fragment)
                    and response.request.method == "POST"
                ) as response_info:
                    locator.click()
                return response_info.value.ok

            repair_incident_id, repair_id = proposal()
            defer = page.locator(
                f'[data-tsunade-repair-decision="defer"][data-repair-id="{repair_id}"]'
            )
            expect(defer).to_be_visible(timeout=15000)
            deferred_ok = post("/repairs/defer", defer)
            expect(page.locator("#incidents-list")).to_contain_text(
                "reportée jusqu’à", timeout=15000
            )
            check(
                "Réparation reportée depuis Vision, sans exécution",
                deferred_ok
                and incidents.get(repair_incident_id).repairs[0].deferred_until
                is not None
                and not reload_request.exists(),
            )
            authorized_ok = post(
                "/repairs/authorize",
                page.locator(f'[data-tsunade-repair-authorize="{repair_id}"]'),
            )
            expect(page.locator("#incidents-list")).to_contain_text(
                "Exécutée, vérification Shikamaru en attente", timeout=15000
            )
            check(
                "Réparation autorisée depuis Vision : dnsmasq demandé une fois",
                authorized_ok
                and reload_request.exists()
                and incidents.get(repair_incident_id).repairs[0].status
                == "verifying",
            )
            dnsmasq(ObservationStatus.HEALTHY)
            check(
                "Shikamaru vérifie la réparation autorisée depuis Vision",
                incidents.get(repair_incident_id).repairs[0].status == "succeeded",
            )
            # The resolved incident left "Tous les actifs": its save button
            # must still be found without opening the "Résolus" dossiers.
            page.reload(wait_until="networkidle")
            page.locator('[data-navigation-target="incidents"]').click()
            save = page.locator(
                "#incidents-experience-pending "
                f'[data-tsunade-experience="{repair_incident_id}"]'
            )
            expect(save).to_be_visible(timeout=20000)
            saved_ok = post("/experience", save)
            expect(page.locator("#incidents-experience-pending")).to_be_hidden(
                timeout=15000
            )
            check(
                "Réparation vérifiée enregistrée depuis « Réparations à confirmer »",
                saved_ok
                and incidents.get(repair_incident_id).experience_candidate is None,
            )
            reload_request.unlink()  # The helper consumes each request.
            refused_incident_id, refused_id = proposal()
            # Phase 3: the new proposal cites the saved repair and its record.
            known = page.locator("#incidents-list .incident-card__known-repair")
            expect(known).to_contain_text(
                "1 réussite(s) et 0 échec(s) sur 1 tentative(s)", timeout=15000
            )
            expect(known).to_contain_text("Même preuve : diagnostic confirmé")
            # The list re-renders on each refresh: scroll by selector, not handle.
            page.evaluate(
                "document.querySelector('#incidents-list .incident-card__known-repair')"
                "?.scrollIntoView({block: 'center'})"
            )
            page.screenshot(path=str(output / "vision-known-repair-proposal.png"))
            report["screenshots"].append("vision-known-repair-proposal.png")
            check(
                "La proposition cite la réparation connue et ses critères explicites",
                incidents.get(refused_incident_id).repairs[0].known_repair is not None,
            )
            page.once("dialog", lambda dialog: dialog.accept())
            refused_ok = post(
                "/repairs/refuse",
                page.locator(
                    f'[data-tsunade-repair-decision="refuse"]'
                    f'[data-repair-id="{refused_id}"]'
                ),
            )
            expect(page.locator("#incidents-list")).to_contain_text(
                "Refusée, aucune action exécutée", timeout=15000
            )
            check(
                "Réparation refusée depuis Vision après confirmation, sans exécution",
                refused_ok
                and incidents.get(refused_incident_id).repairs[0].status == "refused"
                and not reload_request.exists(),
            )
            page.screenshot(path=str(output / "vision-repairs.png"), full_page=True)
            report["screenshots"].append("vision-repairs.png")
            # Phase 3: the saved repair is listed with its history and can be
            # disabled from Vision.
            page.locator('[data-tsunade-tab="experiences"]').click()
            experiences = page.locator("#tsunade-experiences")
            expect(experiences).to_contain_text(
                "Redémarrage de dnsmasq.service", timeout=15000
            )
            expect(experiences).to_contain_text("1 tentative(s) · 1 réussite(s)")
            disable = experiences.locator('[data-state="disabled"]')
            disabled_ok = post("/state", disable)
            expect(experiences).to_contain_text("Désactivée", timeout=15000)
            experiences.scroll_into_view_if_needed()
            page.screenshot(path=str(output / "vision-known-repairs.png"))
            report["screenshots"].append("vision-known-repairs.png")
            check(
                "Réparation connue listée avec son historique puis désactivée",
                disabled_ok
                and [
                    item["state"]
                    for item in service.list_experiences()["experiences"]
                ]
                == ["disabled"],
            )
            # Phase 3, lot 3: the refused dnsmasq incident is fixed by hand.
            page.reload(wait_until="networkidle")
            _open_incident(page, refused_incident_id)
            page.locator(f'[data-tsunade-manual-open="{refused_incident_id}"]').click()
            manual = page.locator(f'[data-tsunade-manual-form="{refused_incident_id}"]')
            manual.locator("textarea").fill("sudo systemctl restart dnsmasq.service")
            declared_ok = post(
                "/manual-resolution", manual.locator('button[type="submit"]')
            )
            expect(page.locator("#incidents-list")).to_contain_text(
                "Vérification Shikamaru en attente", timeout=15000
            )
            dnsmasq(ObservationStatus.HEALTHY)
            page.reload(wait_until="networkidle")
            page.locator('[data-navigation-target="incidents"]').click()
            pending_section = page.locator("#incidents-experience-pending")
            keep = pending_section.locator(
                f'[data-tsunade-experience="{refused_incident_id}"]'
            )
            expect(keep).to_contain_text("Conserver comme piste connue", timeout=20000)
            expect(pending_section).to_contain_text("ne prouve pas à elle seule")
            page.screenshot(path=str(output / "vision-manual-lead.png"))
            report["screenshots"].append("vision-manual-lead.png")
            kept_ok = post("/experience", keep)
            expect(pending_section).to_be_hidden(timeout=15000)
            check(
                "Action manuelle déclarée dans Vision, confirmée par Shikamaru, "
                "conservée sur accord comme note",
                declared_ok
                and kept_ok
                and incidents.get(refused_incident_id).manual_actions[0].status
                == "confirmed"
                and any(
                    item["action"].get("kind") == "manual"
                    for item in service.list_experiences()["experiences"]
                ),
            )
            def add_journal_line(line):
                nonlocal journal
                journal += line

            details["Extension 24 h"] = _log_window_extension(
                page, jobs, incidents, service, worker, ai_job, incident_id,
                add_journal_line, post, args.stack_timeout, output, report, check,
            )
            # Known log noise: every remaining anomaly accepted from the dossier
            # resolves the log incident, and the daily report lists them.
            page.reload(wait_until="networkidle")
            _open_incident(page, incident_id)
            page.locator(f'[data-tsunade-log-anomalies="{incident_id}"]').click()
            accept = page.locator(f'[data-tsunade-accept-log="{incident_id}"]')
            expect(accept.first).to_be_visible(timeout=15000)
            accept.first.scroll_into_view_if_needed()
            # The dossier names the component, not only the signatures.
            expect(page.locator(f"#incidents-list")).to_contain_text(
                "Modèles Home Assistant"
            )
            component_button = page.locator(
                f'#incidents-list [data-tsunade-accept-component="template"]'
            )
            expect(component_button).to_be_visible()
            page.screenshot(path=str(output / "vision-log-anomalies.png"))
            report["screenshots"].append("vision-log-anomalies.png")
            # Accepting the component covers every signature it groups.
            accepted_ok = post("/logs/accepted-components", component_button)
            expect(page.locator("#tsunade-log-health")).to_contain_text(
                "Composant Modèles Home Assistant", timeout=15000
            )
            while remaining := accept.count():
                accepted_ok = post("/logs/accepted", accept.first) and accepted_ok
                expect(accept).to_have_count(remaining - 1, timeout=15000)
            expect(page.locator("#tsunade-log-health")).to_contain_text(
                "Anomalies acceptées comme connues", timeout=15000
            )
            page.locator('[data-tsunade-tab="logs"]').click()
            page.locator("#tsunade-log-health").evaluate(
                "element => { element.querySelector('.incidents-log-accepted')"
                ".open = true; element.scrollIntoView(); }"
            )
            page.screenshot(path=str(output / "vision-log-report.png"))
            report["screenshots"].append("vision-log-report.png")
            check(
                "Anomalies acceptées depuis Vision : l'incident de journaux est résolu",
                accepted_ok
                and incidents.get(incident.incident_id).state == "resolved"
                and len(service.list_accepted_log_signatures()["components"]) >= 1,
            )
            _preventive_views(page, context, browser, preventive, service, output, report, check)
            _preventive_backfill(page, jobs, home_assistant, worker, output, report, check)
            _restore_views(page, preventive, service, output, report, check)
            for name, width, height in (("desktop", 1440, 1000), ("mobile", 390, 844)):
                page.set_viewport_size({"width": width, "height": height})
                expect(page.locator("#incidents-heading")).to_be_visible()
                check(
                    f"Vision {name} sans débordement horizontal",
                    page.evaluate(
                        "document.documentElement.scrollWidth <= window.innerWidth + 1"
                    ),
                )
                filename = f"vision-{name}.png"
                page.screenshot(path=str(output / filename), full_page=True)
                report["screenshots"].append(filename)
            report["browser_errors"] = errors
            report["failed_responses"] = failed_responses
            check(
                "Aucune erreur JavaScript ou HTTP serveur dans Vision",
                not errors and not failed_responses,
            )
            check(
                "Cycle réseau : register, next, source, heartbeat, complete",
                all(
                    any(
                        fragment in path and code == 200
                        for _, path, code in worker_api.responses
                    )
                    for fragment in (
                        "/register",
                        "/next",
                        "/log-source/",
                        "/heartbeat",
                        "/complete",
                    )
                ),
            )
            report["worker_http"] = [
                {"method": method, "path": path, "status": code, "count": count}
                for (method, path, code), count in worker_api.responses.items()
            ]
            report["incident"] = service.read_incident(incident_id)
            details["IA"] = (
                f"{model.name} ; "
                f"{ai_job.result['metrics']['completion_tokens']} tokens générés"
            )
            details["Vision"] = (
                "Desktop et mobile, actions et résultat IA vérifiés dans Chromium"
            )
    except Exception as exc:
        checks.append((f"{type(exc).__name__}: {exc}", False))
        report["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        report["passed"] = bool(checks) and all(passed for _, passed in checks)
        report["finished_at"] = datetime.now(ZoneInfo("Europe/Paris")).isoformat()
        (output / "report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2, default=str),
            encoding="utf-8",
        )
    return {"passed": report["passed"], "checks": checks, "details": details}
