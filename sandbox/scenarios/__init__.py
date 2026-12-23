SCENARIOS = {
    "wireguard-addon-supervision": (
        "scenarios.wireguard_addon_supervision",
        "WireGuard en module Home Assistant, et clôture de l’incident d’un serveur retiré.",
    ),
    "incident-dossier": (
        "scenarios.incident_dossier",
        "Phase 8 : dossiers Vision, preuves et réparations, API et rendu d’un incident long.",
    ),
    "incident-history": (
        "scenarios.incident_history",
        "Phase 3 : historique Vision (filtres, fiche, frise) et incidents semblables.",
    ),
    "preventive-drifts": (
        "scenarios.preventive_drifts",
        "Phase 4 : mémoire, temps de réponse saisonnier, journaux, entités HA, corrélations et sourdine.",
    ),
    "agent-frozen-heartbeat": (
        "scenarios.agent_frozen_heartbeat",
        "Phase 5 : un Agent figé devient indisponible dans Home Assistant sans message offline.",
    ),
    "agent-restart-quiet": (
        "scenarios.agent_restart_quiet",
        "Phase 5 : redémarrages Agent/Vision sans bruit ni faux incident Linky, heure de Paris.",
    ),
    "ohana-self-supervision": (
        "scenarios.ohana_self_supervision",
        "Phase 5 : vue Ohana de Vision alimentée par l'Agent, Katsuyu et Shizune réels.",
    ),
    "katsuyu-wake-cycle": (
        "scenarios.katsuyu_wake_cycle",
        "Phase 6 : raison du réveil, travail exécuté, arrêt ou veto de session, sans réveil inutile.",
    ),
    "katsuyu-power-plug": (
        "scenarios.katsuyu_power_plug",
        "Phase 6 : prise de Bubule allumée avant le réveil, coupée une fois le PC éteint, sans jamais couper un PC actif.",
    ),
    "katsuyu-resilience": (
        "scenarios.katsuyu_resilience",
        "Phase 6 : job interrompu repris puis échec explicite, IA impossible sans conclusion artificielle.",
    ),
    "katsuyu-shizune-vitals": (
        "scenarios.katsuyu_shizune_vitals",
        "Phase 5 : runtime et dernier job de Katsuyu, passerelle et synchronisation Shizune.",
    ),
    "agent-silent": (
        "scenarios.agent_silent",
        "Phase 5 : Vision détecte l'Agent silencieux et avertit sans événement Agent.",
    ),
    "vision-startup-recovery": (
        "scenarios.vision_startup_recovery",
        "Phase 5 : démarrage sans Vision, diagnostic HTTP et livraison au retour.",
    ),
    "teleinformation-supervisor-cycle": (
        "scenarios.teleinformation_supervisor_cycle",
        "Confirmer l'arrêt Téléinformation sans IA, conserver le diagnostic et résoudre l'incident.",
    ),
    "followup-evidence-cycle": (
        "scenarios.followup_evidence_cycle",
        "Conserver les preuves et terminer une réévaluation sans boucle, même après reprise.",
    ),
    "local-diagnosis-worker-unavailable": (
        "scenarios.local_diagnosis_worker_unavailable",
        "Diagnostiquer et résoudre un incident local pendant l'absence de Katsuyu.",
    ),
    "followup-restart": (
        "scenarios.followup_restart",
        "Reprendre les suivis persistés sans perte de preuves ni relance après arrêt.",
    ),
    "terminal-jobs-over-16": (
        "scenarios.terminal_jobs_over_16",
        (
            "Réconcilier plus de 16 échecs terminaux "
            "sans nouveau polling Katsuyu."
        ),
    ),
    "katsuyu-unavailable": (
        "scenarios.katsuyu_unavailable",
        (
            "Vérifier le mode dégradé lorsque "
            "Katsuyu devient indisponible."
        ),
    ),
    "probe-timeout": (
        "scenarios.probe_timeout",
        (
            "Vérifier qu'une sonde en timeout "
            "ne confirme jamais une panne."
        ),
    ),
    "probe-error": (
        "scenarios.probe_error",
        (
            "Vérifier qu'une exception de sonde "
            "reste une limitation de collecte "
            "sans fuite d'information sensible."
        ),
    ),
    "probe-confirmed-failure": (
        "scenarios.probe_confirmed_failure",
        (
            "Vérifier qu'une panne réellement mesurée "
            "produit un diagnostic déterministe confirmé."
        ),
    ),
    "diagnostic-levels": (
        "scenarios.diagnostic_levels",
        (
            "Vérifier le contrat CONFIRMED, PROBABLE "
            "et INSUFFICIENT_CONTEXT."
        ),
    ),
    "tsunade-observation-wiring": (
        "scenarios.tsunade_observation_wiring",
        (
            "Vérifier qu'un nouvel incident sans source de logs "
            "déclenche Tsunade une seule fois, tandis qu'une "
            "source de logs collecte d'abord ses preuves."
        ),
    ),
    "vision-unavailable": (
        "scenarios.vision_unavailable",
        (
            "Ohana-Vision arrêté : host.health ouvre un incident Tsunade, "
            "confirmé par sonde sans IA, résolu au retour du service."
        ),
    ),
    "vision-delivery-faults": (
        "scenarios.vision_delivery_faults",
        (
            "Envoi Agent vers Vision : connexion coupée, observation refusée et "
            "base verrouillée n'arrêtent ni la file ni l'ouverture de l'incident."
        ),
    ),
    "vision-https-access": (
        "scenarios.vision_https_access",
        (
            "Vision en HTTPS avec mot de passe : l'Agent et Home Assistant passent, "
            "le reste exige une session."
        ),
    ),
    "supervised-repair-cycle": (
        "scenarios.supervised_repair_cycle",
        (
            "Réparation dnsmasq supervisée : proposition, report, refus, "
            "autorisation, vérification, échec, expiration et reprise."
        ),
    ),
    "catalogue-repair-cycle": (
        "scenarios.catalogue_repair_cycle",
        (
            "Réparations teleinfo2mqtt, Z-Wave JS et chrony : cible observée, "
            "autorisation, exécution, vérification, refus et garde-fous."
        ),
    ),
    "repair-verification-probe": (
        "scenarios.repair_verification_probe",
        (
            "Vérifier une réparation chrony par une sonde immédiate, sans "
            "attendre le cycle NTP horaire (bootstrap de production)."
        ),
    ),
    "dns-cascade": (
        "scenarios.dns_cascade",
        (
            "Panne dnsmasq vue d'abord comme échec de résolution Z-Wave : "
            "observation DHCP immédiate, rattachement, aucune réparation aval."
        ),
    ),
    "vision-ingestion-load": (
        "scenarios.vision_ingestion_load",
        (
            "Vision sous la charge de Konoha : 1 observation/s, 2 pages qui "
            "rechargent la chronologie 24 h, latences d'ingestion mesurées."
        ),
    ),
    "home-assistant-restart-grace": (
        "scenarios.home_assistant_restart_grace",
        (
            "Une entité introuvable pendant un redémarrage de Home Assistant "
            "est dégradée, critique seulement après 10 minutes."
        ),
    ),
    "vision-checkpoint-off-ingestion": (
        "scenarios.vision_checkpoint_off_ingestion",
        (
            "Vision ne recopie jamais le WAL SQLite dans vision.db pendant "
            "une requête d'ingestion : la carte SD d'INFRA-01 la bloquait 5 s."
        ),
    ),
    "recurring-log-review": (
        "scenarios.recurring_log_review",
        (
            "Revoir chaque jour les mêmes anomalies HA-01 sans nouvelle "
            "expertise, en heure de Paris, et relancer sur aggravation."
        ),
    ),
    "known-repair-history": (
        "scenarios.known_repair_history",
        (
            "Phase 3 : chaque exécution d'une réparation connue est comptée avec "
            "son résultat ; une réparation désactivée n'est plus proposée."
        ),
    ),
    "manual-resolution": (
        "scenarios.manual_resolution",
        (
            "Phase 3 : action manuelle déclarée, confirmée par Shikamaru, "
            "conservée sur accord comme note jamais exécutable."
        ),
    ),
    "preventive-trends": (
        "scenarios.preventive_trends",
        (
            "Phase 4 : disque, redémarrages et coupures réseau détectés sur 7 "
            "jours ; semaine normale « aucune intervention », sans Katsuyu."
        ),
    ),
    "backup-restore-evidence": (
        "scenarios.backup_restore_evidence",
        (
            "Phase 10 : une sauvegarde jamais restaurée est nommée, une "
            "restauration échouée est urgente, une réussie sort de la liste ; "
            "preuves conservées au redémarrage, aucune action automatique."
        ),
    ),
    "backup-archive-integrity": (
        "scenarios.backup_archive_integrity",
        (
            "Phase 10 : archives publiées relues et comparées à leur "
            "enregistrement ; altération prouvée urgente, remote illisible "
            "sans preuve, aucune archive modifiée."
        ),
    ),
    "preventive-infra-health": (
        "scenarios.preventive_infra_health",
        (
            "Phases 4 et 10 : pause AdGuard prolongée, carte SD lente ou en "
            "lecture seule et session iCloud expirée remontent à Vision et "
            "Shizune, sans aucune action automatique."
        ),
    ),
    "shizune-system-update": (
        "scenarios.shizune_system_update",
        (
            "Shizune vérifie et lance la mise à jour du système d'INFRA-01 : état "
            "lu par la passerelle Vision et le listener compagnon, confirmation "
            "avant la demande, avancement suivi, refus de l'Agent transmis."
        ),
    ),
    "system-maintenance": (
        "scenarios.system_maintenance",
        (
            "Phase 4 : mises à jour de sécurité apt, certificats TLS et mises à "
            "jour Home Assistant jugés jour après jour ; demandes d'actualisation "
            "et de mise à jour écrites pour l'assistant, refusées sur listes "
            "périmées, ignorées pendant qu'apt travaille."
        ),
    ),
    "daytime-incident-deferral": (
        "scenarios.daytime_incident_deferral",
        (
            "Phase 6 : l'IA et les journaux d'un incident de journée attendent le "
            "lot de 05:00 au lieu d'expirer en 15 minutes ; pas de réveil de "
            "journée ; sauvegarde manuelle non reportée."
        ),
    ),
    "restore-report-ingestion": (
        "scenarios.restore_report_ingestion",
        (
            "Phase 10 : le compte rendu écrit par l'Installer après ohana restore "
            "entre dans le registre de Tsunade ; partielle ou échouée = urgent."
        ),
    ),
    "preventive-backfill": (
        "scenarios.preventive_backfill",
        (
            "Phase 4 : jours manquants reconstruits par Katsuyu depuis les "
            "statistiques Home Assistant ; sans Katsuyu, contrôles inchangés."
        ),
    ),
    "agent-component-stale": (
        "scenarios.agent_component_stale",
        (
            "Phase 5 : un composant interne de l'Agent sans activité utile "
            "ouvre un incident host.health déterministe, résolu à sa reprise."
        ),
    ),
    "log-noise-triage": (
        "scenarios.log_noise_triage",
        (
            "Les 4 sources du 27 septembre : bruit Ohana, sauvegarde NVM et "
            "avertissements rares sans incident ; erreur acceptée comme connue."
        ),
    ),
    "log-components": (
        "scenarios.log_components",
        (
            "HA-01 lu par composant (Tapo, Kasa, Shelly) : tracebacks chaînés "
            "sans ligne orpheline, appareils Shelly regroupés, composant "
            "accepté sauf ses lignes critiques."
        ),
    ),
    "supervisor-log-window": (
        "scenarios.supervisor_log_window",
        (
            "ZWAVE-01 : plus de 10 000 lignes en 24 h lues par le Supervisor, "
            "fenêtre couverte sans troncature ni erreur de la veille."
        ),
    ),
    "slow-completion-reads": (
        "scenarios.slow_completion_reads",
        (
            "Pages Vision et Shizune lisibles en moins d'une seconde pendant "
            "le traitement lent d'un résultat Katsuyu (502 du 28 septembre)."
        ),
    ),
    "icloud-connectivity-mqtt": (
        "scenarios.icloud_connectivity_mqtt",
        (
            "Session iCloud expirée, reconnectée puis lente : état publié à Home "
            "Assistant par MQTT sans bloquer le planificateur."
        ),
    ),
    "log-window-extension": (
        "scenarios.log_window_extension",
        (
            "Un suivi de journaux terminé s'étend une seule fois aux 24 heures "
            "précédentes depuis le bouton de Vision : fenêtre vue par Katsuyu, "
            "même motif et mêmes limites, jamais reproposé."
        ),
    ),
    "ambiguous-katsuyu-cycle": (
        "scenarios.ambiguous_katsuyu_cycle",
        (
            "Vérifier qu'un incident logs.health ambigu "
            "déclenche Katsuyu, reste PROBABLE et ne "
            "boucle pas sur les mêmes preuves."
        ),
    ),
    "zwave-node-removed": (
        "scenarios.zwave_node_removed",
        (
            "Nœud retiré de Z-Wave JS : Vision accepte l'infrastructure (disposition "
            "comprise) et Tsunade clôt son incident sans le déclarer sain."
        ),
    ),
}
