# Changelog

Toutes les évolutions notables de ce projet sont documentées ici.
Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/),
versionnage selon [SemVer](https://semver.org/lang/fr/).

## [1.0.0] - 2026-07-25

Première version stable, prête pour publication.

### Ajouté

- Badge de qualité **Excellent / Bon / Moyen / Faible** dans le panneau et le
  rapport (fonction pure `quality_grade`, seuils centralisés `GRADE_THRESHOLDS`).
- Rapport HTML **repensé** : en-tête dégradé, anneau de score, résumé exécutif
  en cartes, tableaux lisibles, pied de page versionné — toujours 100 % hors ligne.
- Identité visuelle générée : `logo.svg`, `banner.svg`, `favicon.svg`, palette.
- Intégration continue GitHub Actions (lint `ruff` + tests), configuration
  `pyproject.toml`, `pre-commit`, `.editorconfig`.
- Fichiers communauté : `CODE_OF_CONDUCT.md`, `SECURITY.md`, `SUPPORT.md`,
  gabarits d'issues et de PR, `dependabot`, `FUNDING`.
- Tests supplémentaires pour la classification de score.

### Modifié

- README de niveau professionnel (bannière, badges, TOC, Quick Start, FAQ, roadmap).
- Filtrage des couches vectorielles via `isinstance(QgsVectorLayer)` — robuste et
  compatible QGIS 3.34 → 4 (remplace `QgsMapLayerType`, déprécié).
- Passage en `experimental=False`.

### Corrigé / nettoyé

- Suppression d'un import inutilisé (`Tuple`).

### Inchangé (garantie de non-régression)

- Moteur d'audit et interfaces publiques identiques au MVP : mêmes structures de
  sortie, mêmes tests existants au vert.

## [0.1.0] - 2026-07-25

### Ajouté

- Première version (MVP, expérimentale).
- Moteur d'audit `LayerAuditEngine` (lecture seule) : informations de couche,
  contrôles géométriques (vides, invalides, doublons approximatifs), analyse
  attributaire (types, valeurs nulles, valeurs uniques plafonnées), emprise,
  index spatial.
- Score de qualité transparent sur 100 avec détail des pénalités.
- Panneau `QDockWidget` : sélection de couche, barre de progression,
  arborescence des résultats, export HTML, copie du résumé.
- Générateur de rapport HTML hors ligne (CSS embarqué, sans script ni
  ressource distante).
- Gestion des couches vides, mémoire, temporaires et volumineuses
  (échantillonnage explicite au-delà de 200 000 entités).
- Suite de tests : tests purs sans QGIS (score, rapport, sérialisation) +
  tests d'intégration moteur sous QGIS.

### Sécurité

- Aucun accès réseau, aucune télémétrie, aucune écriture sur les données source.
- Identifiants de connexion masqués via `publicSource()`.

[1.0.0]: https://github.com/UTILISATEUR/geoaudit-express/releases/tag/v1.0.0
[0.1.0]: https://github.com/UTILISATEUR/geoaudit-express/releases/tag/v0.1.0
