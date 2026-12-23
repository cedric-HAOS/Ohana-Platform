# Ohana Sandbox

Bac à sable d'intégration permettant de valider les comportements
de l'écosystème Ohana directement depuis les checkouts locaux.

Aucune release n'est nécessaire.

Aucun accès à l'infrastructure de production n'est effectué par les
scénarios sauf mention explicite contraire.

## Principe

Le Sandbox utilise directement :

- `../Ohana-Agent/src`
- `../Ohana-Katsuyu` pour `run --exercise-logs`
- et les autres composants nécessaires.

Les bases SQLite et autres données de scénario sont créées dans un
répertoire temporaire supprimé après chaque exécution.

## Pré-requis

Utiliser un environnement Python disposant déjà des dépendances
d'Ohana-Agent.

Par exemple, activer le même environnement virtuel que celui utilisé
pour lancer les tests d'Ohana-Agent.

Sous Linux, sans `run.ps1` : installer dans un même environnement Python 3.13
`Ohana-Agent[development]`, `Ohana-Vision[dev]`, `Ohana-Katsuyu` et `playwright`
(avec Chromium), avec `--constraint` et la liste donnée par
`python scripts/python_constraints.py show`, puis lancer `python -X utf8 sandbox/runner.py run all`. Les
checkouts d'Agent, Vision, Katsuyu, Installer et Shizune doivent être voisins de
celui de Platform. C'est ce que fait le workflow
[`ecosystem.yml`](../.github/workflows/ecosystem.yml) à chaque push
([Versions et releases](../docs/Guides/Versions-et-releases.md)), sauf sur les
commits `release:` d'Agent, Vision, Katsuyu et Shizune : la release Platform qui
suit contrôle l'ensemble. En CI, un scénario en échec est rejoué une fois et
n'est retenu que s'il échoue de nouveau.

## Lister les scénarios

```powershell
python .\sandbox\runner.py list
```

## Exécuter les validations locales

Le cycle de travail est : développement sur les checkouts locaux → validation
Sandbox → release → déploiement → vérification du comportement réel.
La publication n'est pas un prérequis à l'exercice des journaux.

```powershell
# Agent + analyseur Katsuyu + traitement Tsunade locaux
.\sandbox\run.ps1 run --exercise-logs

# Scénarios existants et exercice des journaux
.\sandbox\run.ps1 run all --exercise-logs

# Reproduction à partir d'un journal UTF-8 (source ha-01, fenêtre de 24 h)
.\sandbox\run.ps1 run --exercise-logs --logs-file C:\Temp\ha.log --window-end "2026-09-21T12:00:00+02:00"
```

Sans fichier, trois entrées sont exercées : journal sain, anomalie répétée et
collecte tronquée. Le véritable `LogsHealthCheckHandler` de Katsuyu traite une
source locale inline, puis le résultat retourne dans la file Agent et Tsunade.
Le parcours vérifie la projection de données destinée à Vision, les doublons,
la reprise SQLite et l'absence de nouveau contrôle. Les bases sont temporaires.
Le lanceur installe les dépendances Katsuyu dans le venv Sandbox ; `--katsuyu`
permet de sélectionner un autre checkout. Pour une invocation Python directe,
installer au préalable les dépendances des deux dépôts dans cet environnement.

Un fichier est analysé dans une fenêtre de 24 heures se terminant maintenant,
ou à `--window-end` pour un journal historique (fuseau obligatoire). La collecte
est bornée aux 4096 derniers octets. Le résumé affiche le nombre de lignes et
d'anomalies, sans afficher le contenu du journal. PASS indique le bon traitement
du cycle, y compris si Katsuyu trouve des anomalies.

Ce parcours n'exécute pas encore la boucle réseau du worker, un modèle IA ou le
rendu navigateur Vision. Il constitue un socle d'intégration avant release,
à étendre pour couvrir ces composants. Il ne contacte pas INFRA-01.
`post-deploy agent VERSION --exercise-logs` reste le parcours distinct de recette
réelle après déploiement, avec déclenchement d'un travail sur l'infrastructure.

Depuis la racine d'Ohana-Platform :

```powershell
.\sandbox\run.ps1 run all
.\sandbox\run.ps1 run teleinformation-supervisor-cycle
.\sandbox\run.ps1 run followup-restart
.\sandbox\run.ps1 run local-diagnosis-worker-unavailable
.\sandbox\run.ps1 run followup-evidence-cycle
```

Le lanceur initialise `sandbox/.venv` si nécessaire, y installe les
[versions figées](../docs/Guides/Versions-et-releases.md) pour INFRA-01 et active le mode UTF-8
de Python pour afficher les résultats dans les terminaux Windows.
Avec un environnement déjà prêt :

```powershell
python -X utf8 .\sandbox\runner.py run all
```

`teleinformation-supervisor-cycle` exerce le cycle Téléinformation `direct_http`
avec des observations et une inspection Supervisor simulées sur LINKY-01. Ses
27 vérifications couvrent l'add-on `teleinfo2mqtt` arrêté : diagnostic `CONFIRMED`
par Supervisor, décision déterministe `investigate` et aucun appel IA.
La preuve Supervisor doit être persistée dans le dossier avant le diagnostic.
Trois observations dont seul l'âge des trames augmente conservent le même diagnostic.
La reprise SQLite conserve intégralement le dossier. Un changement du seuil de
fraîcheur invalide l'analyse ; une réévaluation explicite la confirme à nouveau.
Une observation saine résout le même incident, y compris après une seconde
reprise, sans job IA ni collecte complémentaire. Aucune sonde réelle ni aucun
arrêt/redémarrage d'add-on n'est effectué. Ce scénario ne remplace pas la
requalification de la panne contrôlée sur Konoha après déploiement.

`log-window-extension` : un suivi de journaux terminé (« Investigation terminée — suite à
préciser ») est étendu une seule fois aux 24 heures précédentes par le bouton de Vision,
cliqué dans Chromium sur le vrai serveur Vision et le vrai écouteur HTTP de l'Agent. Le vrai
`LogsInvestigateHandler` de Katsuyu filtre un journal de laboratoire par la fenêtre reçue
(lignes de 90 min, 3 h et 23 h retenues, 25 h écartée) ; motif et volume maximal restent ceux
de la première collecte ; l'autorisation est tracée « vision » ; aucune seconde extension
n'est acceptée ni proposée ; l'état survit à une reprise SQLite. `run --full-stack` rejoue le
même parcours avec le worker HTTPS réel et le modèle réel (deux collectes, deux réévaluations).

`manual-resolution` (Phase 3) déclare une action manuelle sur un incident
dnsmasq. Il vérifie que Shikamaru confirme le retour sain et que Tsunade
demande avant de conserver la piste, en signalant que la proximité dans le
temps ne prouve pas la cause. La piste « sudo systemctl restart … » ne doit
jamais devenir une réparation exécutable ni être comptée. Une action non
suivie d'un retour sain n'est pas confirmée.

`preventive-trends` (Phase 4) envoie une semaine de santé d'INFRA-01 par le
vrai mapper et l'événement `HostHealthObserved`, et des coupures réseau par le
vrai magasin d'incidents. Semaine normale (hausse lente, saut unique au-dessus
de 70 %) : « Konoha est stable » et « Aucune intervention nécessaire ». Semaine
dérivante : disque, redémarrages et interruptions réseau signalés, même
verdict après redémarrage de l'Agent, aucune ligne d'incident, de réparation
ou de demande créée. L'Agent n'a pas de file Katsuyu.

`preventive-backfill` (Phase 4) démarre avec deux jours mesurés par l'Agent
(« Historique insuffisant ») et Katsuyu absent : un seul travail de
rattrapage attend, les contrôles répondent. Le vrai gestionnaire Katsuyu lit
ensuite le registre et les statistiques horaires d'un Home Assistant
simulé via le descripteur de l'Agent ; cinq jours sont reconstruits, les
jours mesurés par l'Agent sont gardés, la croissance du disque est signalée
sans incident ni réparation, et aucune nouvelle demande ne suit.

`agent-component-stale` (Phase 5) déclare les vitaux réels de l'Agent et fait
taire la boucle d'administration au-delà de sa borne. Un incident
`host.health` (`agent_components_stale`) doit s'ouvrir, confirmé par la sonde
`agent.vitals` sans IA, puis se résoudre seul quand la boucle bat de nouveau,
avec une seule expertise. Seules les réponses systemctl sont simulées ; un
Agent entièrement figé n'est pas couvert (il relève de Vision).

`vision-startup-recovery` (Phase 5, lot 2) démarre le vrai `ProductionAgent`
sans serveur Vision, puis démarre Vision/uvicorn en HTTP local. Il vérifie
le planificateur actif, l'incident confirmé par `vision.status` sans IA,
une seule notification critique, la conservation SQLite puis la livraison
effective de toutes les observations de panne dans la base Vision et la
résolution au retour. Les métriques de l'hôte et le transport APNs sont
simulés ; les intervalles sont raccourcis. Les vitaux de Vision doivent
indiquer une ingestion récente à l'heure de Paris. Agent 1.39.0 ne possède
pas la sonde ; Vision 1.30.0 ne possède pas l'endpoint et échoue au scénario.

```powershell
.\sandbox\run.ps1 run vision-startup-recovery
```

`agent-silent` (Phase 5, lot 3) utilise Vision HTTP, SQLite et Chromium sans
API Agent configurée. Il avance uniquement l'horloge monotone de Vision
pour simuler cinq minutes sans ingestion. Le vrai polling du navigateur
doit afficher « Agent silencieux » sur une page déjà ouverte, sans nouveau
message WebSocket, et invalider l'ancienne santé de l'hôte. Il vérifie aussi
le retour d'activité sur rejeu, le bandeau sur mobile, et l'état inconnu
si la lecture de Vision échoue. Captures et rapport dans `sandbox/runs/`.

```powershell
.\sandbox\run.ps1 run agent-silent
```

`katsuyu-wake-cycle` (Phase 6, lot 1) fait tourner l'Agent HTTP et un vrai
worker Katsuyu, avec l'envoi Wake-on-LAN, l'arrêt Windows et les sessions
injectés et l'horloge de l'Agent pilotée. Il vérifie un cycle complet (réveil
pour deux travaux, connexion, exécution, arrêt) journalisé avec sa raison, un
cycle où une session ouverte empêche l'arrêt (le PC reste disponible), la
réutilisation d'un worker disponible sans nouveau réveil et la vraie requête
de sessions Windows. Le vrai `WakeOnLanSender` émet de vrais paquets magiques
vérifiés sur une socket UDP locale. Agent 1.42.0 (sans journal) échoue.

```powershell
.\sandbox\run.ps1 run katsuyu-wake-cycle
```

`katsuyu-power-plug` (Phase 6, prise connectée) démarre l'Agent HTTP, un vrai
worker Katsuyu, le vrai client de prise et le vrai émetteur Wake-on-LAN face à
un Home Assistant simulé en HTTP (état de la prise, consommation, jeton). Il
vérifie que la prise est allumée avant le réveil et que les paquets partent
15 s plus tard, qu'elle reste allumée tant que le PC consomme, qu'elle est
coupée une seule fois après l'arrêt, qu'un veto de session la garde allumée,
qu'une prise injoignable ne retarde pas le réveil et qu'un réveil abandonné ne
touche pas une prise qu'Ohana n'a pas allumée. Agent 1.57.0 (sans prise) échoue.

```powershell
.\sandbox\run.ps1 run katsuyu-power-plug
```

`shizune-system-update` (Phase 7) ouvre la vraie PWA Shizune dans Chromium, à
la taille d'un iPhone, derrière la vraie passerelle Vision et le vrai listener
compagnon de l'Agent. L'association passe par l'écran de Shizune. Il vérifie la
lecture de l'état des mises à jour d'INFRA-01 sans liste de paquets, « Vérifier
maintenant » sur des listes périmées, « Mettre à jour » seulement après
confirmation (« Annuler » n'écrit rien), l'avancement relu pendant l'opération,
une seconde demande ignorée, le refus quand rien n'attend et le refus de toute
autre action. La lecture apt et `systemctl` sont simulés : aucun assistant root
ne tourne. Captures dans `sandbox/runs/`.

```powershell
.\sandbox\run.ps1 run shizune-system-update
```

`katsuyu-resilience` (Phase 6, lot 3) vérifie qu'un job IA dont le worker
disparaît trois fois échoue explicitement (`worker.interrupted`) et laisse à
Tsunade son repli sans conclusion, puis, avec un vrai worker Katsuyu en HTTP,
qu'un job est repris à la tentative 2 après la mort d'un vrai processus
Katsuyu (tué en plein job), que le traitement déterministe continue
sans runtime IA et qu'un job IA impossible échoue avec sa cause. Agent 1.42.0
(reprises illimitées) échoue.

```powershell
.\sandbox\run.ps1 run katsuyu-resilience
```

`katsuyu-shizune-vitals` (Phase 5, lot 4) démarre les listeners HTTP de
l'Agent (administration/worker et compagnon), la vraie boucle Katsuyu et
l'application Vision avec son pont Shizune. Il vérifie le runtime déclaré
par capacité (modèle IA et `age` absents, puis modèle déposé), le dernier job
réussi daté à Paris, la passerelle Shizune `unused` → `available` →
`failing` et la dernière synchronisation de l'appareil, sans aucun incident.
Agent 1.39.0, Katsuyu 0.9.0 et Vision 1.30.0 échouent chacun au scénario.

```powershell
.\sandbox\run.ps1 run katsuyu-shizune-vitals
```

`ohana-self-supervision` (Phase 5, lot 5) ouvre la vue **Ohana** de Vision
dans Chromium, alimentée par l'Agent HTTP, un vrai worker Katsuyu, un vrai
serveur Vision et un appareil Shizune associé. Il vérifie les quatre cartes,
puis un composant de l'Agent muet, le PC Katsuyu éteint, l'API de l'Agent
arrêtée (les autres cartes restent lisibles), le rendu mobile et l'absence
d'incident. Captures dans `sandbox/runs/`.

```powershell
.\sandbox\run.ps1 run ohana-self-supervision
```

`agent-restart-quiet` (Phase 5, défauts des validations réelles du 29
septembre) rejoue un Vision indisponible avec le vrai client durable (port
fermé puis Vision local) et le rafraîchissement de `ProductionAgent` : un
seul avertissement par panne, une ligne au rétablissement, aucun envoi
déclenché par chaque nouvelle observation. Il vérifie aussi qu'un Agent tout
juste démarré sans trame Linky produit une observation inconnue sans
incident, puis critique après la fenêtre de fraîcheur, et que `host.health`
est daté à l'heure de Paris. L'Agent 1.40.0 échoue.

```powershell
.\sandbox\run.ps1 run agent-restart-quiet
```

`agent-frozen-heartbeat` (durcissement de la Phase 5) fait tourner les vrais
vitaux, la règle de vivacité et le publieur MQTT de l'Agent devant un Home
Assistant simulé qui applique `expire_after` : un Agent sain reste disponible,
Vision en panne ne le rend pas indisponible, une boucle d'administration
figée (processus vivant, aucun message `offline`) le rend indisponible en
moins de 10 minutes, puis disponible au retour.

`preventive-drifts` (durcissement de la Phase 4) rejoue quatre semaines dans
le vrai moniteur préventif : mémoire en hausse signalée, DNS lent chaque
week-end reconnu comme saisonnier, anomalie de journaux croissante dans les
contrôles Katsuyu de la vraie base des travaux, entités Home Assistant
nouvellement indisponibles lues en HTTP par le vrai échantillonneur (un
redémarrage ignoré), corrélation sur un équipement, dérive ignorée 30 jours
et dérive déjà suivie par un incident.

`incident-history` (durcissement de la Phase 3) ouvre la vue « Historique »
de Vision dans Chromium, alimentée par un vrai Agent HTTP et son dépôt
d'incidents : filtres, fiche d'équipement, frise des 30 derniers jours, puis
« Incidents semblables » sur l'incident ouvert (l'arrêt de Vision de J-25
ressemble, le disque plein plus récent non).

`supervisor-log-window` rejoue aussi, depuis le 29 septembre, 60 000 lignes
en 25 heures avec un budget d'octets plus petit que la fenêtre (Katsuyu
0.11.0 échoue).

```powershell
.\sandbox\run.ps1 run agent-frozen-heartbeat
.\sandbox\run.ps1 run preventive-drifts
.\sandbox\run.ps1 run incident-history
```

`known-repair-history` (Phase 3) exécute quatre fois la réparation dnsmasq
connue par les vrais services Agent et SQLite. Il vérifie que chaque exécution
est comptée avec son résultat, y compris un échec d'exécution et après
reprise, qu'une réparation déjà connue ne redemande pas d'enregistrement, et
qu'une réparation désactivée n'est plus proposée ni comptée.

`log-noise-triage` passe deux contrôles quotidiens des quatre sources par le
véritable `LogsHealthCheckHandler`, avec les lignes du 27 septembre. Il
vérifie trois points :

- les lignes INFO de l'Agent, les déploiements, 20 délais et la sauvegarde NVM
  de Z-Wave n'ouvrent pas d'incident ;
- 150 refus Linky en ouvrent un, résolu une fois le DNS corrigé ;
- l'erreur Kasa, acceptée comme connue, résout l'incident HA-01 et ne rouvre
  rien le lendemain.

`log-components` rejoue HA-01 tel que le contrôle du 29 septembre le montrait :
Tapo avec ses tracebacks chaînés (lignes vides), Kasa, trois appareils Shelly du
même modèle et une ligne critique. Il vérifie qu'aucune ligne orpheline n'est
comptée, que les appareils Shelly font une signature, que le contrôle nomme les
composants, qu'un composant accepté couvre ses variantes (sauf la ligne
critique) et qu'un nouveau texte d'erreur le lendemain ne rouvre rien.

`recurring-log-review` passe trois contrôles quotidiens de HA-01 par le véritable
`LogsHealthCheckHandler` de Katsuyu, avec des horodatages sans fuseau en heure de
Paris comme dans Home Assistant. Il vérifie que ces lignes tombent dans la
fenêtre, qu'un contrôle retrouvant les mêmes anomalies (compteur et date
différents, sans référence comparable) ne relance pas d'expertise, et qu'une
aggravation nette en relance une. La réponse IA est simulée. Rejoué contre
Agent 1.31.0 et Katsuyu 0.8.15, il échoue sur les deux défauts corrigés.

`vision-unavailable` rejoue « Ohana-Vision indisponible » par la santé d'hôte :
le vrai moniteur, le rapporteur, le bus d'événements, le gestionnaire Tsunade,
le magasin d'incidents et l'exécuteur d'investigations traitent un
`ohana-vision.service` inactif (seules les réponses `systemctl` sont simulées).
L'incident est confirmé par la sonde `service.status` sans IA, la répétition ne
relance rien et le retour du service le résout.

`vision-delivery-faults` place un relais TCP entre le vrai client HTTP de l'Agent
et une vraie Vision : connexion coupée avant la réponse, observation refusée
(422), puis base verrouillée entre l'enregistrement et l'incident. La file doit
continuer de se vider, l'observation refusée être abandonnée sans bloquer les
suivantes, et le renvoi ouvrir l'incident une seule fois.

`vision-https-access` lance la vraie commande `ohana-vision` avec un certificat émis
par Ohana-Installer (`openssl` est requis). En HTTP, seuls passent l'envoi de l'Agent
et la lecture de l'état par Home Assistant. En HTTPS, il faut le mot de passe ; la
session survit à un redémarrage et se ferme quand le mot de passe change.

`supervised-repair-cycle` rejoue la réparation de référence dnsmasq avec le
véritable exécuteur de l'Agent, dont la demande de redémarrage est écrite dans
un fichier temporaire : proposition automatique après diagnostic confirmé,
report depuis Vision, reprise SQLite, autorisation, vérification Shikamaru et
expérience apprise ; refus depuis Shizune ; échec d'exécution ; vérification
non confirmée dans le délai (réduit à une seconde) ; proposition expirée à la
résolution de l'incident. Aucun service réel n'est redémarré.

Le parcours `--full-stack` clique aussi « Plus tard », « Autoriser depuis
Vision » et « Refuser » dans Vision (Chromium), jusqu'à l'exécuteur dnsmasq de
l'Agent et à la vérification Shikamaru.

`followup-restart` ferme et rouvre les deux bases SQLite puis reconstruit les
services Agent. Il couvre l'expiration pendant l'arrêt et la reprise après un
échec déjà traité : preuves conservées, aucune relance et lectures idempotentes.
Il simule une reconstruction des services, pas un arrêt brutal du processus.

`local-diagnosis-worker-unavailable` conserve une collecte distante en attente,
puis exerce un diagnostic DNS déterministe et son retour sain pendant l'absence
du worker. Les observations et les réponses de sondes sont simulées ; le moteur
Shikamaru et les équipements réels ne sont pas exécutés.

L'horloge accélérée pilote les délais de la file de jobs. Les décisions Agent
utilisent encore l'heure système ; les nouvelles observations du scénario de
diagnostic local sont donc datées à cette même heure, en Europe/Paris.

`followup-evidence-cycle` exerce trois variantes de collecte sans anomalie
reconnue (zéro ligne, 239 lignes, puis collecte tronquée). Il vérifie la
conservation du dossier initial, la fidélité des limites de collecte malgré
un résumé IA contradictoire et l'arrêt après une seule collecte autorisée.
Les résultats reçus en double et la reconstruction des services depuis SQLite
ne créent ni événements supplémentaires ni nouveau travail. Les réponses IA
sont simulées : ce scénario ne mesure pas la qualité d'un modèle réel.

## Dossier d'incident Vision (phase 8)

```powershell
python -X utf8 .\sandbox\runner.py run incident-dossier
```

Ce scénario lance Agent et Vision réels sur des ports locaux, avec Supervisor
simulé et diagnostic IA fourni comme fixture. Aucun accès production ni
inférence IA. Il vérifie les preuves, limites, réparations et le plafond de
1 000 événements ; il mesure le proxy HTTP et la génération HTML, sans mesurer
le DOM. Les rapports sont conservés dans `sandbox/runs/` (ignoré par Git).
