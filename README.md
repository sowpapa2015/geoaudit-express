# GeoAudit Express

> Audit rapide de la qualité d'une couche vectorielle dans QGIS — géométries, attributs et métadonnées — **en lecture seule**, avec score sur 100 et rapport HTML hors ligne.

[![QGIS](https://img.shields.io/badge/QGIS-%E2%89%A5%203.34-589632)](https://qgis.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.1.0-orange.svg)](CHANGELOG.md)

GeoAudit Express répond à une question simple posée quotidiennement en production SIG :
**« Cette couche est-elle exploitable, et où sont ses défauts ? »**

Il analyse la couche active, calcule un score de qualité transparent et produit
un rapport partageable — sans jamais modifier la donnée source, sans réseau,
sans télémétrie.

## Captures d'écran

> _Emplacement réservé aux captures — à ajouter dans `docs/` :_
> - `docs/screenshot_dock.png` — le panneau d'audit dans QGIS
> - `docs/screenshot_report.png` — le rapport HTML exporté

## Fonctionnalités

- Sélection d'une couche vectorielle du projet et audit en un clic.
- **Couche** : nom, fournisseur, source/URI (identifiants masqués), type
  géométrique, CRS, nombre d'entités, emprise, présence d'index spatial.
- **Géométrie** : géométries vides, invalides, doublons approximatifs.
- **Attributs** : liste des champs, type, nombre et % de valeurs nulles,
  nombre de valeurs uniques (plafonné pour rester performant).
- **Score de qualité sur 100** transparent, avec détail des pénalités.
- **Liste d'avertissements** synthétique.
- **Export HTML hors ligne** (CSS embarqué, aucun script, aucune ressource
  distante) + **copie d'un résumé texte**.
- Gestion des couches vides, mémoire, temporaires, volumineuses
  (échantillonnage explicite au-delà de 200 000 entités).

## Installation

### Depuis un ZIP (recommandé)

1. Télécharger `geoaudit_express.zip` (voir [Créer le ZIP](#créer-le-zip)).
2. QGIS → *Extensions* → *Installer/Gérer les extensions* → *Installer depuis un ZIP*.
3. Sélectionner le ZIP, cliquer *Installer l'extension*.
4. Activer **GeoAudit Express** dans la liste des extensions.

### Installation manuelle

Copier le dossier `geoaudit_express/` dans le répertoire des extensions QGIS :

| Système | Chemin |
|---|---|
| Windows | `%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\` |
| Linux | `~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/` |
| macOS | `~/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins/` |

Puis relancer QGIS (ou *Plugin Reloader*) et activer l'extension.

## Utilisation — démonstration en 5 étapes

1. Charger une couche vectorielle dans QGIS.
2. Cliquer sur l'icône **GeoAudit Express** (barre d'outils) pour ouvrir le panneau.
3. Choisir la couche dans la liste déroulante, puis **Analyser la couche**.
4. Lire le **score** et déplier l'arborescence des résultats.
5. Cliquer **Exporter le rapport HTML** (ou **Copier le résumé**).

## Limites du MVP (v0.1.0)

- **Aucune correction automatique** : l'outil diagnostique, il ne répare pas.
- Détection de doublons **approximative** (empreinte géométrique), échantillonnée
  au-delà de 200 000 entités — jamais présentée comme exhaustive.
- Comptage des valeurs uniques **plafonné** à 10 000 par champ (au-delà : `>= 10000`).
- Audit **synchrone** (l'interface reste réactive via la barre de progression) ;
  pas de tâche d'arrière-plan `QgsTask` dans cette version.
- Couches **vectorielles uniquement** (pas de raster).

## Compatibilité

- **QGIS ≥ 3.34** (développé et testé sur **QGIS 3.44.9 LTR**, Python 3.12 / PyQt5).
- Compatibilité **QGIS 4** : non testée à ce jour ; aucune borne maximale de
  version n'est déclarée tant que la validation n'a pas eu lieu.

## Architecture

```text
geoaudit_express/
├── __init__.py              # classFactory (point d'entrée QGIS)
├── metadata.txt             # métadonnées de l'extension
├── geoaudit_express.py      # intégration QGIS (action, panneau, cycle de vie)
├── audit_engine.py          # moteur d'audit + score (logique pure, testable)
├── report_generator.py      # rapport HTML hors ligne (pur, stdlib)
├── resources.qrc / .py      # ressources Qt (icône chargée par chemin fichier)
├── icon.png
└── ui/
    └── geoaudit_dockwidget.py   # panneau QDockWidget
```

Séparation stricte des responsabilités : **le moteur et le rapport ne
contiennent aucune logique d'interface** et restent importables sans QGIS.

## Tests

Tests purs (score, rapport, sérialisation) — sans QGIS, bibliothèque standard :

```bash
python -m unittest tests.test_scoring tests.test_report
```

Tests d'intégration du moteur — **nécessitent QGIS** (couches mémoire réelles) :

```bash
# Windows, avec le Python de QGIS
"C:\Program Files\QGIS 3.44.9\bin\python-qgis-ltr.bat" -m unittest tests.test_engine
```

Les tests moteur sont automatiquement ignorés (`skip`) si `qgis` n'est pas importable.

## Contribution

Voir [CONTRIBUTING.md](CONTRIBUTING.md). Les contributions respectant le
périmètre du MVP (diagnostic en lecture seule) sont bienvenues.

## Sécurité

- Analyses **strictement en lecture seule** : aucune donnée source n'est modifiée.
- **Aucun accès réseau**, aucune télémétrie, aucune collecte de données.
- Source de couche exposée via `publicSource()` : les **identifiants de
  connexion sont masqués** (pas de secret dans le rapport).
- Aucun `eval`/`exec`, aucune commande système, aucune dépendance binaire.

## Licence

[MIT](LICENSE) © 2026 Papa Mamadou SOW.

## Feuille de route

- v0.2 : export CSV/JSON du rapport, audit multi-couches.
- v0.3 : tâche d'arrière-plan `QgsTask` pour très grosses couches.
- Ultérieur (hors périmètre actuel) : suggestions de correction non destructives.
