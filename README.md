<div align="center">

<img src="docs/assets/banner.svg" alt="GeoAudit Express" width="100%">

# GeoAudit Express

**Audit rapide de la qualité d'une couche vectorielle dans QGIS — géométries, attributs et métadonnées — en lecture seule, avec score sur 100 et rapport HTML hors ligne.**

[![QGIS](https://img.shields.io/badge/QGIS-%E2%89%A5%203.34-589632?logo=qgis&logoColor=white)](https://qgis.org)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0.0-0e7c86.svg)](CHANGELOG.md)
[![CI](https://github.com/sowpapa2015/geoaudit-express/actions/workflows/ci.yml/badge.svg)](https://github.com/sowpapa2015/geoaudit-express/actions/workflows/ci.yml)
[![Ruff](https://img.shields.io/badge/lint-ruff-261230.svg)](https://github.com/astral-sh/ruff)
[![Read-only](https://img.shields.io/badge/donn%C3%A9es-lecture%20seule-1a7f37.svg)](#sécurité)

</div>

> **En une phrase :** répond à la question posée chaque jour en production SIG — *« Cette couche est-elle exploitable, et où sont ses défauts ? »* — sans jamais modifier la donnée, sans réseau, sans télémétrie.

---

## Table des matières

- [Aperçu](#aperçu)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [Fonctionnalités](#fonctionnalités)
- [Le score de qualité](#le-score-de-qualité)
- [Architecture](#architecture)
- [Tests](#tests)
- [Roadmap](#roadmap)
- [FAQ](#faq)
- [Contribution](#contribution)
- [Sécurité](#sécurité)
- [Licence](#licence)
- [Changelog](#changelog)

---

## Aperçu

<div align="center">
<img src="docs/assets/logo.svg" alt="logo" width="96">
</div>

> _Emplacements réservés aux visuels (à générer sur un poste QGIS après installation) :_
>
> | Panneau d'audit | Rapport HTML |
> |---|---|
> | `docs/screenshot_dock.png` | `docs/screenshot_report.png` |
>
> _GIF de démonstration : `docs/demo.gif`._

## Quick Start

1. Installer le plugin (voir [Installation](#installation)).
2. Charger une couche vectorielle dans QGIS.
3. Cliquer sur l'icône **GeoAudit Express** (loupe) → le panneau s'ouvre à droite.
4. Choisir la couche, cliquer **Analyser la couche**.
5. Lire le **score** + le badge qualité, puis **Exporter le rapport HTML**.

*Cinq étapes, aucun paramétrage.*

## Installation

### Depuis un ZIP (recommandé)

1. Télécharger `GeoAuditExpress_v1.0.0.zip` depuis la page *Releases*.
2. QGIS → *Extensions → Installer/Gérer les extensions → Installer depuis un ZIP*.
3. Sélectionner le ZIP → *Installer l'extension*.
4. Activer **GeoAudit Express**.

### Installation manuelle

Copier le dossier `geoaudit_express/` dans le répertoire des extensions QGIS :

| Système | Chemin |
|---|---|
| Windows | `%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\` |
| Linux | `~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/` |
| macOS | `~/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins/` |

Relancer QGIS (ou *Plugin Reloader*), puis activer l'extension.

## Fonctionnalités

- ✅ Sélection d'une couche vectorielle du projet, audit en un clic.
- 🧾 **Couche** : nom, fournisseur, source/URI (identifiants masqués), type
  géométrique, CRS, nombre d'entités, emprise, présence d'index spatial.
- 📐 **Géométrie** : géométries vides, invalides, doublons approximatifs.
- 🔢 **Attributs** : champs, types, nombre et % de valeurs nulles, valeurs
  uniques (plafonnées pour rester performant).
- 🏅 **Score /100** transparent + badge **Excellent / Bon / Moyen / Faible**.
- ⚠️ **Avertissements** synthétiques.
- 📄 **Rapport HTML hors ligne** (CSS embarqué, 0 script, 0 ressource distante)
  + **copie d'un résumé texte**.
- 🛡️ Couches vides, mémoire, temporaires, **volumineuses** gérées
  (échantillonnage explicite au-delà de 200 000 entités).

## Le score de qualité

100 points répartis sur six critères transparents :

| Critère | Points |
|---|:--:|
| Validité des géométries | 30 |
| Absence de géométries vides | 20 |
| Complétude attributaire | 20 |
| Absence de doublons | 15 |
| Système de coordonnées défini | 10 |
| Métadonnées essentielles accessibles | 5 |

Chaque critère applique une **pénalité proportionnelle** au défaut mesuré ; le
rapport détaille chaque pénalité. Les seuils de classement (`GRADE_THRESHOLDS`)
et les pondérations (`WEIGHTS`) sont centralisés dans `audit_engine.py`.

## Architecture

```text
geoaudit_express/
├── __init__.py              # classFactory (point d'entrée QGIS)
├── metadata.txt             # métadonnées de l'extension
├── geoaudit_express.py      # intégration QGIS (action, panneau, cycle de vie)
├── audit_engine.py          # moteur d'audit + score + grade (logique PURE)
├── report_generator.py      # rapport HTML hors ligne (PUR, stdlib)
├── resources.qrc / .py      # ressources Qt (icône chargée par chemin fichier)
├── icon.png
└── ui/
    └── geoaudit_dockwidget.py   # panneau QDockWidget
```

Séparation stricte : **le moteur et le rapport ne contiennent aucune logique
d'interface** et restent importables et testables **sans QGIS**.

## Tests

```bash
# Tests purs (score, grade, rapport, sérialisation, sécurité) — sans QGIS
python -m unittest tests.test_scoring tests.test_report tests.test_security

# Tests d'intégration du moteur (mémoire, GeoPackage, Shapefile) — nécessitent QGIS
"C:\Program Files\QGIS 3.44.9\bin\python-qgis-ltr.bat" -m unittest tests.test_engine
```

Les tests moteur sont automatiquement ignorés (`skip`) si `qgis` n'est pas
importable. La CI GitHub exécute lint (`ruff`) + tests purs à chaque *push*.
Statut de compatibilité détaillé : [`docs/COMPATIBILITY.md`](docs/COMPATIBILITY.md).

## Roadmap

- [ ] **v1.1** — export CSV/JSON du rapport, captures dans le dépôt.
- [ ] **v1.2** — audit multi-couches, comparaison de couches.
- [ ] **v1.3** — tâche d'arrière-plan `QgsTask` pour très grosses couches.
- [ ] _Ultérieur (hors périmètre actuel)_ — suggestions de correction non destructives.

## FAQ

**GeoAudit Express modifie-t-il mes données ?**
Non. Toutes les analyses sont en **lecture seule**. Aucune écriture n'est
effectuée sur la source ; c'est vérifié par les tests.

**Le rapport HTML fonctionne-t-il sans connexion ?**
Oui. CSS entièrement embarqué, aucun script, aucune ressource distante.

**La détection de doublons est-elle exhaustive ?**
Elle est **approximative** (empreinte géométrique) et échantillonnée au-delà de
200 000 entités — jamais présentée comme exhaustive.

**Quelle version de QGIS ?**
QGIS ≥ 3.34, développé et testé sur **3.44.9 LTR**. Compatibilité QGIS 4 non
encore validée (aucune borne maximale déclarée).

**Y a-t-il de la télémétrie ?**
Aucune. Aucune donnée n'est collectée ni envoyée.

## Contribution

Voir [CONTRIBUTING.md](CONTRIBUTING.md) et le
[Code de conduite](CODE_OF_CONDUCT.md). Le périmètre est volontairement
resserré : **diagnostic en lecture seule**.

## Sécurité

- Analyses **strictement en lecture seule** — aucune donnée source modifiée.
- **Aucun accès réseau**, aucune télémétrie, aucune collecte.
- Source exposée via `publicSource()` → **identifiants de connexion masqués**.
- Aucun `eval`/`exec`, aucune commande système, aucune dépendance binaire.

Signaler une vulnérabilité : voir [SECURITY.md](SECURITY.md).

## Licence

Distribué sous licence **[MIT](LICENSE)** © 2026 Papa Mamadou SOW.
La licence MIT est **compatible GPL**, donc conforme aux exigences du dépôt
officiel des extensions QGIS.

## Changelog

Voir [CHANGELOG.md](CHANGELOG.md) et les [notes de version](RELEASE_NOTES.md).

<div align="center">
<sub>Fait avec ❤️ pour la communauté SIG — GeoAudit Express est un outil de diagnostic, pas une certification de conformité.</sub>
</div>
