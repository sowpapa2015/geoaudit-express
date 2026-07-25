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
- Tests supplémentaires : classification de score, doublons, échantillonnage
  (`sampled`), troncature `unique_max`, audit **GeoPackage** et **Shapefile**
  (provider `ogr`), lecture seule (fichier inchangé), tests de sécurité statiques
  (`test_security.py` : absence d'imports réseau/système, d'exécution dynamique,
  d'URL en dur ; usage de l'accesseur masquant `publicSource()`).
- Note de compatibilité `docs/COMPATIBILITY.md`.

### Modifié

- README de niveau professionnel (bannière, badges, TOC, Quick Start, FAQ, roadmap).
- Filtrage des couches vectorielles via `isinstance(QgsVectorLayer)` — robuste et
  compatible QGIS 3.34 → 4 (remplace `QgsMapLayerType`, déprécié).
- Niveaux de message migrés vers la forme scopée `Qgis.MessageLevel.*`
  (valeurs identiques, plus pérenne pour QGIS 4).
- Code modernisé PEP 585/604 (annotations `dict`/`list`/`X | None`) — `ruff check`
  passe sans erreur ; métadonnées d'URL et email auteur renseignés.
- Passage en `experimental=False`.

### Corrigé / nettoyé

- Suppression d'un import inutilisé (`Tuple`) et des en-têtes de codage superflus.
- Suppression de tous les placeholders d'URL de dépôt et de l'email auteur vide.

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

[1.0.0]: https://github.com/sowpapa2015/geoaudit-express/releases/tag/v1.0.0
[0.1.0]: https://github.com/sowpapa2015/geoaudit-express/releases/tag/v0.1.0
