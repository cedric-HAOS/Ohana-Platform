# Changelog

Toutes les modifications notables apportées à Ohana Platform sont documentées dans ce fichier.

Le format s’inspire de Keep a Changelog et le projet suit une stratégie de versionnement sémantique.

## Non publié

## [1.0.172] — 2026-12-26 — Composition Agent 1.65.0, Vision 1.52.0 et Shizune 0.7.3

- Composition Agent 1.65.0, Vision 1.52.0 et Shizune 0.7.3.

## [1.0.171] — 2026-12-23 — Sandbox

- Sandbox : `vision-ingestion-load` n'échoue plus quand la machine de CI est momentanément occupée : la chronologie est jugée sur sa médiane et une réception lente sur 20 est tolérée, aucune perdue.
- Sandbox : `run all` affiche les vérifications et les mesures d'un scénario en échec.

## [1.0.170] — 2026-12-23 — Dépendances

- Dépendances : `cryptography` 51.0.1 remplace la 46.0.7, qui contenait des failles publiées.
- Dépendances : un contrôle hebdomadaire signale les failles connues dans les versions figées.
- `release_all.py` signe chaque release (`SHA256SUMS.sig`) avec une clé qui reste sur le PC de développement, et s'arrête avant toute modification si elle manque. Une composition dont un composant n'est pas signé est refusée. `scripts/release_signature.py` crée la clé et signe les releases antérieures.
- Sandbox : nouveau scénario `vision-https-access` (HTTPS et mot de passe de Vision, avec le certificat d'Ohana-Installer et le client de l'Agent). La recette de production demande le mot de passe de Vision quand la connexion est active.
- `release-manifest.yaml` fige la version exacte de chaque dépendance Python d'Agent et de Vision (`runtime.python.constraints`). La Sandbox, la CI et Ohana-Installer (version suivant la 1.21.0) installent ces mêmes versions. `scripts/python_constraints.py update` les renouvelle ; `release_all.py` refuse une release Platform si la liste est incomplète ou si la Sandbox en utilise d'autres.
- `sandbox/run.ps1` installe aussi Ohana-Vision, et remet son environnement à jour quand la liste ou un `pyproject.toml` change.
- Sandbox : nouveau scénario `vision-delivery-faults` (connexion coupée, observation refusée et base verrouillée entre l'Agent et Vision). `katsuyu-resilience` vérifie aussi qu'un travail survit à des signaux de vie et à un résultat coupés.
- CI : le contrôle « Écosystème » ne se lance plus sur les commits `release:` d'Agent, Vision, Katsuyu et Shizune, publiés avant la release Platform qui apporte leurs scénarios et leur composition ; celle-ci contrôle l'ensemble. Un scénario Sandbox en échec est rejoué et n'est retenu que s'il échoue deux fois.

## [1.0.169] — 2026-12-21 — Composition Agent 1.63.0, Vision 1.51.0 et Shizune 0.7.0

- Composition Agent 1.63.0, Vision 1.51.0 et Shizune 0.7.0.

## [1.0.168] — 2026-12-13 — Composition Agent 1.63.0, Vision 1.50.0 et Shizune 0.7.0

- Composition Agent 1.63.0, Vision 1.50.0 et Shizune 0.7.0.

## [1.0.167] — 2026-12-06 — Composition Agent 1.62.0, Vision 1.49.0 et Shizune 0.6.0

- Composition Agent 1.62.0, Vision 1.49.0 et Shizune 0.6.0.

## [1.0.166] — 2026-12-04 — Composition Agent 1.62.0, Vision 1.48.1 et Shizune 0.6.0

- Composition Agent 1.62.0, Vision 1.48.1 et Shizune 0.6.0.

## [1.0.165] — 2026-12-04 — Composition Agent 1.62.0, Vision 1.48.0 et Shizune 0.6.0

- Composition Agent 1.62.0, Vision 1.48.0 et Shizune 0.6.0.

## [1.0.164] — 2026-12-04 — Composition Agent 1.61.0, Vision 1.47.0 et Shizune 0.6.0

- Composition Agent 1.61.0, Vision 1.47.0 et Shizune 0.6.0.

## [1.0.163] — 2026-11-16 — Composition Agent 1.60.1, Vision 1.47.0 et Shizune 0.6.0

- Composition Agent 1.60.1, Vision 1.47.0 et Shizune 0.6.0.

## [1.0.162] — 2026-11-16 — Sandbox

- Sandbox : le scénario `incident-history` vérifie aussi le tableau de triage de la page Tsunade (incident ouvert d'abord et sélectionné, recherche par le symptôme d'ouverture d'un incident résolu) et la page d'incidents résolus plus anciens relayée par Vision depuis l'Agent (`/incidents/{id}/older`). Le full-stack suit la nouvelle page : onglet « Incidents », ligne sélectionnée pour atteindre la carte et le dossier, défilement propre de l'onglet « À surveiller ».

## [1.0.161] — 2026-11-16 — Composition Agent 1.59.3, Vision 1.46.0 et Shizune 0.6.0

- Composition Agent 1.59.3, Vision 1.46.0 et Shizune 0.6.0.

## [1.0.160] — 2026-11-16 — Composition Agent 1.59.2, Vision 1.46.0 et Shizune 0.6.0

- Composition Agent 1.59.2, Vision 1.46.0 et Shizune 0.6.0.

## [1.0.159] — 2026-11-15 — Composition Agent 1.59.1, Vision 1.46.0 et Shizune 0.6.0

- Composition Agent 1.59.1, Vision 1.46.0 et Shizune 0.6.0.

## [1.0.158] — 2026-11-15 — CI

- CI : le workflow réutilisable `ecosystem.yml` exécute sous Linux le contrôle documentaire de tous les dépôts, les tests de l'outillage de release et de la recette, puis la Sandbox complète (`run all --exercise-logs`, sans `--full-stack`). Il tourne à chaque push de Platform et il est appelé par Agent, Vision, Katsuyu, Installer et Shizune sur `main` et sur leurs pull requests. Chaque dépôt est pris sur la branche du même nom que celle de l'événement si elle existe, sinon sur sa branche par défaut.
- Outil de release : une composition Platform publiée sans note reçoit une entrée « Composition Agent X, Vision Y et Shizune Z » au lieu de ne laisser aucune section dans ce fichier (les versions 1.0.148 à 1.0.155 et 1.0.157 n'en avaient pas). Le titre d'une section n'est plus coupé au premier point d'un numéro de version ou d'un nom de fichier.
- Outil de release : une release de Shizune met aussi à jour le nom du cache dans `Shizune/PWA/sw.js` (il était resté à 0.5.0 pour la 0.5.1) et s'arrête si ce nom ne correspond pas à la version courante.
- Sandbox : scénario `shizune-system-update`. La vraie PWA Shizune dans Chromium (écran d'iPhone) lit l'état des mises à jour d'INFRA-01 par la vraie passerelle Vision et le vrai listener compagnon, demande l'actualisation des listes, puis la mise à jour après confirmation, et suit l'avancement ; apt et `systemctl` sont simulés. Il vérifie aussi que la liste des paquets ne sort pas vers le compagnon, que l'annulation n'écrit rien, qu'une seconde demande est ignorée pendant l'installation et que les refus de l'Agent arrivent avec leur motif. Échoue avec un Agent, une Vision ou une Shizune sans cette fonction.
- Entrées 1.0.148 à 1.0.155 et 1.0.157 reconstituées le 10 novembre 2026 à partir du catalogue des compositions et des CHANGELOG des composants.

## [1.0.157] — 2026-11-09 — Prise connectée coupée seulement si Ohana l'a allumée

- Composition Agent 1.58.1, Vision 1.45.0 et Shizune 0.5.1 : Ohana ne coupe plus que la prise connectée qu'il a lui-même allumée. *(entrée reconstituée)*

## [1.0.156] — 2026-11-09 — Sandbox

- Sandbox : scénario `katsuyu-power-plug` (plugin « Prise connectée » de Bubule) avec un Home Assistant simulé en HTTP, le vrai client de prise, le vrai émetteur Wake-on-LAN et le vrai worker Katsuyu : allumage avant le réveil, paquet 15 s plus tard, prise gardée tant que le PC consomme, coupée après l'arrêt, gardée avec une session ouverte, réveil malgré un Home Assistant injoignable, plugin désactivé à chaud.

## [1.0.155] — 2026-11-07 — Alerte Z-Wave sans contact

- Composition Agent 1.57.0, Vision 1.44.0 et Shizune 0.5.1 : alerte Z-Wave sur la dernière connexion d'un équipement, délais réglables dans la page Plugins de Vision. Installer 1.19.0 ajoute les nouvelles clés à `plugins/zwave.yaml`. *(entrée reconstituée)*
- Sandbox : le dossier d'incident est rendu avec les modules de Vision découpés.

## [1.0.154] — 2026-11-06 — État du dernier contrôle des journaux

- Composition Agent 1.56.0, Vision 1.43.2 et Shizune 0.5.1 : la synthèse compagnon porte l'état du dernier contrôle quotidien des journaux, et Shizune marque « Non vérifié » les sources non lues après un contrôle en échec. *(entrée reconstituée)*

## [1.0.153] — 2026-11-04 — Suite de l'audit de simplification

- Composition Agent 1.55.0, Vision 1.43.2 et Shizune 0.5.0 : mémoire rendue au système après chaque sonde Z-Wave, échec DNS confirmé sur deux contrôles avant d'ouvrir un incident, registre unique des règles préventives, découpage de `service.py` et d'`incidents.js`, demande de mise à jour système qui n'attend plus la simulation apt. Suivi : `docs/Audit-Simplification-2026-11.md`. *(entrée reconstituée)*

## [1.0.152] — 2026-11-04 — Diagnostic de la mémoire de l'Agent

- Composition Agent 1.54.1, Vision 1.43.1 et Shizune 0.5.0 : diagnostic de mémoire à la demande (`/v1/diagnostics/memory`) relayé par Vision. *(entrée reconstituée)*

## [1.0.151] — 2026-11-04 — Mises à jour système

- Composition Agent 1.54.0, Vision 1.43.0 et Shizune 0.5.0 : page « Mise à jour système » (état apt, actualisation des listes, mise à jour confirmée) et règles préventives `system_updates`, `tls_certificates` et `ha_updates`. Installer 1.18.0 est nécessaire pour les assistants apt. Suivi : `docs/Chantier-Maintenance-systeme-et-alerte.md`. *(entrée reconstituée)*
- Sandbox : scénario `system-maintenance`.

## [1.0.150] — 2026-10-30 — Purge des observations traitées

- Composition Agent 1.53.0, Vision 1.42.0 et Shizune 0.5.0 : les identifiants d'observations déjà traitées sont purgés après 24 heures (la table grossissait d'environ 22,5 Mo par jour). *(entrée reconstituée)*

## [1.0.149] — 2026-10-27 — Investigation des journaux sur 24 heures

- Composition Agent 1.52.0, Vision 1.42.0 et Shizune 0.5.0 : une investigation de journaux terminée sans conclusion peut être étendue une fois aux 24 heures précédentes depuis Vision. Katsuyu 0.14.0 est nécessaire pour cette fenêtre. *(entrée reconstituée)*
- Sandbox : scénario `log-window-extension`.

## [1.0.148] — 2026-10-25 — Mémoire par processus

- Composition Agent 1.51.0, Vision 1.41.0 et Shizune 0.5.0 : la mémoire résidente de l'Agent et de Vision est mesurée séparément, et la règle `memory_growth` nomme le processus qui grossit. *(entrée reconstituée)*
- Sandbox : les contrôles du journal sont limités à l'exécution courante de l'Agent.

## [1.0.147] — 2026-10-25 — Outil de release (`scripts/release_all

- Outil de release (`scripts/release_all.py`) : options `--yes`, `--version
  DÉPÔT=X.Y.Z`, `--dry-run` et `--urgent` pour l'exécuter sans questions ; règle
  d'une release par composant et par jour appliquée (sauf `--urgent`) ; la
  section « Non publié » du CHANGELOG devient la section de la version et les
  notes de la release GitHub ; le commit de release ne contient plus que les
  fichiers modifiés par la release (`git add --all` emportait `graphify-out/`).

## [1.0.146] — 2026-10-25 — Restauration des sauvegardes et changement d'heure

- Composition Agent 1.49.0 et Vision 1.39.0 : première étape de la Phase 10
  (registre des restaurations déclarées, règle préventive `backup_restore`,
  bloc « Sauvegardes restaurées » dans Vision), horloge des jobs exacte dans
  l'heure répétée du changement d'heure, journal INFRA-01 sans les lignes
  `httpx` et fin de la fausse divergence AdGuard lors d'une pause de protection.
  Shizune 0.5.0 et Installer 1.16.0 restent compatibles. Publication sans
  déploiement.
- Sandbox : scénario `backup-restore-evidence`, déclaration d'une restauration
  depuis Vision dans la recette `--full-stack`, libellé « Hypothèses à
  confirmer » aligné sur Vision. Suivi : `docs/Phase-10-Sauvegarde-restauration.md`.

## [1.0.145] — 2026-10-10 — Supervision et mesure de la réplication AdGuard

- Composition Agent 1.48.0 et Vision 1.38.1 : surveillance AdGuard centrée sur
  la réplication et âge du dernier cycle réussi dans Shizune. Shizune 0.5.0
  et Installer 1.16.0 restent compatibles. Publication sans déploiement.

- Outillage commun versionné sous `scripts/` : contrôle documentaire sans
  publication, messages de release conformes et tests de propagation adaptés.

- Contrôle documentaire D04/D09/D10/D12 : guide d'installation canonique,
  versions référencées au catalogue, priorités consolidées sans lever les
  réserves réelles des phases 6/7, commandes Bash/PowerShell et dépannage
  transversal actualisés.
- D14/D15 : couleurs alignées sur les tokens Vision ; schémas de l'écosystème
  et de l'autorisation Agent corrigés, copies SVG identiques retirées au profit
  du répertoire canonique `deployment/`.

## [1.0.144] — 2026-10-10 — Capacité de synchronisation AdGuard

- Composition Agent 1.47.0, Vision 1.38.0 et Shizune 0.5.0 ; Installer 1.16.0
  nécessaire pour provisionner la nouvelle capacité explicite `adguard-sync`.
- Installer prend en charge le moteur, ses unités, la conservation et la
  restauration. Vision permet de configurer les accès et d’activer le moteur,
  séparément de sa surveillance et de la tuile Shizune existante.
- Validation locale des installations, transitions et retours arrière ;
  publication sans déploiement ni confirmation d’une restauration réelle.

## [1.0.143] — 2026-10-10 — Compatibilité des listes AdGuard vides

- Correctif urgent du défaut constaté sur INFRA-01 : Agent 1.46.1 accepte les
  listes de filtres et clients explicitement nulles dans les réponses AdGuard.
- Vision 1.37.0 et Shizune 0.5.0 conservés ; les paramètres existants sont préservés.
- Le code corrigé exécuté en mémoire sur INFRA-01 a comparé 16 sections sans
  divergence, avec les deux contrôles DNS réussis. Déploiement non effectué.

## [1.0.142] — 2026-10-10 — Supervision AdGuard administrable

- Composition Agent 1.46.0 et Vision 1.37.0 ; Shizune 0.5.0 conservé.
- Distribution du modèle `adguard-sync.example.yaml`, désactivé par défaut,
  et de son argument de service Agent. La configuration existante est conservée.
- Au démarrage de production, Agent prépare le service local pour une activation
  et un test depuis Vision, sans création manuelle de service ou de fichier.
- Shizune affiche Synchro AdGuard dans Services essentiels ; absence de mesure,
  désactivation et mesure ancienne restent non vérifiées.
- Publication validée localement ; déploiement et contrôles sur les instances
  AdGuard réelles restent à effectuer. Voir le guide de supervision.

# [1.0.141] — Sauvegarde des autorisations INFRA-01 — 2026-10-09

- Composition Agent 1.45.1, Vision 1.36.0 et Shizune 0.5.0.
- Agent exporte les autorisations durables Katsuyu/Shizune sans les anciens jobs.
  Installer 1.15.5 contrôle SQLite et ses WAL, rétablit les permissions DHCP
  et importe ces autorisations lors de la restauration.


## [1.0.140] - 2026-10-09

### Composition

- Ohana-Agent 1.44.0 → 1.45.0 : publication des noms des réservations DHCP dans
  `ohana.lan` vers AdGuard Home, registre de réconciliation et vérification de
  la réplique. Aucun bail dynamique ni DHCP AdGuard activé.
- Vision 1.36.0 et Shizune 0.5.0 inchangés.

### Reconstruction et exploitation

- Modèles et procédure d'installation du cycle DNS dans Ohana-House 2.2.0.
  Les unités et les accès AdGuard restent à installer explicitement.
- Les anciennes sauvegardes restent restaurables : restaurer d'abord leur
  composition exacte, mettre à jour vers cette release, puis configurer et
  activer la synchronisation des réservations.
- Publication avant reconstruction d'INFRA-01 ; aucune preuve de déploiement
  ni de résolution DNS réelle n'est incluse dans la validation locale.

## [1.0.139] - 2026-10-03

### Composition

- Ohana-Vision 1.35.0 → 1.36.0 : parcours des incidents, preuves et limites,
  hypothèses qualifiées et étapes de réparation datées ; correction mobile.
- Agent 1.44.0, Shizune 0.5.0 et Katsuyu 0.13.0 inchangés.

### Documentation et validation

- Suivi de phase 8, documentation Vision et recette Sandbox `incident-dossier`.
- Neuf contrôles de recette réussis ; 932 tests Vision passent.
- La recette IA locale utilise une fixture et ne prouve pas une inférence réelle.

## [1.0.138] - 2026-09-29

### Composition

- Ohana-Agent 1.43.1 → 1.44.0 : le résumé compagnon publie `services` (six
  services essentiels avec leur durée mesurée) et `logs` (journaux par
  équipement et date du dernier contrôle) ; migration additive
  `tsunade_capability_state.latency_ms`.
- Ohana-Vision 1.34.1 → 1.35.0 : passerelle Shizune `GET
  /api/shizune/requests/recent` (suivi des décisions).
- Ohana-Shizune 0.4.0 → 0.5.0 : nouvel accueil (état de Konoha avec les icônes
  de Vision, services essentiels, journaux par équipement, prévention),
  confirmation et suivi des décisions, heure de la dernière synchronisation.
- Katsuyu 0.13.0 inchangé.
- **Déployer Agent, Vision et Shizune ensemble (`ohana update`).**

### Ajouté

- Sandbox full-stack : Shizune sur le vrai résumé de l'Agent (état, services,
  journaux par équipement), suivi d'une décision, perte puis reprise de
  synchronisation.
- Documentation : `docs/Phase-7-Shizune.md` (audit des dix critères, lots,
  choix de l'utilisateur).

## [1.0.137] - 2026-09-29

### Composition

- Ohana-Agent 1.43.0 → 1.43.1 : la permission d'arrêt de Katsuyu survit à une
  réponse perdue (elle n'est épuisée qu'au rapport de Katsuyu) et le contrôle
  manuel des journaux réveille Katsuyu tout de suite.
- Ohana-Vision 1.34.0 → 1.34.1 : réveil « contrôle demandé depuis Vision ».
- Ohana-Shizune 0.4.0 et Katsuyu 0.13.0 inchangés.
- **Déployer Agent et Vision ensemble (`ohana update`).**

## [1.0.136] - 2026-09-29

### Composition

- Ohana-Agent 1.42.0 → 1.43.0 : journal des réveils et arrêts de Katsuyu
  (raison, délai de connexion, travail exécuté, arrêt ou veto), réveil sans
  réponse relancé trois fois puis abandonné explicitement, fiabilité du réveil
  mesurée, travail interrompu repris trois fois au plus puis en échec explicite.
- Ohana-Vision 1.33.0 → 1.34.0 : cycles de réveil et fiabilité du réveil dans la
  carte Katsuyu de la vue Ohana.
- Ohana-Shizune 0.4.0 inchangé.
- Hors composition : Katsuyu 0.12.1 → 0.13.0 (pas d'arrêt d'un PC sur lequel
  une session Windows est ouverte ; icône de la zone de notification relancée
  correctement après une mise à jour automatique).
- **Ordre de déploiement : Agent et Vision ensemble (`ohana update`), puis
  Katsuyu.** Un Katsuyu ancien fonctionne avec le nouvel Agent (sans rapport
  d'arrêt) ; un nouveau Katsuyu ignore l'absence de la route de rapport d'un
  Agent ancien.
- **Point d'attention Bubule** : si Windows y ouvre automatiquement une session
  au démarrage, Katsuyu refusera toujours d'éteindre le PC (comportement choisi :
  session seulement).

### Ajouté

- Phase 6 démarrée : `docs/Phase-6-Katsuyu.md` (cadre, audit des dix critères,
  lots) et scénario Sandbox `katsuyu-wake-cycle` (cycle de réveil complet, veto
  de session Windows, réutilisation d'un worker disponible sans réveil) ;
  étendu au lot 2 (PC muet : relances puis abandon, démarrage manuel tardif,
  fiabilité du réveil mesurée) ; scénario `katsuyu-resilience` (job interrompu
  repris puis abandonné, runtime IA absent, aucune conclusion artificielle).

## [1.0.135] - 2026-09-29

### Composition

- Ohana-Agent 1.41.0 → 1.42.0 : anomalies de journaux nommées par composant
  (Tapo, Kasa, Shelly...) et composants acceptables comme connus, statistiques
  détaillées et classement des réparations, corrélations entre équipements par
  dépendance déclarée.
- Ohana-Vision 1.32.0 → 1.33.0 : page Tsunade en deux colonnes (le dépliant
  « Règles appliquées » ne bloque plus la navigation), journaux par composant,
  onglet « Bilan » détaillé, réparations connues classées.
- Ohana-Shizune 0.4.0 inchangé.
- Hors composition : Katsuyu 0.12.1 (tracebacks chaînés, identifiants
  d'appareils Shelly, vérification de mise à jour à chaque démarrage).
- **Ordre de déploiement : Agent et Vision ensemble (`ohana update`), puis
  Katsuyu.** Un Katsuyu ancien fonctionne avec le nouvel Agent, et le nouvel
  Agent avec un ancien Vision : les composants n'apparaissent alors pas.

### Ajouté

- Sandbox : scénario `log-components` (HA-01 par composant : tracebacks
  chaînés, appareils Shelly, acceptation d'un composant sauf ses lignes
  critiques, nouveau texte d'erreur le lendemain) ; `known-repair-history`
  vérifie les statistiques détaillées et le classement ; `preventive-drifts`
  vérifie la corrélation par dépendance déclarée et son absence sans
  déclaration ; le parcours `--full-stack` accepte un composant depuis Vision.

### Modifié

- Sandbox `--full-stack` : la page Tsunade en deux colonnes (onglets de
  surveillance) ; le parcours déplie toutes les règles préventives et vérifie
  que les incidents restent visibles et que la colonne de droite défile.

## [1.0.134] - 2026-09-29

### Composition

- Ohana-Agent 1.40.0 → 1.41.0 : journaux calmes pendant une panne de Vision,
  Linky sans faux incident au redémarrage, `host.health` en heure de Paris,
  Agent figé visible dans Home Assistant, détail des vitaux (`/v1/vitals`),
  nouvelles tendances préventives adaptatives et saisonnières, mise en
  sourdine des dérives, comparaison plus fine et historique des incidents.
- Ohana-Vision 1.31.0 → 1.32.0 : vue Ohana détaillée, vue « Historique »,
  incidents semblables, dérives corrélées, suivies ou ignorées.
- Ohana-Shizune 0.4.0 inchangé.
- Hors composition : Katsuyu 0.12.0 (journaux ZWAVE-01 complets, détail de
  l'hôte), installé automatiquement par Katsuyu 0.11.0 quand le PC est inactif.
- **Ordre de déploiement : l'Agent avant Katsuyu** (un Agent 1.40 refuse la
  section `host` ; Katsuyu repart alors sans elle).

- Phase 5 clôturée le 29 septembre après les validations réelles sur Konoha
  (ROADMAP, `docs/Phase-5-Ohana-supervise-Ohana.md`) ; réserve : notification
  pendant une panne de Vision non reçue en réel.
- Scénario `agent-restart-quiet` : panne de Vision sans avertissements
  répétés, redémarrage de l'Agent sans incident Linky, `host.health` à
  l'heure de Paris (Agent 1.40.0 échoue).
- Hors composition : Katsuyu 0.11.0 publié (mise à jour automatique quand le
  PC est inactif), déjà installé sur Bubule.
- Durcissement continu des phases 1, 3, 4 et 5 (ROADMAP) : ZWAVE-01 complet
  malgré le volume de ses journaux, comparaison plus fine et historique des
  incidents, nouvelles tendances préventives adaptatives et saisonnières,
  Agent figé visible dans Home Assistant, vue Ohana détaillée. Scénarios
  `agent-frozen-heartbeat`, `preventive-drifts`, `incident-history` ;
  `supervisor-log-window` et `ohana-self-supervision` étendus.

## [1.0.133] - 2026-09-28

### Composition

Publiée le jour même de 1.0.132, à la demande de l'utilisateur.

- Ohana-Agent 1.39.0 → 1.40.0 : vitaux des composants internes, démarrage
  sans Vision, sonde de Vision (incident sans réparation, notification
  d'escalade), runtimes et dernier travail de Katsuyu, dates des appareils
  Shizune à l'heure de Paris.
- Ohana-Vision 1.30.0 → 1.31.0 : vitaux (`/api/runtime/vitals`), bandeau
  « Agent silencieux », passerelle Shizune mesurée, vue **Ohana** ; Shizune
  servi avec revalidation (carte « Prévention » absente sur iPhone).
- Ohana-Shizune 0.4.0 inchangé.
- Hors composition : Katsuyu 0.10.0 déclare ses runtimes.
- **Ordre de déploiement : Vision avant l'Agent** (la sonde de l'Agent 1.40.0
  traite un Vision sans vitaux comme indisponible), puis Katsuyu.

- Phase 5, lot 5 : scénario `ohana-self-supervision` (vue Ohana dans
  Chromium alimentée par l'Agent, Katsuyu, Vision et Shizune réels ;
  composant muet, PC éteint, API Agent arrêtée, mobile). Doc de phase :
  lot 5, estimation de charge et plan de validation réelle.
- Phase 5, lot 4 : scénario `katsuyu-shizune-vitals`, Agent HTTP, worker
  Katsuyu et pont Shizune de Vision réels ; runtimes et dernier job par
  capacité, passerelle et dernière synchronisation Shizune, aucun incident.
- Phase 5, lot 3 : scénario `agent-silent`, Vision HTTP/SQLite et Chromium
  sans API Agent ; silence détecté avec l'horloge de Vision, avertissement
  sans événement entrant, reprise et distinction d'une panne de lecture.
- Phase 5, lot 2 validé localement : scénario `vision-startup-recovery`
  avec Agent, file SQLite et serveur Vision HTTP réels ; démarrage sans
  Vision, diagnostic, notification, livraison des observations et résolution.
  31/31 scénarios, parcours journaux et full-stack PASS. Validation réelle
  sur Konoha encore à faire.
- Phase 5 démarrée : document de suivi
  `docs/Phase-5-Ohana-supervise-Ohana.md`, lien et choix de l'utilisateur
  dans la roadmap.
- Sandbox : scénario `agent-component-stale` (un composant interne de
  l'Agent muet ouvre un incident `host.health` déterministe, résolu à sa
  reprise ; Agent 1.39.0 échoue).

## [1.0.132] - 2026-09-28

### Composition

Publiée le jour même de 1.0.131, à la demande de l'utilisateur.

- Ohana-Agent 1.38.1 → 1.39.0 : maintenance préventive de Tsunade (trois
  règles sur 7 jours, `GET /v1/preventive`, essentiel pour Shizune),
  rattrapage de l'historique par Katsuyu (`trends.history_backfill`),
  connexion iCloud surveillée et publiée à Home Assistant.
- Ohana-Vision 1.29.1 → 1.30.0 : section « Maintenance préventive » avec les
  règles, l'état du rattrapage et le bouton « Rattraper l'historique avec
  Katsuyu ».
- Ohana-Shizune 0.3.0 → 0.4.0 : carte « Prévention » dans l'essentiel.
- Hors composition : Katsuyu 0.9.0 exécute le rattrapage. Déployer Platform
  avant de mettre Katsuyu à jour ; un Katsuyu mis à jour avant l'Agent
  continue sans ce type de travail.
- Phase 4, maintenance préventive :
  Tsunade garde un historique journalier compact de la santé d'INFRA-01 et
  applique trois règles explicables sur 7 jours — croissance du disque
  (hausse médiane), redémarrages répétés, interruptions réseau répétées.
  Synthèse « Konoha est stable. / À surveiller / Aucune intervention
  nécessaire. », détail et règles dans Vision, essentiel dans Shizune ;
  jamais d'incident ni de réparation. Suivi :
  [docs/Phase-4-Maintenance-preventive.md](docs/Phase-4-Maintenance-preventive.md).
- Sandbox : scénario `preventive-trends` (semaine normale sans alerte, trois
  dérives détectées, même verdict après redémarrage de l'Agent, lectures sans
  effet, sans Katsuyu) ; `--full-stack` vérifie la section Vision et la carte
  Shizune avec le vrai résumé de l'Agent. `repair-verification-probe` et
  `tsunade-observation-wiring` ferment aussi le moniteur préventif, qui partage
  la base de contrôle (Windows refusait la suppression du répertoire).
- Phase 4, lot 3 : les jours manquants
  de l'historique du disque sont reconstruits par Katsuyu depuis les
  statistiques horaires de HA-01 (travail `trends.history_backfill`),
  automatiquement toutes les 6 h s'il manque un jour, ou depuis Vision ; un
  jour mesuré par l'Agent n'est jamais remplacé. Katsuyu se réenregistre sans
  les types de travail qu'un Agent plus ancien ne connaît pas.
- Sandbox : scénario `preventive-backfill` (vrai gestionnaire Katsuyu, Home
  Assistant simulé, Katsuyu d'abord absent) ; `--full-stack` demande le
  rattrapage depuis Vision et le fait exécuter par le vrai worker Katsuyu en
  HTTPS contre un Home Assistant WebSocket local.
- Sandbox : scénario `icloud-connectivity-mqtt`. Le contrôle iCloud et le
  publieur MQTT réels de l'Agent tournent avec un rclone et un broker
  simulés : jeton expiré au démarrage (message réel d'INFRA-01 du 28
  septembre), reconnexion une heure plus tard, puis iCloud lent (2 s,
  HTTP 421). Home Assistant doit découvrir « Connexion iCloud » et « État
  iCloud » sur Ohana Platform, recevoir chaque état retenu, et le tick du
  planificateur ne doit ni attendre rclone ni lancer un second contrôle.
  Agent 1.38.1 n'a pas ce contrôle et échoue.

## [1.0.131] - 2026-09-28

### Composition

Publiée le jour même de 1.0.130, au titre de l'exception « défaut constaté
en production » de la politique de versions.

- Ohana-Agent 1.38.0 → 1.38.1 :
  - pages lisibles pendant le traitement d'un résultat Katsuyu : les lectures
    d'incidents et de Shizune n'attendent plus le cycle worker (seize 502 de
    Vision le 28 septembre, jusqu'à 38 s de verrou) ;
  - journal d'INFRA-01 allégé : plus de ligne `INFO` par tâche planifiée
    réussie (environ 26 000 lignes par jour) ;
  - télémétrie Home Assistant dégradée 10 minutes quand l'entité manque
    pendant un redémarrage (SUN-01 critique à tort pendant la mise à jour
    d'HA-01) ;
  - résolution manuelle déclarable jusqu'à 10 minutes après la résolution ;
    dernière réussite d'une réparation connue datée de la résolution.
- Ohana-Vision 1.29.0 → 1.29.1 : « Réactiver » accessible dans « Contrôles,
  bilan et réparations connues », chargement indiqué, formulaire manuel
  après la résolution ; cause d'un 502 de l'Agent journalisée.
- Shizune 0.3.0 inchangé. Hors composition : Katsuyu 0.8.20 lit la fenêtre
  entière des journaux du Supervisor (ZWAVE-01 tronqué chaque jour depuis le
  20 septembre).
- Sandbox : scénario `slow-completion-reads`. L'écriture d'une revue de
  journaux prend 3 s, comme sur la carte SD d'INFRA-01 ; la liste et le
  détail des incidents, la synthèse et les demandes Shizune, lus en même
  temps, doivent répondre en moins d'une seconde. Agent 1.38.0 attend 3 s
  à chaque lecture (502 de Vision le 28 septembre).
- Sandbox : scénario `supervisor-log-window`. Un faux Supervisor renvoie
  30 000 lignes sur 25 heures : la fenêtre de 24 h doit être couverte sans
  troncature, et l'erreur de la veille écartée. Katsuyu 0.8.19 demande
  10 001 lignes et déclare la collecte tronquée.
- Sandbox : scénario `home-assistant-restart-grace`. Un Home Assistant
  simulé en HTTP répond « Entity not found » : l'incident doit s'ouvrir
  dégradé, devenir critique après 10 minutes, se résoudre au retour de la
  valeur, et une valeur périmée doit rester critique aussitôt. Agent 1.38.0
  ouvre un incident critique dès le début et échoue.
- Sandbox : `manual-resolution` déclare aussi une action juste après le
  retour à l'état sain. Elle doit être acceptée comme déclarée après coup.
  Agent 1.38.0 la refuse et le scénario échoue.

## [1.0.130] - 2026-09-28

### Composition

- Ohana-Agent 1.37.0 → 1.38.0 (Phase 3) :
  - mémoire opérationnelle : chaque réparation connue compte ses tentatives,
    réussites et échecs, avec son état actif, désactivé ou obsolète ;
  - proposition fondée sur une réparation connue : même symptôme, même preuve
    confirmée et même action, avec son historique dans la demande
    d'autorisation, qui reste obligatoire ;
  - résolution manuelle déclarée par l'utilisateur, vérifiée par Shikamaru et
    conservée comme piste connue seulement après accord, jamais exécutée.
- Ohana-Vision 1.28.0 → 1.29.0 : « Réparations connues » dans le bilan,
  encadré « Réparation connue » sur une proposition, formulaire « J'ai
  corrigé manuellement » ; le WAL SQLite n'est plus recopié dans `vision.db`
  pendant une requête d'ingestion. Cette recopie bloquait l'ingestion plus de
  5 s environ toutes les 4 minutes sur la carte SD d'INFRA-01, et l'Agent
  abandonnait ses livraisons.
- Shizune 0.3.0 inchangé. Hors composition : Katsuyu 0.8.19 date les lignes
  d'add-on sans date (teleinfo2mqtt). Correction de la note 1.0.129 : le DNS
  n'était pas la cause des trames Linky refusées. teleinfo2mqtt envoie vers
  l'adresse IP, les refus n'avaient lieu que pendant les redémarrages de
  l'Agent, et Katsuyu recomptait chaque jour tout le journal de l'add-on.
- Sandbox : `log-noise-triage` rejoue LINKY-01 tel qu'en production, avec des
  lignes sans date et, le jour 2, un journal qui contient encore les refus de
  la veille. Le jour 2 ne doit rien recompter et l'incident doit se résoudre.
  Katsuyu 0.8.18 recompte les 150 refus et échoue.
- Sandbox : scénario `vision-checkpoint-off-ingestion`. 600 observations
  franchissent plusieurs fois le seuil de checkpoint automatique de SQLite, et
  `vision.db` ne doit jamais être écrit pendant une requête d'ingestion. Le
  WAL doit aussi être recopié à l'arrêt. Vision 1.28.0 écrit `vision.db`
  pendant 7 requêtes et échoue.
- Sandbox : scénario `manual-resolution` (Phase 3, lot 3). Une action
  manuelle est déclarée, confirmée par Shikamaru, puis conservée seulement
  après accord, avec l'avertissement sur la causalité. La piste ressemble à
  une commande et n'est pourtant jamais rattachée à une réparation ni
  comptée. Une action non suivie d'un retour sain n'est pas confirmée. Le
  parcours `--full-stack` déclare l'action depuis Vision et conserve la
  piste depuis « Réparations à confirmer ».
- Sandbox : scénario `known-repair-history` (Phase 3, lots 1 et 2). La proposition
  suivante cite la réparation connue sur preuve confirmée, et la demande
  d'autorisation cite son historique. Rejoué sans le lot 2, il échoue. La réparation
  dnsmasq connue est exécutée quatre fois par les vrais services Agent et
  SQLite. Chaque exécution est comptée avec son résultat, même après reprise.
  Une réparation déjà connue ne redemande pas d'enregistrement. Une fois
  désactivée, elle n'est plus proposée ni comptée. Le parcours `--full-stack`
  vérifie l'encadré « Réparation connue » d'une nouvelle proposition, puis la
  liste dans Vision, où il désactive la réparation.

## [1.0.129] - 2026-09-27

### Composition

- Ohana-Agent 1.36.1 → 1.37.0 :
  - DNS : `infra-01.ohana.lan` n'est plus servi en `127.0.1.1` au réseau
    (`no-hosts`, `interface-name`), configuration mise à niveau au démarrage ;
    cause des 2 764 trames Linky refusées par jour ;
  - écritures SQLite hors de la boucle de l'Agent, en `synchronous=NORMAL` :
    fin des gels de 20 s sur la carte SD d'INFRA-01 et des « Unable to
    deliver observation » toutes les 4 minutes ;
  - un rafraîchissement de l'infrastructure en échec ne coupe plus la
    surveillance ;
  - incidents `logs.health` réservés aux erreurs et aux avertissements
    répétés au moins 100 fois en 24 h ; anomalies acceptées comme connues ;
  - capteurs hôte Home Assistant : mesure absente publiée `None`.
- Ohana-Vision 1.27.1 → 1.28.0 : santé des journaux « Sain », « Bruit de
  fond » ou « À examiner » ; « Accepter comme connue » dans le dossier d'un
  incident de journaux et « Compter à nouveau » dans le bilan.
- Shizune 0.3.0 inchangé. Hors composition : Katsuyu 0.8.18 (lignes INFO
  d'Ohana, déploiements et sauvegarde NVM Z-Wave ne sont plus des anomalies).
- Sandbox : scénario `log-noise-triage`. Il rejoue les quatre sources de
  journaux du 27 septembre et vérifie trois points : le bruit Ohana, la
  sauvegarde NVM et les avertissements rares n'ouvrent pas d'incident ; les
  refus Linky en ouvrent un, résolu après le correctif DNS ; l'erreur Kasa,
  acceptée comme connue, résout l'incident HA-01 et ne rouvre rien. Rejoué
  sur Agent 1.36.1 et Katsuyu 0.8.17, il échoue. Le parcours `--full-stack`
  accepte les anomalies depuis le dossier Vision.

## [1.0.128] - 2026-09-26

### Composition

- Ohana-Agent 1.36.0 → 1.36.1 :
  - jobs jamais démarrés déclarés `TIMEOUT` à l'heure, même worker endormi
    et Vision fermé (255 minutes de retard le 26 septembre) ;
  - les assistants de réparation en échec n'ouvrent plus d'incident
    `systemd_units_failed` durable sur INFRA-01 ;
  - complexité réduite de l'aller-retour MQTT et de l'instantané de
    diagnostic, sans changement de comportement.
- Ohana-Vision 1.27.0 → 1.27.1 : `vision.db` rend l'espace libéré par la
  purge (reconstruction unique au premier démarrage) ; cause d'une réparation
  en échec visible sur la carte ; libellé d'évaluation non répété.
- Shizune 0.3.0 inchangé. Hors composition : Katsuyu 0.8.17 (LINKY-01 n'est
  plus déclaré tronqué à tort) et Installer 1.15.1.
- Sandbox : `run.ps1 live jobs-report` affiche la fenêtre et les anomalies
  datées de la dernière collecte de chaque source.

## [1.0.127] - 2026-09-26

### Composition

- Ohana-Vision 1.26.0 → 1.27.0 :
  - section « Réparations à confirmer » : une réparation vérifiée par
    Shikamaru s'enregistre comme réparation connue sans chercher le dossier
    de l'incident résolu ; même bouton dans le bandeau de résultat et sur la
    carte ;
  - Vision ne sature plus INFRA-01 : chronologie lue par un index couvrant
    (1 211 ms → 49 ms) et rechargée seulement sur changement de statut.
- Ohana-Agent 1.36.0 et Shizune 0.3.0 inchangés.
- Sandbox : scénario `vision-ingestion-load` ; le parcours `--full-stack`
  enregistre la réparation dnsmasq depuis « Réparations à confirmer ».

## [1.0.126] - 2026-09-26

### Composition

- Ohana-Agent 1.35.1 → 1.36.0 :
  - cause d'un échec d'assistant (chrony, dnsmasq) remontée dans la
    réparation, par exemple « chrony.service est masqué » ;
  - cascade d'une panne DNS : un échec de résolution de nom est rattaché à
    l'incident DNS ou dnsmasq, sans réparation du service touché, et une
    observation DNS et DHCP immédiate est demandée ;
  - redémarrage d'un add-on lent (Z-Wave JS UI) : Home Assistant attend le
    Supervisor au lieu de ses 10 secondes par défaut.
- Ohana-Vision 1.25.0 → 1.26.0 : carte d'incident à jour après une décision,
  bandeau fidèle au résultat, titre par service et équipement, procédure
  déterministe distinguée de l'analyse Katsuyu.
- Shizune 0.3.0 inchangé.
- Sandbox : scénario `dns-cascade`, cas chrony masqué et Supervisor lent
  (délai de 10 secondes de Home Assistant simulé) dans
  `catalogue-repair-cycle`, rapport `run.ps1 live jobs-report`.

## [1.0.125] - 2026-09-26

### Composition

- Ohana-Agent 1.35.0 → 1.35.1 : fin des erreurs « Tsunade est indisponible :
  Unexpected administration failure » dans Vision ; la liste et le détail des
  incidents sont construits sous le verrou de la base Tsunade.
- Ohana-Vision 1.25.0 et Shizune 0.3.0 inchangés.
- Phase 2 clôturée : les 10 critères de sortie sont démontrés en réel.
- Sandbox : Vision du full-stack servi sur une boucle sélecteur, comme sous
  Linux en production, ce qui supprime l'arrêt bloqué après une connexion
  Chromium réinitialisée sous Windows.

## [1.0.124] - 2026-09-26

### Composition

- Ohana-Agent 1.34.0 → 1.35.0 : vérification immédiate des réparations
  (observations du service réparé demandées 20 s et 75 s après l'exécution,
  délai de stabilisation de 60 s). Une réparation chrony réussie ne finit plus
  `unverified` faute d'observation NTP avant l'échéance.
- Ohana-Vision 1.25.0 et Shizune 0.3.0 inchangés.
- Sandbox : scénario `repair-verification-probe` (bootstrap de production,
  NTP horaire) ; validations réelles du 26 septembre consignées dans la
  Phase 2.

## [1.0.123] - 2026-09-25

### Composition

- Ohana-Agent 1.33.0 → 1.34.0 : catalogue de réparations enrichi
  (add-ons teleinfo2mqtt et Z-Wave JS par le Supervisor, chrony par un
  assistant privilégié), `host.health` transmis à Tsunade, délai de
  vérification adaptatif, journal d'accès HTTP réduit aux refus et erreurs.
- Ohana-Vision 1.24.0 → 1.25.0 : risque, conséquences et échéance de
  vérification sur la carte d'incident, confirmation pour un risque moyen ou
  élevé, `Cache-Control: no-cache` sur `/ui`, journal d'accès réduit.
- Ohana-Installer 1.15.0 (publié à part) : assistant
  `ohana-chrony-restart.path`, requis par la réparation chrony.
- Sandbox : scénarios `catalogue-repair-cycle` et `vision-unavailable`,
  échéance de vérification suivie.

## [1.0.122] - 2026-09-25

### Composition

- Ohana-Agent 1.32.0 → 1.33.0 : refus et report d'une réparation supervisée
  depuis l'API d'administration, `deferred_until` sur chaque réparation.
- Ohana-Vision 1.23.0 → 1.24.0 : boutons « Refuser » et « Plus tard », état de
  la dernière réparation visible sur la carte d'incident.
- Sandbox : scénario `supervised-repair-cycle` et décisions de réparation
  cliquées dans Vision par le parcours `--full-stack`.

## [1.0.121] - 2026-09-25

### Composition

- Ohana-Agent 1.31.0 → 1.32.0 : heures de Paris uniquement, fin des expertises
  quotidiennes sur des anomalies de journaux inchangées, faits de journaux
  limités au service, procédure déterministe NTP, masquage des sessions de
  caméra dans les résultats de jobs.
- Ohana-Katsuyu 0.8.16, installé séparément sur Bubule : journaux Home
  Assistant lus en heure de Paris, lignes à heure seule datées, traceback
  rattachés à leur ligne, plafond de lignes sans fausse troncature.
- Sandbox : scénario `recurring-log-review` et scénarios alignés sur Agent 1.30
  et 1.31.

## [1.0.120] - 2026-09-25

### Composition

- Ohana-Agent 1.30.0 → 1.31.0 : libellé des investigations, corrélation entre
  incidents (`depends_on`), expiration des réparations et vérification bornée,
  catalogue de réparations supervisées avec redémarrage de l'add-on Mosquitto.
- Ohana-Vision 1.22.14 → 1.23.0 : champ « Dépend de », demande de la réparation
  connue et états `expired` / `unverified`.

## [1.0.119] - 2026-09-25

### Composition

- Ohana-Agent 1.29.19 → 1.30.0 : registre de plugins, serveur HTTP aiohttp
  (API d'administration, écouteurs Katsuyu et compagnon, réception
  Téléinformation) et découpage des gros modules.

### Ajouté

- Convention commune de commits, CHANGELOG et releases :
  `docs/Guides/Versions-et-releases.md`.
- Workflow réutilisable `commit-messages.yml` qui vérifie le format
  Conventional Commits (avertissement sur push, échec sur pull request).

## [1.0.118] - 2026-09-22

### Composition

- Ohana-Agent 1.29.18 → 1.29.19 : Déclenchement Tsunade pour les incidents sans source de journaux.

### Autres changements

- Documentation mise à jour : ROADMAP, suivi de phase.
- Sandbox : nouveaux scénarios `ambiguous_katsuyu_cycle`, `tsunade_observation_wiring`.

## [1.0.117] - 2026-09-22

### Composition

- Ohana-Agent 1.29.17 → 1.29.18 : État Supervisor Téléinformation `error`.

## [1.0.116] - 2026-09-22

### Composition

- Ohana-Agent 1.29.16 → 1.29.17 : Persistance des preuves Supervisor Téléinformation.

### Autres changements

- Documentation mise à jour : ROADMAP, suivi de phase.
- Sandbox : nouveau scénario `teleinformation_supervisor_cycle`.

## [1.0.115] - 2026-09-22

### Corrigé

- Ohana-Agent 1.29.16 privilégie désormais la preuve déterministe Supervisor
  pour une perte de Téléinformation directe lorsque `teleinfo2mqtt` est arrêté.
- Une observation répétée du même défaut Téléinformation ne rend plus son
  diagnostic immédiatement obsolète ; une modification matérielle du contexte
  continue en revanche à imposer une réévaluation.
- Vision 1.22.14, Katsuyu 0.8.15 et Shizune 0.3.0 restent compatibles.

### Validation

- Ohana-Agent : 1 559 tests réussis.
- Ohana Sandbox : 9 scénarios sur 9 PASS.
- La requalification du scénario réel `teleinfo2mqtt` reste prévue après
  déploiement de cette composition.

## [1.0.114] - 2026-09-21

### Composition

- Ohana-Agent 1.29.14 → 1.29.15 : Sûreté des preuves Tsunade.

### Autres changements

- Documentation mise à jour : ROADMAP, suivi de phase.
- Sandbox : nouveaux scénarios `exercise_logs`, `followup_evidence_cycle`, `followup_restart`, `local_diagnosis_worker_unavailable`.

## [1.0.113] - 2026-09-21

### Composition

- Ohana-Agent 1.29.13 → 1.29.14 : Stabilisation des suivis et niveaux de diagnostic.

### Autres changements

- Documentation mise à jour : ROADMAP, suivi de phase.
- Création de la Sandbox Ohana (`sandbox/run.ps1`).
- Sandbox : nouveaux scénarios `diagnostic_levels`, `katsuyu_unavailable`, `probe_confirmed_failure`, `probe_error`, `probe_timeout`, `terminal_jobs_over_16`.

## [1.0.112] - 2026-09-21

### Composition

- Ohana-Agent 1.29.12 → 1.29.13.

### Autres changements

- Documentation mise à jour : ROADMAP, suivi de phase.

## [1.0.111] - 2026-09-20

### Composition

- Ohana-Agent 1.29.11 → 1.29.12.

### Autres changements

- Documentation mise à jour : ROADMAP, suivi de phase.

## [1.0.110] - 2026-09-20

### Composition

- Ohana-Agent 1.29.10 → 1.29.11.

### Autres changements

- Documentation mise à jour : suivi de phase.

## [1.0.109] - 2026-09-20

### Composition

- Ohana-Agent 1.29.9 → 1.29.10.

### Autres changements

- Documentation mise à jour : suivi de phase.

## [1.0.108] - 2026-09-19

### Composition

- Ohana-Agent 1.29.8 → 1.29.9.

### Autres changements

- Documentation mise à jour : ROADMAP, suivi de phase.

## [1.0.107] - 2026-09-19

### Composition

- Ohana-Agent 1.29.7 → 1.29.8.

### Autres changements

- Documentation mise à jour : ROADMAP, suivi de phase.

## [1.0.106] - 2026-09-19

### Composition

- Ohana-Agent 1.29.6 → 1.29.7.

### Autres changements

- Documentation mise à jour : ROADMAP, suivi de phase.

## [1.0.105] - 2026-09-16

### Composition

- Ohana-Agent 1.29.5 → 1.29.6.

### Autres changements

- Documentation mise à jour : suivi de phase.

## [1.0.104] - 2026-09-15

### Composition

- Ohana-Agent 1.29.4 → 1.29.5.

### Autres changements

- Documentation mise à jour : suivi de phase.

## [1.0.103] - 2026-09-15

### Composition

- Ohana-Agent 1.29.3 → 1.29.4.

### Autres changements

- Documentation mise à jour : suivi de phase.

## [1.0.102] - 2026-09-15

### Composition

- Ohana-Agent 1.29.2 → 1.29.3.

### Autres changements

- Documentation mise à jour : suivi de phase.

## [1.0.101] - 2026-09-15

### Composition

- Ohana-Agent 1.29.0 → 1.29.2.

### Autres changements

- Documentation mise à jour : ROADMAP, suivi de phase.

## [1.0.100] - 2026-09-15

- Agent 1.29.0 enrichit les investigations avec la configuration MQTT et les
  contrôles Supervisor de Mosquitto et teleinfo2mqtt, en lecture seule.
- Katsuyu 0.8.7 corrige les faux positifs MQTT et régénère les réponses IA
  invalides. Mettre à jour Agent avant Katsuyu ; aucune migration YAML.
- Vision 1.22.14 et Shizune 0.3.0 restent compatibles.

## [1.0.99] - 2026-09-14

- Agent 1.28.0 et Vision 1.22.14 rendent explicite la fin d’une collecte
  complémentaire et empêchent les relances sans nouvel élément.
- Shizune 0.3.0 et Katsuyu 0.8.6 restent compatibles ; aucune migration YAML.

## [1.0.98] - 2026-09-12

- Agent 1.27.0 regroupe son code sous `src/ohana_agent` et conserve ses commandes publiques.
- Tsunade propose une collecte de journaux bornée, autorisée via Shizune puis exécutée par Katsuyu avant une réévaluation unique.
- Shizune PWA 0.3.0 affiche les autorisations et le suivi des investigations complémentaires.
- Vision 1.22.13 et Katsuyu 0.8.6 restent compatibles. Installer 1.14.3 charge cette composition depuis le catalogue distant ; aucune modification YAML requise.

## [1.0.97] - 2026-09-11

- Agent 1.26.16 reprend les incidents réseau persistés au démarrage et à
  l’enregistrement de l’architecture ; les équipements retirés sont clôturés.
- Tsunade réévalue les journaux avant de libérer Katsuyu, avec résultats repris
  après interruption et synthèse commune aux interfaces.
- Vision 1.22.13 présente les priorités et leurs dossiers. L’« État courant »
  exclut les équipements supprimés tout en conservant leur historique.
- Shizune 0.2.3 présente l’essentiel, le détail et une demande de diagnostic réelle.
- Installer 1.14.3 embarque cette composition. Katsuyu 0.8.6 est distribué
  séparément ; mettre Agent à jour avant le worker. Aucun changement YAML requis.

## [1.0.96] - 2026-09-10

### Composition

- Ohana-Agent 1.26.14 → 1.26.15.

## [1.0.95] - 2026-08-30

### Composition

- Ohana-Agent 1.26.13 → 1.26.14.

## [1.0.94] - 2026-08-30

### Composition

- Ohana-Vision 1.22.11 → 1.22.12.

## [1.0.93] - 2026-08-30

### Composition

- Ohana-Vision 1.22.10 → 1.22.11.

## [1.0.92] - 2026-08-30

### Corrigé

* Agent 1.26.13 exécute les sauvegardes planifiées en arrière-plan afin que
  l’attente de Katsuyu ne bloque plus le dispatcher Wake-on-LAN.
* Le réveil regroupé peut ainsi intervenir à la fin de la fenêtre planifiée ;
  Vision reste en 1.22.10 et Shizune en 0.2.2.

## [1.0.91] - 2026-08-29

### Ajouté

* Agent 1.26.12 expose à Katsuyu les journaux bornés d’INFRA-01 pour les jobs
  Tsunade explicitement autorisés.
* Katsuyu 0.8.4 analyse les cycles d’arrêt/démarrage et les refus de connexion.
* Vision 1.22.10 affiche et configure la source `infra-01`.
* Installer 1.14.1 migre la configuration locale sans écraser ses valeurs et
  accorde à Agent l’accès au groupe `systemd-journal`.

## [1.0.90] - 2026-08-29

### Corrigé

* Agent 1.26.11 aligne l'attente de la sauvegarde INFRA-01 sur le timeout
  prolongé du job distribué pendant la fenêtre de regroupement.
* Agent 1.26.11 conserve la dernière MAC Wake-on-LAN valide et utilise la
  configuration statique de Bubule lorsque son auto-détection est indisponible.
* Vision reste en 1.22.9, Katsuyu en 0.8.3 et Shizune en 0.2.2.

## [1.0.89] - 2026-08-28

### Corrigé

* Agent 1.26.10 prolonge les jobs automatiques créés pendant la fenêtre de
  regroupement Wake-on-LAN afin qu'ils attendent le réveil planifié de Katsuyu.
* Agent 1.26.10 classe les incidents de santé des journaux en état dégradé
  lorsqu'une investigation est nécessaire sans criticité immédiate.
* Vision 1.22.9 met en avant la décision Tsunade et ajoute le repli/dépli des
  anomalies de journaux dans la page incident.
* Katsuyu reste en 0.8.3 et Shizune en 0.2.2.

## [1.0.88] - 2026-08-27

### Corrigé

* Agent 1.26.9 distingue l’évaluation automatique du clic opérateur : « Lancer
  le diagnostic » demande toujours une analyse Katsuyu sur un incident actif.
* Vision reste en 1.22.8, Katsuyu en 0.8.3 et Shizune en 0.2.2.

## [1.0.87] - 2026-08-27

### Corrigé

* Agent 1.26.8 accorde jusqu’à 8 192 jetons aux diagnostics Katsuyu et accepte
  un plafond contractuel de 16 384 jetons.
* Katsuyu 0.8.3 utilise une fenêtre de 32 768 jetons, réserve la génération au
  JSON structuré et migre l’installation existante sans retélécharger le modèle.
* Vision 1.22.8 affiche l’erreur technique exacte lorsque l’analyse échoue.
* Shizune reste en 0.2.2 et ne reçoit toujours aucune voie d’exécution directe.

## [1.0.86] - 2026-08-27

### Corrigé

* Agent 1.26.7 produit des modèles Home Assistant ciblés à partir des entités
  explicitement citées dans les journaux.
* Katsuyu 0.8.2 conserve ces références structurées dans son analyse bornée.
* Vision 1.22.7 garde les commandes dans Tsunade et Shizune 0.2.2 reste centré
  sur les décisions mobiles.

## [1.0.85] - 2026-08-27

### Ajouté

* Agent 1.26.6 conserve les commandes d'investigation en lecture seule issues de
  Katsuyu AI et les expose au contrat compagnon Shizune sans hypothèses brutes.
* Vision 1.22.6 refond la page incident Tsunade pour rendre l'analyse exploitable
  et relaie les suggestions copiables vers Shizune.
* Shizune 0.2.1 affiche les suggestions Tsunade et permet uniquement leur copie
  manuelle, sans exécution directe.

### Sécurité

* Agent/Tsunade restent le point de validation et d'exécution ; Vision et
  Shizune ne fournissent qu'une aide opérateur en lecture seule.

## [1.0.84] - 2026-08-27

### Ajouté

* Shizune 0.2.0 se connecte au contrat compagnon borné de Tsunade par la
  passerelle de même origine de Vision.
* Vision 1.22.5 expose la PWA sous `/shizune/`, relaie uniquement les routes
  compagnon autorisées et affiche la version installée de Shizune.
* Installer 1.14.0 installe la PWA et configure de façon idempotente la CA et
  la passerelle compagnon de Vision.

### Sécurité

* Agent 1.26.5 reste le seul point de validation et d’exécution ; Vision ne
  conserve aucun jeton compagnon et exclut les réponses privées des caches.
* Le mode HTTP de Shizune est réservé au Wi-Fi de confiance ou à WireGuard.

## [1.0.83] - 2026-08-27

### Composition

- Ohana-Vision 1.22.3 → 1.22.4.

## [1.0.82] - 2026-08-27

### Composition

- Ohana-Shizune 0.1.1 (ajouté).

## [1.0.81] - 2026-08-27

### Composition

- Ohana-Agent 1.26.4 → 1.26.5.
- Ohana-Vision 1.22.2 → 1.22.3.

## [1.0.80] - 2026-08-27

### Composition

- Ohana-Agent 1.26.3 → 1.26.4.
- Ohana-Vision 1.22.1 → 1.22.2.

## [1.0.79] - 2026-08-25

### Composition

- Ohana-Agent 1.26.2 → 1.26.3.

## [1.0.78] - 2026-08-25

### Composition

- Ohana-Agent 1.26.1 → 1.26.2.

## [1.0.77] - 2026-08-25

### Composition

- Ohana-Agent 1.26.0 → 1.26.1.
- Ohana-Vision 1.22.0 → 1.22.1.

## [1.0.76] - 2026-08-25

### Composition

- Ohana-Agent 1.25.0 → 1.26.0 : Administration Wake-on-LAN.
- Ohana-Vision 1.21.3 → 1.22.0 : Wake-on-LAN des workers.

## [1.0.75] - 2026-08-25

### Composition

- Ohana-Agent 1.24.1 → 1.25.0 : Wake-on-LAN piloté par Katsuyu.

## [1.0.74] - 2026-08-24

### Composition

- Ohana-Vision 1.21.1 → 1.21.3.

## [1.0.73] - 2026-08-24

- Republication sans changement de composition.

## [1.0.72] - 2026-08-24

### Composition

- Ohana-Agent 1.24.0 → 1.24.1 : Accès aux journaux HAOS.
- Ohana-Vision 1.21.0 → 1.21.1 : Suivi des contrôles de journaux.

## [1.0.71] - 2026-08-24

### Ajouté

* Agent 1.24.0 héberge le contrat compagnon Shizune borné et les notifications
  APNs facultatives, sans voie d’exécution contournant Tsunade ou Agent.
* Vision 1.21.0 administre l’association et la révocation des iPhone Shizune.
* Installer 1.11.0 migre les configurations locales vers le listener TLS
  Shizune sans remplacer les valeurs existantes.

### Corrigé

* Les sauvegardes distribuées tolèrent les verrous SQLite transitoires, bornent
  le WAL Vision et conservent jusqu’à Katsuyu le détail français d’un refus.

### Validation

* Agent : 1 341 tests réussis, 1 ignoré, installation isolée validée.
* Vision : 865 tests réussis.
* Katsuyu : 58 tests réussis et `KatsuyuSetup.exe` 0.6.2 construit.
* Installer : 299 tests réussis et migration idempotente vérifiée.

## [1.0.70] - 2026-08-24

### Ajouté

* Agent 1.23.0 étend la collection d’incidents existante avec une synthèse
  bornée du dernier contrôle des journaux, des interventions, des réparations
  apprises et de leur taux de réussite.
* Vision 1.20.0 complète le cockpit Tsunade : santé des journaux HA-01,
  LINKY-01 et ZWAVE-01, références et évolutions, causes possibles,
  conséquences et résultats des réparations.
* Katsuyu 0.6.1 expose le nombre d’occurrences de référence utilisé par son
  analyse déterministe et renforce les réponses françaises du moteur local.

### Nomenclature

* Les noms techniques Agent, Vision, Installer, Platform et House restent
  inchangés. Konoha désigne l’infrastructure, Shikamaru la supervision et
  Tsunade la coordination et l’expertise.

### Validation

* Agent : 1 336 tests réussis, 1 ignoré.
* Vision : 864 tests réussis.
* Katsuyu : 57 tests réussis.

## [1.0.69] - 2026-08-24

### Ajouté

* Agent 1.22.0 livre le cycle d'expertise Tsunade : procédures connues,
  investigations déterministes bornées et recours facultatif à Katsuyu AI
  uniquement lorsque les preuves restent insuffisantes.
* Katsuyu 0.6.0 retourne des hypothèses structurées avec causes possibles,
  éléments concordants et contradictoires, confiance et investigations
  proposées ; le LLM ne décide ni n'exécute aucune action.
* Vision 1.19.0 déclenche ce cycle via Agent et expose séparément faits,
  hypothèses et propositions non autorisées dans la chronologie des incidents.

### Sécurité et compatibilité

* Le contexte IA exclut les journaux bruts, la topologie complète et
  l'historique global ; Agent conserve les résultats IA comme hypothèses en
  attente de décision Tsunade.
* Le contrat avancé version 2 reste compatible avec les anciens résultats IA
  version 1, et tout fonctionne sans worker IA.

### Validation

* Agent : 1 333 tests réussis, 1 ignoré, Ruff, format, construction et
  installation isolée validés.
* Vision : 864 tests réussis, Ruff, rendu bureau et artefacts validés.
* Katsuyu : 57 tests réussis, Ruff et installateur Windows 0.6.0 validés.

## [1.0.68] - 2026-08-24

### Validation

* Agent 1.19.0 
* Vision 1.17.0 et Katsuyu 0.3.1 restent inchangés et compatibles.

## [1.0.67] - 2026-08-21

### Corrigé

* Agent 1.18.1 produit un instantané Vision compact avec `VACUUM INTO`, sans
  modifier la base source ni recopier ses pages SQLite libres dans le tmpfs.
* La préparation de l'instantané précède désormais la réponse HTTP ; un manque
  d'espace est retourné à Katsuyu sous forme d'erreur structurée.

### Validation

* Agent : 1 319 tests réussis, 1 ignoré ; Ruff et installation isolée du wheel
  validés.
* Vision 1.17.0 et Katsuyu 0.3.1 restent inchangés et compatibles.

## [1.0.66] - 2026-08-20

### Ajouté

* Agent 1.18.0 déporte compression et chiffrement de la sauvegarde INFRA-01
  vers le job déterministe `backup.infra` exécuté par Katsuyu 0.3.0.
* Agent expose `AVAILABLE`, `UNAVAILABLE`, `WAKING` et `woken_by_ohana`, puis
  peut émettre un Wake-on-LAN strictement configuré.
* Vision 1.17.0 affiche ces états et la provenance du réveil sans dupliquer
  l'état détenu par Agent.

### Sécurité et ressources

* Le canal HTTPS, le jeton individuel, le propriétaire et la tentative du job
  protègent les flux ; aucun shell, chemin arbitraire ou secret rclone n'est
  confié au worker.
* INFRA-01 ne conserve que l'instantané SQLite cohérent en tmpfs et relaie
  l'artefact chiffré directement vers rclone.
* Aucune extinction automatique de Bubule n'est livrée dans cette composition.

### Validation

* Agent : 1 317 tests réussis, 1 ignoré ; Vision : 864 tests réussis ;
  Katsuyu : 34 tests réussis ; Ruff et syntaxes JavaScript validés.

## [1.0.65] - 2026-08-20

### Ajouté

* Agent 1.17.0 sert Katsuyu sur un listener HTTPS dédié et restreint aux routes
  worker nécessaires.
* Vision 1.16.0 présente le code d'appairage avec l'empreinte SHA-256 complète
  de l'autorité locale.
* Installer 1.10.0 provisionne la PKI locale, le jeton worker et les permissions
  nécessaires sur INFRA-01.
* Katsuyu 0.2.0 épingle cette autorité et refuse les connexions Agent en HTTP.

### Sécurité

* L'administration Agent reste locale ; aucun nouveau proxy, bus ou mécanisme
  d'authentification n'est introduit.
* Les clés privées et les jetons conservent des ACL minimales et l'appairage
  reste soumis à l'autorisation explicite de Tsunade/Vision.

### Validation

* Agent : 1 312 tests réussis, 1 ignoré ; Vision : 864 tests réussis ;
  Installer : 297 tests réussis ; Katsuyu : 31 tests réussis ; Ruff validé.

## [1.0.64] - 2026-08-20

### Ajouté

* Agent 1.16.0 expose l'appairage temporaire approuvé des workers Katsuyu,
  leurs capacités et les contrats de jobs déterministes.
* Vision 1.15.0 ajoute la page **Workers Katsuyu** pour autoriser ou refuser
  une demande après comparaison du code affiché sur Bubule.

### Sécurité

* Vision ne reçoit ni le secret d'appairage ni le jeton worker.
* Agent lie chaque jeton individuel à l'identité du worker et ne le conserve
  que sous forme de SHA-256.

### Validation

* Agent 1.16.0 : Ruff, 1 311 tests réussis, 1 ignoré, packaging et installation
  propre vérifiés.
* Vision 1.15.0 : Ruff, 863 tests réussis, packaging et installation isolée du
  wheel vérifiés.

## [1.0.63] - 2026-08-20

### Corrigé

* Vision 1.14.4 sert la page Hôte depuis la boucle ASGI sans attendre le pool
  de threads utilisé par les vagues d'ingestion.
* Agent 1.15.2 ne laisse plus l'unité DHCP en échec lorsque son répertoire
  d'exécution disparaît pendant un arrêt normal.

### Validation

* Agent 1.15.2 : Ruff, 1 309 tests réussis, 1 ignoré, wheel et Katsuyu vérifiés.
* Vision 1.14.4 : Ruff, 863 tests réussis et installation isolée du wheel.

## [1.0.62] - 2026-08-20

### Corrigé

* La composition 1.0.60 contenant Vision 1.14.2 est classée historique après
  la détection de la régression `host.health`.
* La composition stable reste Agent 1.15.1 / Vision 1.14.3.

## [1.0.61] - 2026-08-20

### Corrigé

* Vision 1.14.3 conserve aussi les derniers états de type `device` dans son
  état compact, ce qui restaure `host.health` sans réintroduire de lecture
  SQLite ni polluer la timeline de santé.

### Validation

* Vision 1.14.3 : Ruff, 863 tests réussis et installation isolée du wheel.
* Régression 1.14.2 détectée puis remplacée avant validation finale.

## [1.0.60] - 2026-08-20

### Corrigé

* Vision 1.14.2 sert la dernière santé Hôte depuis l'état compact du
  processeur persistant, sans attendre le verrou SQLite pendant les vagues
  périodiques d'observations.

### Validation

* Vision 1.14.2 : Ruff, 863 tests réussis et installation isolée du wheel.
* Composition Agent 1.15.1 / Vision 1.14.2 validée avec Ohana-Installer 1.9.7.

## [1.0.59] - 2026-08-20

### Ajouté

* Agent 1.15.1 fournit le premier exécutable Katsuyu dans le dépôt Agent, avec
  `system.health` comme unique handler déclaré et le protocole/jeton worker
  existants.

### Corrigé

* L'export durable Agent vers Vision ne bloque plus les nouveaux cycles de
  supervision pendant le rattrapage d'une file.
* Vision 1.14.1 conserve un processeur d'observations unique et utilise des
  index dédiés pour l'état courant et la dernière santé Hôte.

### Validation

* Agent 1.15.1 : 1 308 tests réussis, 1 ignoré, installation propre et
  commande `ohana-katsuyu` vérifiée.
* Vision 1.14.1 : 862 tests réussis, installation isolée et 3 actifs vérifiés
  par SHA-256.
* Catalogue et manifeste 1.0.59 validés avec Ohana-Installer 1.9.7.

## [1.0.58] - 2026-08-20

### Ajouté

* Composition d'Ohana-Agent 1.15.0 et Ohana-Vision 1.14.0 : protocole de jobs
  distribués Tsunade vers Katsuyu avec `system.health` comme premier contrat
  déterministe, désactivé par défaut et sans shell arbitraire.
* Mesures de RAM, swap et température de l'hôte, ainsi que l'instrumentation
  des temps de traitement et d'accès au stockage.

### Modifié

* Vision reconstruit l'état courant par requêtes SQLite indexées et bornées,
  sans charger tout l'historique en mémoire ; rétention, purge et pagination
  sont configurables.
* Les files d'observations, requêtes historiques et opérations de sauvegarde
  disposent de limites destinées à protéger INFRA-01.
* La composition 1.0.48 passe au statut `legacy` afin de conserver la
  recommandée et neuf compositions antérieures dans le menu Installer.

### Validation

* Agent 1.15.0 : 1302 tests réussis, 1 ignoré, installation propre et
  15 payloads vérifiés par SHA-256.
* Vision 1.14.0 : 858 tests réussis, installation isolée et 3 actifs vérifiés
  par SHA-256.
* Catalogue et manifeste 1.0.58 validés avec Ohana-Installer 1.9.7.

## [1.0.57] - 2026-08-13

### Corrigé

* Composition d'Ohana-Agent 1.14.4 et Ohana-Vision 1.13.1 : le chiffrement
  INFRA-01 ferme correctement son flux vers `age` et ne reste plus bloqué
  indéfiniment sur **Backup in progress**.
* La fiche équipement conserve une action de sauvegarde stable pendant les
  rafraîchissements temps réel et ne décale plus son contenu sur mobile.

### Modifié

* La composition 1.0.47 passe au statut `legacy` afin de conserver la
  recommandée et neuf compositions antérieures dans le menu Installer.

### Validation

* Agent 1.14.4 : 1285 tests réussis, 1 ignoré, installation propre et
  15 payloads vérifiés par SHA-256.
* Vision 1.13.1 : 854 tests réussis, syntaxe JavaScript, installation isolée et
  4 actifs vérifiés par SHA-256.
* Catalogue et manifeste 1.0.57 validés avec Ohana-Installer 1.9.7.

## [1.0.56] - 2026-08-13

### Corrigé

* Composition d'Ohana-Agent 1.14.3 et Ohana-Vision 1.13.0 : les archives
  INFRA-01 sont compressées avant chiffrement afin que l'instantané SQLite et
  l'archive puissent coexister dans le tmpfs limité de `/run`.
* Les erreurs d'`age` ne sont plus masquées par le message générique
  `[Errno 32] Broken pipe`.

### Modifié

* La composition 1.0.46 passe au statut `legacy` afin de conserver la
  recommandée et neuf compositions antérieures dans le menu Installer.

### Validation

* Agent 1.14.3 : 1285 tests réussis, 1 ignoré, installation propre et
  15 payloads vérifiés par SHA-256.
* Installer 1.9.7 : 294 tests réussis et restauration des tar compressés
  validée tout en conservant la compatibilité antérieure.
* Catalogue et manifeste 1.0.56 validés avec Ohana-Installer.

## [1.0.55] - 2026-08-13

### Corrigé

* Composition d'Ohana-Agent 1.14.2 et Ohana-Vision 1.13.0 : la sauvegarde
  INFRA-01 obtient la version de Vision via l'API locale `/api/version`, sans
  accéder à l'environnement privé du compte `ohana-vision`.

### Modifié

* La composition 1.0.45 passe au statut `legacy` afin de conserver la
  recommandée et neuf compositions antérieures dans le menu Installer.

### Validation

* Agent 1.14.2 : 1283 tests réussis, 1 ignoré, installation isolée et
  15 payloads vérifiés par SHA-256.
* Catalogue et manifeste 1.0.55 validés avec Ohana-Installer.

## [1.0.54] - 2026-08-13

### Corrigé

* Composition d'Ohana-Agent 1.14.1 et Ohana-Vision 1.13.0 : la sauvegarde
  INFRA-01 lit désormais la version de Vision depuis son environnement Python
  dédié et ne bloque plus pendant l'inventaire.

### Modifié

* La composition 1.0.44 passe au statut `legacy` afin de conserver la
  recommandée et neuf compositions antérieures dans le menu Installer.

### Validation

* Agent 1.14.1 : 1282 tests réussis, 1 ignoré, installation isolée et
  15 payloads vérifiés par SHA-256.
* Catalogue et manifeste 1.0.54 validés avec Ohana-Installer.

## [1.0.53] - 2026-08-13

### Ajouté

* Composition d'Ohana-Agent 1.14.0 et Ohana-Vision 1.13.0 : l'identité `age`
  d'INFRA-01 est créée localement et sa copie de récupération est validée dans
  iCloud avant chaque sauvegarde.
* Ohana-Installer 1.9.0 récupère cette identité lors d'une restauration iCloud
  avant tout déchiffrement, puis la réinstalle sur la nouvelle machine.
* Le passage à Installer 1.9.0 migre atomiquement `backup.yaml` sans remplacer
  les cibles, secrets, horaires ni réglages locaux.

### Modifié

* La fenêtre de support du catalogue est limitée à la composition recommandée
  et aux neuf compositions antérieures.
* Les compositions 1.0.42 et antérieures passent au statut `legacy` : elles
  restent déclarées pour permettre la restauration exacte d'une ancienne
  sauvegarde, mais ne sont plus proposées dans le menu interactif.

### Validation

* Agent 1.14.0 : 1279 tests réussis, 1 ignoré, installation isolée et
  15 artefacts vérifiés.
* Vision 1.13.0 : 852 tests, syntaxe JavaScript, installation isolée et
  4 artefacts vérifiés.
* Installer 1.9.0 : 279 tests, installation isolée et 3 artefacts vérifiés.

## [1.0.52] - 2026-08-13

### Corrigé

* Composition d'Ohana-Agent 1.13.1 et Ohana-Vision 1.12.1 : le plugin commun
  aux sauvegardes HAOS et INFRA-01 est désormais présenté comme
  **Sauvegardes**.
* Vision guide la génération sous Windows du destinataire public `age` et
  distingue explicitement la clé publique de l'identité privée.
* Ohana-Installer 1.8.1 affiche l'utilitaire `age` dans le manifeste et indique
  s'il a été installé ou s'il était déjà présent.

### Validation

* Agent 1.13.1 : 1279 tests réussis, 1 ignoré, installation propre et
  15 artefacts vérifiés.
* Vision 1.12.1 : 852 tests, syntaxe JavaScript, installation propre et
  3 artefacts vérifiés.
* Installer 1.8.1 : 271 tests, installation propre et 2 artefacts vérifiés.

## [1.0.51] - 2026-08-13

### Ajouté

* Composition d'Ohana-Agent 1.13.0 et Ohana-Vision 1.12.0 pour sauvegarder
  logiquement INFRA-01 vers iCloud, sans staging persistant sur sa microSD.
* Profil `infra-01` déclarant dnsmasq, Chrony et l'utilitaire `age` pour un
  provisionnement reproductible par Ohana-Installer 1.8.0.
* Contrat de restauration associant le manifeste public au descripteur inclus
  dans l'archive chiffrée.

### Sécurité

* Le DHCP reste inactif après installation ou restauration jusqu'à une
  activation explicite confirmant l'arrêt de l'ancien serveur DHCP.
* La rotation iCloud est désactivée par défaut et n'opère qu'après validation
  complète d'une nouvelle sauvegarde.

### Validation

* Agent 1.13.0 : 1278 tests réussis, 1 ignoré et Ruff validé.
* Vision 1.12.0 : 852 tests, Ruff et syntaxe JavaScript validés.
* Installer 1.8.0 : 269 tests, Ruff et contrats de manifeste validés.

## [1.0.50] - 2026-08-11

### Corrigé

* Référencement d'Ohana-Vision 1.11.8, qui actualise en place les états de
  santé et de présence sans reconstruire la topologie ni rejouer ses animations.
* Les libellés, indicateurs, liaisons et attributs d'accessibilité de la carte
  restent synchronisés avec les observations reçues en temps réel.
* Une action Home Assistant absente pour ZWAVE-01 reste vide après application.
  La planification NVM native de Z-Wave JS UI devient le parcours recommandé.

### Validation

* Vision 1.11.8 : 850 tests réussis, Ruff, syntaxe JavaScript, paquet et
  installation isolée validés.
* Manifeste et catalogue validés avec le parseur Ohana-Installer.

## [1.0.49] - 2026-08-11

### Corrigé

* Référencement d'Ohana-Agent 1.12.7, qui récupère la taille exacte de
  `backup/info` lorsque Home Assistant diffuse une sauvegarde sans
  `Content-Length`.
* Le streaming reste borné et refuse toujours un téléchargement dont la taille
  est absente à la fois des métadonnées HAOS et de la réponse HTTP.
* La protection de la carte microSD d'INFRA-01 et la validation distante avant
  rotation restent inchangées.

### Validation

* Agent : 1274 tests réussis, 1 ignoré, Ruff, paquet et installation isolée.
* Manifeste et catalogue validés avec le parseur Ohana-Installer.

## [1.0.48] - 2026-08-11

### Ajouté

* La prochaine composition Agent/Vision permet de déclencher une sauvegarde
  HAOS immédiate depuis la fiche de l'équipement, avec une correspondance
  stricte entre l'identifiant de l'équipement et celui de la cible du plugin.

### Corrigé

* Vision accorde un délai dédié au démarrage à froid de la connexion iCloud et
  du test de sauvegarde, sans modifier les autres délais d'administration.

### Validation

* Agent 1.12.6 : 1272 tests réussis, 1 ignoré et Ruff validé.
* Vision 1.11.7 : 848 tests réussis, Ruff et syntaxe JavaScript validés.

## [1.0.47] - 2026-08-11

### Corrigé

* Référencement d'Ohana-Vision 1.11.6 : les champs Apple masqués ne
  bloquent plus silencieusement l'application de la configuration HAOS.
* Les identifiants Apple et le code 2FA sont exigés uniquement pendant la
  connexion ou le renouvellement iCloud.
* Le test signale les modifications non appliquées au lieu d'utiliser sans
  avertissement l'ancienne configuration enregistrée par Agent.

### Validation

* Vision : 846 tests réussis, Ruff, format, syntaxe JavaScript, import isolé
  du wheel et artefacts distants validés par SHA-256.
* Concordance du manifeste et du catalogue Platform 1.0.47 validée avec le
  parseur Ohana-Installer.

## [1.0.46] - 2026-08-11

### Amélioré

* Référencement d'Ohana-Vision 1.11.5, qui nomme explicitement la clé de
  chiffrement des sauvegardes et indique son emplacement dans Home Assistant.
* Les valeurs HAOS non encore appliquées restent préservées pendant la
  connexion iCloud et la validation 2FA.
* Le formulaire de connexion Apple est replié après configuration et précise
  que les identifiants ne sont pas conservés.

### Validation

* Vision : 846 tests réussis, Ruff, format, syntaxe JavaScript et artefacts
  distants validés par SHA-256.
* Concordance du manifeste et du catalogue Platform 1.0.46 validée avec le
  parseur Ohana-Installer.

## [1.0.45] - 2026-08-11

### Modifié

* Vision recueille désormais directement les jetons HAOS et mots de passe de
  chiffrement dans des champs masqués, sans exposer leur valeur après
  enregistrement.
* La connexion iCloud et son renouvellement 2FA sont pilotés depuis Vision ;
  Installer fournit automatiquement la version vérifiée de rclone.
* Agent s'appuie sur les API publiques de sauvegarde Home Assistant et conserve
  `backup.env` uniquement pour la migration des installations existantes.

## [1.0.44] - 2026-08-11

### Ajouté

* Référencement d'Ohana-Agent 1.12.4, qui chiffre et transmet directement les
  sauvegardes HAOS vers iCloud sans écrire les archives sur la carte microSD
  d'INFRA-01.
* Référencement d'Ohana-Vision 1.11.3, qui administre l'activation, les adresses
  et les heures quotidiennes de HA-01, LINKY-01 et ZWAVE-01.
* Le manifeste installe `backup.example.yaml`, transmet `--backup-config` à
  Agent et conserve la configuration désactivée jusqu'à sa préparation par
  l'opérateur.
* Guide transversal de préparation de rclone, des secrets, de l'export NVM et
  de la validation progressive des restaurations.

### Sécurité

* Les secrets restent dans `/etc/ohana-agent/backup.env`, lisible par Agent et
  jamais renvoyé à Vision.
* Une sauvegarde Ohana reste disponible sur chaque HAOS ; la précédente n'est
  supprimée qu'après validation distante de l'archive et du SHA-256.
* Le diagnostic Vision est en lecture seule et les fichiers temporaires rclone
  sont refusés hors `tmpfs` par défaut.

### Validation

* Agent : 1269 tests réussis, 1 test ignoré, Ruff et format validés.
* Vision : 846 tests réussis, Ruff, format et syntaxe JavaScript validés.
* Concordance du manifeste et du catalogue Platform 1.0.44 validée avec le
  parseur Ohana-Installer.

## [1.0.43] - 2026-08-10

### Amélioré

* Référencement d'Ohana-Vision 1.11.2, qui transforme la page
  **Supervision / Hôte** en cockpit de santé avec de grands pictogrammes sain,
  dégradé et critique, des jauges de ressources et un diagnostic synthétique.
* La composition recommandée conserve Ohana-Agent 1.12.3 et adopte
  Ohana-Vision 1.11.2.

### Validation

* Vision : 845 tests réussis, Ruff et format validés, installation isolée du
  wheel 1.11.2 et présence des trois pictogrammes contrôlée dans le paquet.
* Rendu Vision contrôlé aux largeurs 1920, 1024 et 600 pixels sans erreur
  JavaScript.
* Concordance du manifeste et du catalogue Platform 1.0.43 validée avec le
  parseur Ohana-Installer.

## [1.0.42] - 2026-08-10

### Amélioré

* Référencement d'Ohana-Agent 1.12.3, qui partage la santé de l'hôte avec
  Vision, affiche les uptimes sous forme lisible et calcule l'état global ainsi
  que les incidents critiques au niveau des services logiques redondants.
* Référencement d'Ohana-Vision 1.11.1, qui ajoute la page
  **Supervision / Hôte** et le groupe de disponibilité dans l'éditeur de
  services.
* Les anciennes configurations possédant plusieurs DNS activés sont reconnues
  automatiquement comme un groupe redondant.

### Validation

* Agent : 1247 tests réussis, 1 test ignoré, installation propre et quinze
  assets vérifiés avec leurs empreintes GitHub.
* Vision : 842 tests réussis, installation du wheel 1.11.1 et quatre assets
  vérifiés avec leurs empreintes GitHub.
* Concordance du manifeste et du catalogue Platform 1.0.42 validée avec le
  parseur Ohana-Installer.

## [1.0.41] - 2026-08-10

### Corrigé

* Référencement d'Ohana-Agent 1.12.2, qui corrige les modèles MQTT Discovery
  des métriques hôte optionnelles.
* Le helper DHCP privilégié ne dépend plus du chargement de Pydantic lorsqu'il
  est déclenché pendant le remplacement de l'environnement Agent.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.41 validée avec le
  parseur Ohana-Installer.
* Les quinze artefacts Agent 1.12.2 et leurs empreintes GitHub ont été
  contrôlés avant publication de Platform.

## [1.0.40] - 2026-08-10

### Amélioré

* Référencement d'Ohana-Agent 1.12.1, qui publie la santé de la machine hôte
  dans Home Assistant et agrège les instances redondantes en services
  logiques.
* La perte d'une seule instance DNS produit désormais un service dégradé tant
  qu'une autre instance du groupe reste saine, sans masquer les alertes
  techniques individuelles.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.40 validée avec le
  parseur Ohana-Installer.
* Les fichiers de configuration attendus par le manifeste sont inclus dans la
  release Agent 1.12.1 et couverts par `SHA256SUMS`.

## [1.0.39] - 2026-08-10

### Ajouté

* Référencement d'Ohana-Agent 1.12.0, qui garantit sur disque les observations
  en attente et les rejoue de manière ordonnée et idempotente.
* Référencement d'Ohana-Vision 1.11.0, qui persiste les observations et ajoute
  le Centre d'incidents avec acquittement, silence temporaire et résolution.

### Déploiement

* Ohana-Installer 1.7.1 crée les répertoires d'état systemd nécessaires sous
  `/var/lib/ohana-agent` et `/var/lib/ohana-vision`.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.39.
* Tags, assets et sommes SHA-256 d'Agent 1.12.0, Vision 1.11.0 et Installer
  1.7.1 vérifiés après publication.

## [1.0.38] - 2026-08-10

### Amélioré

* Référencement d'Ohana-Agent 1.11.11, qui contextualise les alertes Home
  Assistant avec les équipements, services et capacités affectés, et retire
  l'ancienne entité « Dernière évaluation » devenue redondante.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.38.
* Assets et sommes SHA-256 d'Agent 1.11.11 vérifiés après publication.

## [1.0.37] - 2026-08-07

### Composition

- Ohana-Agent 1.11.9 → 1.11.10 : Synthèse Home Assistant stable.

## [1.0.36] - 2026-08-05

### Corrigé

* Référencement d'Ohana-Agent 1.11.9. Une réponse ICMP Windows n’est désormais valide que si elle contient un TTL.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.36.

## [1.0.35] - 2026-08-04

### Corrigé

* Référencement d'Ohana-Vision 1.10.9, qui supprime les troncs radio
  synthétiques : chaque chemin Wi-Fi ou Z-Wave affiché correspond désormais à
  une liaison déclarée dans la topologie.

### Validation

* Validation visuelle de 18 liaisons radio déclarées et rendues sans segment
  synthétique.
* Concordance du manifeste et du catalogue Platform 1.0.35.

## [1.0.34] - 2026-08-04

### Corrigé

* Référencement d'Ohana-Vision 1.10.8, qui corrige le routage des liaisons
  Wi-Fi et Z-Wave : troncs pointillés, indicateurs radio lisibles et absence de
  troncs intermédiaires pour une ou deux branches.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.34.
* Assets et sommes SHA-256 de Vision 1.10.8 vérifiés après publication.

## [1.0.33] - 2026-08-04

### Ajouté

* Référencement d'Ohana-Agent 1.11.8, qui publie les nœuds découverts avec le
  type dédié `zwave_module`.
* Référencement d'Ohana-Vision 1.10.7, qui ajoute « Module Z-Wave », une icône
  inspirée de la marque et harmonise les cartes compactes et leurs liaisons.
* Les équipements Z-Wave découverts contribuent désormais aux indicateurs de
  supervision, le bandeau est réduit à quatre KPI complémentaires et les
  liaisons Wi-Fi utilisent les mêmes troncs radio que Z-Wave.

### Validation

* Validation visuelle du bandeau à quatre KPI et des cartes radio compactes.
* Suites complètes Agent (`1220 passed, 1 skipped`), Vision (`813 passed`) et
  Installer (`247 passed`), Ruff, manifeste, catalogue, assets et sommes
  SHA-256 vérifiés avant publication.

## [1.0.32] - 2026-08-04

### Ajouté

* Référencement d'Ohana-Vision 1.10.6, qui indique les équipements Z-Wave
  découverts restant à positionner et prépare leur placement uniquement sur
  action explicite dans la page Architecture.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.32.
* Simulation des 19 équipements d’INFRA-01 et validation du brouillon par le
  modèle strict d’Ohana-Agent.
* Assets Vision complets et sommes SHA-256 vérifiées après publication.

## [1.0.31] - 2026-08-04

### Corrigé

* Référencement d'Ohana-Vision 1.10.5, qui restaure le rendu de la topologie
  lorsque plusieurs liaisons partagent le même équipement, notamment la
  passerelle Z-Wave.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.31.
* Assets Vision complets et sommes SHA-256 vérifiées après publication.

## [1.0.30] - 2026-08-04

### Ajouté

* Référencement d'Ohana-Agent 1.11.7, qui découvre automatiquement les nœuds
  Z-Wave JS et publie leur état vivant sans reproduire le maillage radio.
* Référencement d'Ohana-Vision 1.10.4, qui affiche les équipements radio sous
  forme compacte et permet de replier indépendamment les groupes Wi-Fi et
  Z-Wave.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.30.
* Assets Agent et Vision complets et sommes SHA-256 vérifiées après publication.

## [1.0.29] - 2026-08-04

### Corrigé

* Référencement d'Ohana-Agent 1.11.6, qui publie les suspensions planifiées de
  télémétrie Home Assistant avec le même identifiant de capacité que les
  observations exécutées.
* Référencement d'Ohana-Vision 1.10.3, qui resynchronise immédiatement la carte
  avec les observations et reconstruit les timelines bornées par plage horaire.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.29.
* Assets Agent et Vision complets et sommes SHA-256 vérifiées après publication.

## [1.0.28] - 2026-08-02

### Corrigé

* Référencement d'Ohana-Vision 1.10.2, qui aligne la santé et les capacités
  de la carte des services sur la timeline utilisée par la fiche équipement.
* Les services dont l'observation est absente des 100 dernières observations
  globales conservent leur dernier état connu dans les deux vues.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.28.
* Nom du wheel aligné sur l'artefact Vision 1.10.2.

## [1.0.27] - 2026-08-01

### Corrigé

* Référencement d’Ohana-Agent 1.11.5, qui conserve le routage `device` des
  observations suspendues lorsque le plugin réseau n’est pas exécuté.
* La surveillance hors plage de `SUN-01` ne peut plus être interprétée comme
  une mise à jour d’un service d’infrastructure inconnu.

### Modifié

* Platform 1.0.26 est retirée du catalogue sélectionnable car son correctif
  partiel révélait encore un second crash dans le même chemin de suspension.

### Validation

* Reproduction du défaut observé en production après le déploiement 1.0.26.
* Concordance du manifeste et du catalogue Platform 1.0.27.
* Nom du wheel aligné sur l’artefact Agent 1.11.5.

## [1.0.26] - 2026-08-01

### Corrigé

* Référencement d’Ohana-Agent 1.11.4, qui exporte les suspensions planifiées
  sans interrompre le processus Agent ni son API d’administration.
* Suppression de la boucle de redémarrage déclenchée hors de la plage horaire
  d’un équipement surveillé.

### Modifié

* Les suspensions planifiées sont projetées vers l’état neutre `unknown` et
  conservent leurs métadonnées explicatives.
* Platform 1.0.25 reste disponible avec le statut `supported`.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.26.
* Nom du wheel aligné sur l’artefact Agent 1.11.4.

## [1.0.25] - 2026-08-01

### Corrigé

* Référencement d’Ohana-Agent 1.11.3, qui conserve la connexion MQTT Home
  Assistant lors des seules mises à jour d’infrastructure.
* Suppression des faux passages simultanés à `Indisponible` provoqués par les
  publications transitoires `offline`.

### Modifié

* Le résumé de santé MQTT est retenu pour restaurer immédiatement les entités
  Home Assistant après une reconnexion.
* Platform 1.0.24 reste disponible avec le statut `supported`.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.25.
* Nom du wheel aligné sur l’artefact Agent 1.11.3.

## [1.0.24] - 2026-07-31

### Corrigé

* Référencement d’Ohana-Agent 1.11.2, qui résout les noms d’hôte fournis comme
  serveurs DNS explicites avant de les transmettre à `dnspython`.

### Modifié

* La composition recommandée devient Ohana-Agent 1.11.2 et Ohana-Vision 1.10.1.
* Ohana-Vision distingue désormais le type Ethernet de sa capacité et anime les
  liaisons selon leur débit déclaré ou négocié, sans estimation de saturation.
* Platform 1.0.23 reste disponible avec le statut `supported`.

### Validation

* Concordance du manifeste et du catalogue Platform 1.0.24.
* Noms des wheels alignés sur les artefacts Agent 1.11.2 et Vision 1.10.1.

## [1.0.23] - 2026-07-31

### Corrigé

* Référencement d’Ohana-Agent 1.11.1, qui supprime les anciens baux dnsmasq
  incompatibles avec une nouvelle réservation DHCP.
* Lecture correcte des listes DNS NetworkManager et déploiement du helper DHCP
  privilégié restreint.

### Modifié

* La composition recommandée devient Ohana-Agent 1.11.1, Ohana-Vision 1.10.0
  et Ohana-Installer 1.6.1.
* Platform 1.0.22 reste disponible avec le statut `supported`.
* Le catalogue ne propose plus les versions Platform sans release GitHub
  téléchargeable (`1.0.15` et `1.0.19` à `1.0.21`).

### Validation

* Concordance du manifeste et du catalogue avec les copies embarquées dans
  Ohana-Installer 1.6.1.

## [1.0.22] - 2026-07-30

### Ajouté

* Catalogue `release-catalog.yaml` des couples Agent/Vision installables.
* Statuts `recommended`, `supported` et `legacy` pour les compositions publiées.
* Sélection par version Platform ou par couple Agent/Vision dans
  Ohana-Installer 1.5.0.

### Modifié

* La composition recommandée reste Ohana-Agent 1.11.0 et Ohana-Vision 1.10.0.
* Les releases Platform historiques deviennent sélectionnables sans nouvelle
  version de l’Installer.

### Validation

* Concordance stricte entre le catalogue, le manifeste 1.0.22 et les copies
  embarquées dans Ohana-Installer.

## [1.0.21] - 2026-07-30

### Ajouté

* Administration réseau sécurisée d’INFRA-01 : lecture NetworkManager,
  modification avec sauvegarde, confirmation et retour automatique.
* Provisionnement IPv4 initial par Ohana-Installer.
* Page Réseau Agent dans Ohana-Vision.

### Modifié

* Référencement d’Ohana-Agent 1.11.0, Ohana-Vision 1.10.0 et
  Ohana-Installer 1.0.13.

## [1.0.20] - 2026-07-30

### Ajouté

* Architecture Téléinformation directe : `teleinfo2mqtt` publie une trame HTTP
  vers Ohana-Agent en parallèle de son flux MQTT vers Home Assistant.
* Plages horaires de surveillance portées par les équipements et état
  `suspended` neutre pour la santé globale.
* Référence du fork `hassio-addons` Ohana permettant une installation propre de
  l’add-on modifié dans Home Assistant.

### Modifié

* Référencement d’Ohana-Agent 1.10.0, Ohana-Vision 1.9.0 et
  Ohana-Installer 1.0.12.

## [1.0.19] - 2026-07-30

### Changed

* Référencement d’Ohana-Agent 1.9.0, Ohana-Vision 1.8.0 et Ohana-Installer 1.0.11.
* Télémétrie Home Assistant générique, noms DNS et ports conditionnels.

## [1.0.18] - 2026-07-29

### Changed

* Alignement sur Ohana-Agent 1.8.1, Ohana-Vision 1.7.1 et
  Ohana-Installer 1.0.10.
* Vision valide désormais les noms DNS des réservations DHCP avant leur envoi
  à Agent et explique que les espaces et caractères `_` doivent être remplacés
  par des tirets.

## [1.0.17] - 2026-07-29

### Changed

* Alignement sur Ohana-Agent 1.8.1, Ohana-Vision 1.7.0 et
  Ohana-Installer 1.0.9.
* La composition Téléinformation applique désormais une fraîcheur contextuelle :
  `NTARF` et les index Tempo inactifs ne provoquent plus de fausse alerte.
* `SINSTS` et l’index désigné par le tarif courant restent les données
  effectivement surveillées.

## [1.0.16] - 2026-07-29

### Added

* Ajout du plugin Téléinformation Linky dans la composition officielle.
* Déploiement de `teleinformation.example.yaml` vers
  `/etc/ohana-agent/plugins/teleinformation.yaml`.
* Ajout de l’argument systemd `--teleinformation-config`.

### Changed

* Alignement sur Ohana-Agent 1.8.0, Ohana-Vision 1.7.0 et
  Ohana-Installer 1.0.8.
* Documentation commune complétée pour `SINSTS`, `NTARF` et les six index
  Tempo `EASF01` à `EASF06`.

## [1.0.15] - 2026-07-29

### Changed

* Alignement de la plateforme sur Ohana-Agent 1.7.5 et Ohana-Vision 1.6.3.
* Correction du routage des tâches périodiques Shelly Telemetry : le plugin
  technique `shelly_telemetry` publie de nouveau la capacité
  `shelly.telemetry.freshness` vers Vision.
* Alignement documentaire sur Ohana-Installer 1.0.7.

## [1.0.14] - 2026-07-29

### Changed

* Alignement de la plateforme sur Ohana-Agent 1.7.4 et Ohana-Vision 1.6.3.
* Correction de la replanification Shelly Telemetry et amélioration de la
  fluidité de l'interface Vision.

## [1.0.13] - 2026-07-28

### Changed

* Alignement de la plateforme sur Ohana-Agent 1.7.3 et Ohana-Vision 1.6.2.

## [1.0.12] - 2026-07-28

### Changed

* Alignement de la plateforme sur Ohana-Agent 1.7.2 et Ohana-Vision 1.6.1.

## [1.0.11] - 2026-07-28

### Changed

* Alignement de la plateforme sur Ohana-Agent 1.7.1 et Ohana-Vision 1.6.0.

## [1.0.10] - 2026-07-27

### Changed

* Alignement de la plateforme sur Ohana-Agent 1.5.1 et Ohana-Vision 1.4.4.

## [1.0.9] - 2026-07-27

### Changed

* Alignement de la plateforme sur Ohana-Vision 1.4.3.

## [1.0.8] - 2026-07-27

### Changed

* Alignement de la plateforme sur Ohana-Vision 1.4.1.

## [1.0.7] - 2026-07-27

### Changed

* Alignement de la plateforme sur Ohana-Agent 1.5.0 et Ohana-Vision 1.4.0.

## [1.0.6] - 2026-07-27

### Changed

* Alignement de la plateforme sur Ohana-Agent 1.3.0 et Ohana-Vision 1.3.0.

## [1.0.5] - 2026-07-27

### Changed

* Alignement de la plateforme sur Ohana-Agent 1.2.1 et
  Ohana-Vision 1.2.1.
* Suppression cohérente d’un équipement.
* Configuration de l’architecture.
* Carte Infrastructure.

## [1.0.4] - 2026-07-25

### Changed

* Alignement de la plateforme sur Ohana-Agent 1.2.1 et
  Ohana-Vision 1.2.0.
* Découverte automatique de tous les services DNS déclarés dans
  l'infrastructure.
* Prise en compte dynamique de l'ajout, de la modification, de la
  désactivation et de la suppression d'un service DNS sans redémarrage
  d'Ohana-Agent.
* Association des observations DNS à l'identifiant exact de chaque service.

## [1.0.3] - 2026-07-24

### Added

* Administration graphique du DHCP et de l'architecture via le contrat local
  authentifié entre Vision et Agent.
* Cartographie sur grille, glisser-déposer des équipements, association des
  services et édition complète des liaisons.

### Changed

* Alignement de la plateforme sur Ohana-Agent 1.2.0 et Ohana-Vision 1.2.0.
* Préparation systemd de l'administration et du rechargement sécurisé de
  dnsmasq par Ohana-Installer 1.0.1.

## [1.0.2] - 2026-07-24

### Changed

* Alignement de la plateforme sur Ohana-Vision 1.1.2.
* Distribution du correctif des ressources graphiques et de l'accès à
  l'interface web depuis l'URL racine.

## [1.0.1] - 2026-07-24

### Changed

* Alignement de la plateforme 1.0.1 sur Ohana-Agent 1.1.1 et
  Ohana-Vision 1.1.1.
* Passage du runtime commun minimal à Python 3.13.
* Séparation des comptes systemd `ohana-agent` et `ohana-vision`.
* Correction des guides, des liens et de la matrice de compatibilité.

### Added

* Initialisation du dépôt Ohana-Platform.
* Création de la structure documentaire.
* Ajout du guide d’installation de la plateforme.
* Référencement d’Ohana-Agent et d’Ohana-Vision comme composants indépendants.

## [1.0.0] - 2026-07-23

### Composition

- Ohanna-Agent 1.1.0 et Ohanna-Vision 1.1.0 : première composition 1.0.

### Autres changements

- Documentation d'architecture (ADR 0000 à 0003), design system, catalogue
  d'icônes, guides d'installation et de déploiement.
- Diagrammes d'architecture, de déploiement et de flux sous `diagrams/`.

## [0.1.0] - 2026-07-15

### Added

* Création du dépôt d’orchestration et de documentation de la plateforme.
* Définition du périmètre d’Ohana-Platform.
* Ajout des documents initiaux :

  * `README.md` ;
  * `ROADMAP.md` ;
  * `CHANGELOG.md` ;
  * `docs/Architecture.md` ;
  * `docs/Installer-Ohana-Platform.md` ;
  * `docs/Operations.md` ;
  * `docs/Troubleshooting.md`.
