# GeoAudit Express — v1.0.0

Première version **stable** de GeoAudit Express, prête pour une publication
GitHub publique et le dépôt d'extensions QGIS.

GeoAudit Express audite en un clic la qualité d'une couche vectorielle QGIS —
géométries, attributs, métadonnées — **en lecture seule**, et produit un score
sur 100 ainsi qu'un rapport HTML hors ligne.

## ✨ Nouveautés

- **Badge de qualité** Excellent / Bon / Moyen / Faible dans le panneau et le rapport.
- **Rapport HTML repensé** : en-tête dégradé, anneau de score, résumé exécutif
  en cartes chiffrées, tableaux lisibles, pied de page versionné — toujours
  100 % hors ligne (CSS embarqué, aucun script, aucune ressource distante).
- **Identité visuelle** générée : logo, bannière, favicon, palette documentée.
- **README professionnel** : bannière, badges, table des matières, Quick Start, FAQ, roadmap.

## 🔧 Améliorations

- Filtrage des couches via `isinstance(QgsVectorLayer)` : robuste et compatible
  QGIS 3.34 → 4 (remplace `QgsMapLayerType`, déprécié).
- Niveaux de message migrés vers la forme scopée `Qgis.MessageLevel.*`.
- Code modernisé PEP 585/604 ; `ruff check .` passe sans erreur.
- Couverture de tests étendue : GeoPackage et Shapefile (provider `ogr`),
  doublons, échantillonnage, troncature des valeurs uniques, lecture seule,
  et tests de sécurité statiques.
- Intégration continue (lint `ruff` + tests), `pyproject.toml`, `pre-commit`,
  `.editorconfig`, workflow de release avec checksums.
- Fichiers communauté complets : Code de conduite, Sécurité, Support, gabarits
  d'issues/PR, Dependabot. Note de compatibilité `docs/COMPATIBILITY.md`.

## 🐛 Corrections

- Suppression d'un import inutilisé (`Tuple`).
- (MVP) Correction de la détection d'index spatial selon les énumérations
  réellement disponibles dans QGIS 3.44.

## ✅ Compatibilité

- **QGIS ≥ 3.34** ; développé et testé sur **QGIS 3.44.9 LTR** (Python 3.12 / PyQt5).
- Compatibilité **QGIS 4** : non testée ; aucune borne maximale déclarée.

## ⚠️ Limitations connues

- Aucune correction automatique (diagnostic seul).
- Détection de doublons **approximative**, échantillonnée au-delà de 200 000 entités.
- Comptage des valeurs uniques plafonné à 10 000 par champ.
- Audit **synchrone** (pas de `QgsTask` en arrière-plan).
- Couches **vectorielles uniquement**.

## 🔒 Sécurité

Lecture seule, hors ligne, sans télémétrie, sans `eval`/`exec`, sans commande
système. Identifiants de connexion masqués via `publicSource()`.

## 📦 Vérification du paquet

Vérifier l'intégrité du ZIP téléchargé :

```bash
sha256sum -c GeoAuditExpress_v1.0.0.zip.sha256
```

## 🙏 Remerciements

Merci à la communauté QGIS. GeoAudit Express est un outil de diagnostic, pas une
certification de conformité.
