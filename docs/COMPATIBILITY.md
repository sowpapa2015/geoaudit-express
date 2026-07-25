# Compatibilité — GeoAudit Express

## Environnement validé (testé, reproduit)

| Élément | Version | Statut |
|---|---|---|
| QGIS | 3.44.9 LTR | ✅ testé (33 tests, cycle de vie complet) |
| Python | 3.12 (QGIS) / 3.11 (tests purs) | ✅ testé |
| Qt / PyQt | Qt5 / PyQt5 | ✅ testé |
| Providers de couche | `memory`, `ogr` (GeoPackage, Shapefile) | ✅ testé |

`qgisMinimumVersion=3.34` : borne minimale déclarée. Aucune borne maximale n'est
déclarée (pas de `qgisMaximumVersion`).

## QGIS 4 / Qt6 — NON VÉRIFIÉ

La compatibilité QGIS 4 / Qt6 **n'a pas été testée** (aucun binaire QGIS 4
disponible dans l'environnement de validation). Statut point par point :

| Point | Décision RC2 | Risque QGIS 4 |
|---|---|---|
| Niveaux de message | Migrés vers la forme **scopée** `Qgis.MessageLevel.*` (valeurs identiques, vérifiées en 3.44) | Réduit |
| `QAction` | Importé depuis `qgis.PyQt.QtWidgets` ; vérifié aussi disponible via `qgis.PyQt.QtGui` (shim QGIS) | Faible |
| `QgsWkbTypes.geometryType/displayString/NullGeometry` | Conservés — **non dépréciés** en 3.34, pas d'alternative simple sans risque | À revalider en 4.x |
| Filtrage des couches | `isinstance(QgsVectorLayer)` (stable 3.34 → 4) | Nul |

**Engagement de traçabilité :** aucune compatibilité QGIS 4 n'est *affirmée*.
Elle sera validée dans une version ultérieure sur un binaire QGIS 4 réel, puis
documentée ici avec preuves.
