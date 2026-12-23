# Versions, commits et releases

Convention commune à tous les dépôts `cedric-HAOS/Ohana-*`.

## Pourquoi

Depuis août 2026, presque chaque commit des dépôts Ohana est une release :
environ 50 pour Agent et 90 pour Platform. La plupart des messages ne décrivent
pas le changement (`v1.0.114` trois fois de suite, `Release Ohana-Agent 1.29.17`,
`modified: ROADMAP.md …`). Le détail n'existe que dans les CHANGELOG.

Conséquences :

- `git log` et `git blame` ne permettent pas de retrouver pourquoi une ligne a
  changé ;
- chaque correctif d'Agent entraîne une release Platform, puis une mise à jour
  d'Installer ;
- les numéros de version ne distinguent plus un correctif d'une nouvelle
  capacité.

## 1. Messages de commit

Format [Conventional Commits](https://www.conventionalcommits.org/fr/) :

```text
type(portée): résumé à l'impératif

Corps facultatif : pourquoi, et ce qui n'est pas évident dans le diff.
```

| Type | Usage |
| --- | --- |
| `feat` | nouvelle capacité visible (API, écran, plugin, champ de configuration) |
| `fix` | correction d'un comportement incorrect |
| `refactor` | restructuration sans changement de comportement |
| `perf` | amélioration de performance |
| `test` | ajout ou correction de tests uniquement |
| `docs` | documentation, ROADMAP, suivi de phase |
| `ci` / `build` | workflows GitHub, packaging, scripts de build |
| `chore` | maintenance sans effet fonctionnel |
| `release` | commit de release (voir § 3) |
| `revert` | annulation d'un commit |

La portée est facultative et libre, en minuscules : `tsunade`, `jobs`, `web`,
`dhcp`, `installer`, `sandbox`, `phase-1`…

Un changement incompatible (contrat d'API, format de configuration, schéma
SQLite) s'écrit avec un `!` : `feat(api)!: …`, et le corps explique la migration.

Exemples :

```text
fix(tsunade): lancer l'expertise directe sans source de journaux
feat(web): afficher la cible de chaque preuve network.ping
docs(phase-1): consigner la panne contrôlée SHE-04
release: Ohana-Agent 1.30.0
```

Un commit correspond à un seul changement logique. On ne mélange pas un
correctif et un changement de version.

Les workflows CI d'Agent, Vision, Installer et Platform vérifient le format
(voir § 6).

## 2. CHANGELOG : section « Non publié »

Chaque dépôt garde en tête de son `CHANGELOG.md` une section :

```markdown
## Non publié

- …
```

Chaque commit `feat` ou `fix` ajoute sa ligne dans cette section. Au moment de
la release, on la renomme en `## [X.Y.Z] — AAAA-MM-JJ — titre`, puis on recrée
une section vide.

## 3. Quand publier une release

Une release est une version **destinée à être déployée** sur INFRA-01 ou Bubule.
Ce n'est pas un point de sauvegarde du travail.

Règles :

1. Les correctifs s'accumulent sur `main` dans la section « Non publié ».
2. On publie quand le lot est qualifié (tests, Ruff, Sandbox adaptée) **et** que
   son déploiement est prévu.
3. Au plus **une release par composant et par jour**. Seule exception : un
   correctif urgent pour un défaut constaté en production.
4. Le commit de release ne contient que le changement de version et le
   CHANGELOG : `release: Ohana-Agent 1.30.0`.
5. Le tag `vX.Y.Z` est créé avec `git tag`. On ne fait pas de commit dont le
   message est seulement `v1.0.114`.

## 4. Numéros de version (SemVer)

| Incrément | Quand |
| --- | --- |
| **PATCH** `1.29.19 → 1.29.20` | uniquement des `fix`, sans changement de contrat |
| **MINOR** `1.29.x → 1.30.0` | au moins un `feat` : nouvelle capacité, nouvel endpoint, nouveau champ de configuration, migration SQLite rétrocompatible |
| **MAJOR** `1.x → 2.0.0` | changement incompatible (`!`) qui oblige Installer ou un autre composant à suivre |

Un lot qui mélange des `feat` et des `fix` donne une MINOR.

## 5. Releases Platform

Platform compose des versions ; elle ne suit pas chaque composant.

- On publie une release Platform **une fois par lot de déploiement**, avec
  toutes les versions de composants publiées dans ce lot, et non une par
  composant.
- Modifier ROADMAP, le suivi de phase ou la documentation donne un commit
  `docs`, sans release Platform.
- La Sandbox, les manifestes et le catalogue changent uniquement dans un commit
  `release: compose Platform 1.0.X` ou `build(sandbox): …`.

### Dépendances Python figées

`release-manifest.yaml` contient la version exacte de chaque dépendance d'Agent et
de Vision (`runtime.python.constraints`). La Sandbox, la CI et `ohana update`
installent ces versions : une bibliothèque publiée entre-temps ne change plus rien
sur INFRA-01. Les correctifs de sécurité n'arrivent donc plus seuls : renouveler la
liste régulièrement, et toujours quand Agent ou Vision change ses dépendances.

```powershell
.\sandbox\.venv\Scripts\python.exe -X utf8 scripts\python_constraints.py update
.\sandbox\run.ps1 run all --exercise-logs
```

`update` prend les dernières versions permises par les `pyproject.toml` et ayant un
paquet prêt pour INFRA-01 (Linux aarch64, Python 3.13), y compris celles réservées à
Linux comme `uvloop`. Si la Sandbox échoue, corriger la version fautive dans le
manifeste, ou la borner dans le `pyproject.toml` concerné, puis relancer.

Chaque lundi, le workflow « Failles des dépendances » cherche les failles publiées dans
ces versions. S'il échoue, renouveler la liste comme ci-dessus.

`release_all.py` refuse une release Platform si une dépendance n'est pas figée ou si
la Sandbox locale en utilise une autre version. La CI ne fait qu'avertir, car un
composant est poussé avant Platform.

### Signature des releases

GitHub donne l'empreinte de chaque fichier, mais elle suit le fichier : quelqu'un qui
prendrait la main sur le compte pourrait remplacer une release sans que rien ne le
révèle. `release_all.py` signe donc `SHA256SUMS` avec une clé qui reste sur le PC de
développement (`%USERPROFILE%\.ssh\ohana-release`) et publie `SHA256SUMS.sig`.
Ohana-Installer et la mise à jour automatique de Katsuyu refusent une release non
signée, modifiée, ou signée pour un autre dépôt ou une autre version.

Une seule fois, avant la première release signée :

```powershell
& .\Ohana-Agent\.venv\Scripts\python.exe .\Ohana-Platform\scripts\release_signature.py create-key
```

La commande demande une phrase secrète et inscrit la clé **publique** dans Installer et
Katsuyu (`release_keys.py`), à commiter avant leur release. Garder une copie de
`ohana-release`, de `ohana-release.pub` et de la phrase secrète hors du PC.

- **Phrase secrète :** elle est demandée à chaque dépôt publié. Une release ne peut
  donc plus partir d'une session sans clavier, sauf si la clé est chargée dans le
  service Windows « OpenSSH Authentication Agent » (désactivé par défaut) avec
  `ssh-add`. Tout programme de la session peut alors signer.
- **Releases antérieures :** elles ne sont pas signées, donc refusées par le nouvel
  Installer, y compris pour restaurer une sauvegarde qui les désigne. Les signer avec
  `release_signature.py sign platform=1.0.169`, qui signe aussi les composants de cette
  composition. Elles sont signées telles que GitHub les sert ce jour-là.
- **Clé perdue :** `create-key` en crée une autre, mais les programmes en place ne la
  connaissent pas. Installer la release suivante à la main, une fois : Ohana-Installer
  comme à la première installation, et `KatsuyuSetup.exe` sur Bubule.
- **Clé volée :** même procédure, en retirant aussi l'ancienne clé des deux
  `release_keys.py`.

La signature ne protège pas d'un PC de développement compromis. Ohana-Bank, installé
depuis ce PC sans passer par GitHub, et le module Linky, construit par GitHub, ne sont
pas concernés.

## 6. Contrôle automatique

Le workflow réutilisable
[`commit-messages.yml`](../../.github/workflows/commit-messages.yml) vérifie le
titre de chaque commit poussé :

- **pull request** : un titre non conforme fait échouer le contrôle ;
- **push direct sur une branche** : un titre non conforme produit un
  avertissement dans l'onglet Actions. Il ne bloque rien, puisqu'un commit déjà
  poussé sur `main` ne peut plus être renommé.

Les commits de merge et les titres `Revert "…"` générés par Git sont acceptés.

Le workflow réutilisable
[`ecosystem.yml`](../../.github/workflows/ecosystem.yml) vérifie ce qu'aucun
dépôt ne peut vérifier seul :

- le contrôle documentaire de tous les dépôts (`scripts/check_documentation.py` :
  liens, exemples, copies du catalogue dans l'Installer) ;
- les tests de l'outil de release et de la recette de production ;
- la Sandbox complète, `run all --exercise-logs`, sous Linux avec Chromium. Le
  parcours `--full-stack` n'y est pas : il demande un modèle d'IA local. Un
  scénario en échec est rejoué seul et n'est retenu que s'il échoue de nouveau.

Il tourne à chaque push et pull request de Platform, et il est appelé par Agent,
Vision, Katsuyu, Installer et Shizune sur `main` et sur leurs pull requests.
Chaque dépôt est pris sur la branche du même nom que celle de l'événement si elle
existe, sinon sur sa branche par défaut : un lot réparti sur plusieurs dépôts
est donc validé ensemble.

Il ne se lance pas sur les commits `release:` d'Agent, Vision, Katsuyu et
Shizune : la release Platform, publiée ensuite, apporte les scénarios et la
composition correspondants et contrôle l'ensemble.

Deux limites à connaître :

- un scénario de Sandbox poussé avant le code d'Agent ou de Vision qu'il
  exerce échoue jusqu'au push de ce code : pousser le composant d'abord ;
- sur un commit `release:` de Platform, le contrôle documentaire est sauté, car
  le catalogue de l'Installer n'est synchronisé qu'au commit suivant, dont le
  contrôle relit tout.
