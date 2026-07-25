# Changelog

Toutes les évolutions notables de ce projet sont documentées ici.
Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/),
versionnage selon [SemVer](https://semver.org/lang/fr/).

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

[0.1.0]: https://github.com/UTILISATEUR/geoaudit-express/releases/tag/v0.1.0
