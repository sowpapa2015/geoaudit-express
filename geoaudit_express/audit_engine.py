"""Moteur d'audit qualité d'une couche vectorielle QGIS.

Toute la logique métier est isolée ici. Aucune dépendance à l'interface
graphique. Les analyses sont réalisées en LECTURE SEULE : aucune donnée
source n'est modifiée.

Le module est conçu pour rester importable sans QGIS : l'import de
``qgis.core`` est protégé afin que les fonctions pures (calcul du score,
construction du résumé) restent testables dans un environnement standard.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import Any

try:  # pragma: no cover - dépend de l'environnement d'exécution
    from qgis.core import (
        NULL,
        Qgis,
        QgsMessageLog,
        QgsWkbTypes,
    )

    _HAS_QGIS = True
except ImportError:  # pragma: no cover - environnement de test sans QGIS
    NULL = None
    Qgis = None
    QgsMessageLog = None
    QgsWkbTypes = None
    _HAS_QGIS = False


LOG_TAG = "GeoAudit Express"

# --- Limites documentées (couches volumineuses) --------------------------
# Nombre maximal d'entités réellement parcourues pour les contrôles coûteux
# (validité géométrique, doublons, nuls, valeurs uniques). Au-delà, l'analyse
# est explicitement marquée comme échantillonnée.
SCAN_LIMIT = 200_000
# Plafond de comptage de valeurs uniques par champ (au-delà : tronqué).
UNIQUE_MAX = 10_000

# --- Pondérations du score (centralisées, modifiables, testables) --------
WEIGHTS: dict[str, int] = {
    "geometry_validity": 30,
    "non_empty": 20,
    "attribute_completeness": 20,
    "no_duplicates": 15,
    "crs_defined": 10,
    "metadata": 5,
}


def _log(message: str, level: str = "info") -> None:
    """Journalise via le système de messages QGIS si disponible."""
    if not _HAS_QGIS or QgsMessageLog is None:
        return
    levels = {
        "info": Qgis.MessageLevel.Info,
        "warning": Qgis.MessageLevel.Warning,
        "critical": Qgis.MessageLevel.Critical,
    }
    QgsMessageLog.logMessage(message, LOG_TAG, levels.get(level, Qgis.MessageLevel.Info))


def _is_null(value: Any) -> bool:
    """Détecte une valeur attributaire nulle (sentinelle QGIS ou None)."""
    if value is None:
        return True
    if _HAS_QGIS and NULL is not None:
        try:
            return bool(value == NULL)
        except (TypeError, ValueError):
            return False
    return False


# =========================================================================
# Fonction pure : calcul du score (testable sans QGIS)
# =========================================================================
def compute_quality_score(metrics: dict[str, Any]) -> dict[str, Any]:
    """Calcule un score de qualité transparent sur 100.

    ``metrics`` ne contient que des types Python primitifs, ce qui rend la
    fonction totalement indépendante de QGIS et donc testable.

    Attendu dans ``metrics`` :
        has_geometry (bool), feature_count (int), scanned_count (int),
        empty_count (int), invalid_count (int), duplicate_count (int),
        total_cells (int), null_cells (int), crs_valid (bool),
        metadata_ok (bool), sampled (bool)

    Retourne ``{"score": int, "breakdown": [ {category, max, awarded,
    penalty, detail}, ... ]}``.
    """
    has_geometry = bool(metrics.get("has_geometry", False))
    scanned = int(metrics.get("scanned_count", 0))
    empty = int(metrics.get("empty_count", 0))
    invalid = int(metrics.get("invalid_count", 0))
    duplicate = int(metrics.get("duplicate_count", 0))
    total_cells = int(metrics.get("total_cells", 0))
    null_cells = int(metrics.get("null_cells", 0))
    crs_valid = bool(metrics.get("crs_valid", False))
    metadata_ok = bool(metrics.get("metadata_ok", False))

    breakdown: list[dict[str, Any]] = []

    def add(category: str, awarded: float, detail: str) -> None:
        maximum = WEIGHTS[category]
        awarded_int = max(0, min(maximum, round(awarded)))
        breakdown.append(
            {
                "category": category,
                "max": maximum,
                "awarded": awarded_int,
                "penalty": maximum - awarded_int,
                "detail": detail,
            }
        )

    # 1. Validité des géométries (30)
    if not has_geometry:
        add("geometry_validity", WEIGHTS["geometry_validity"],
            "Couche sans géométrie : critère non applicable, points accordés.")
    elif scanned == 0:
        add("geometry_validity", WEIGHTS["geometry_validity"],
            "Aucune entité analysée.")
    else:
        ratio = (scanned - invalid) / scanned
        add("geometry_validity", WEIGHTS["geometry_validity"] * ratio,
            f"{invalid}/{scanned} géométries invalides.")

    # 2. Absence de géométries vides (20)
    if not has_geometry:
        add("non_empty", WEIGHTS["non_empty"],
            "Couche sans géométrie : critère non applicable, points accordés.")
    elif scanned == 0:
        add("non_empty", WEIGHTS["non_empty"], "Aucune entité analysée.")
    else:
        ratio = (scanned - empty) / scanned
        add("non_empty", WEIGHTS["non_empty"] * ratio,
            f"{empty}/{scanned} géométries vides.")

    # 3. Complétude attributaire (20)
    if total_cells == 0:
        add("attribute_completeness", WEIGHTS["attribute_completeness"],
            "Aucune valeur attributaire à évaluer.")
    else:
        ratio = (total_cells - null_cells) / total_cells
        pct_null = 100.0 * null_cells / total_cells
        add("attribute_completeness", WEIGHTS["attribute_completeness"] * ratio,
            f"{pct_null:.1f}% de valeurs nulles ({null_cells}/{total_cells}).")

    # 4. Absence de doublons (15)
    if not has_geometry:
        add("no_duplicates", WEIGHTS["no_duplicates"],
            "Couche sans géométrie : détection de doublons non applicable.")
    elif scanned == 0:
        add("no_duplicates", WEIGHTS["no_duplicates"], "Aucune entité analysée.")
    else:
        ratio = (scanned - duplicate) / scanned
        add("no_duplicates", WEIGHTS["no_duplicates"] * ratio,
            f"{duplicate}/{scanned} géométries dupliquées (approximatif).")

    # 5. Système de coordonnées défini (10)
    add("crs_defined", WEIGHTS["crs_defined"] if crs_valid else 0,
        "CRS valide défini." if crs_valid else "CRS absent ou invalide.")

    # 6. Métadonnées essentielles accessibles (5)
    add("metadata", WEIGHTS["metadata"] if metadata_ok else 0,
        "Fournisseur, source et champs accessibles." if metadata_ok
        else "Métadonnées essentielles partiellement inaccessibles.")

    score = sum(item["awarded"] for item in breakdown)
    return {"score": int(score), "breakdown": breakdown}


# =========================================================================
# Fonction pure : classification qualitative du score (testable sans QGIS)
# =========================================================================
# Seuils de classement, centralisés et modifiables. Chaque entrée :
# (seuil minimal inclus, libellé, couleur hexadécimale).
GRADE_THRESHOLDS = (
    (80, "Excellent", "#1a7f37"),
    (60, "Bon", "#2f855a"),
    (40, "Moyen", "#b7791f"),
    (0, "Faible", "#c0392b"),
)


def quality_grade(score: int) -> dict[str, str]:
    """Retourne la classe qualitative d'un score sur 100.

    :return: ``{"label": str, "color": str}`` (Excellent / Bon / Moyen / Faible).
    """
    value = max(0, min(100, int(score)))
    for threshold, label, color in GRADE_THRESHOLDS:
        if value >= threshold:
            return {"label": label, "color": color}
    return {"label": "Faible", "color": "#c0392b"}


# =========================================================================
# Fonction pure : résumé texte (testable sans QGIS)
# =========================================================================
def build_text_summary(audit: dict[str, Any]) -> str:
    """Construit un résumé texte copiable à partir du dictionnaire d'audit."""
    layer = audit.get("layer", {})
    geom = audit.get("geometry", {})
    score = audit.get("score", 0)
    grade = quality_grade(score)["label"]
    lines: list[str] = [
        "GeoAudit Express - Résumé",
        f"Couche       : {layer.get('name', '')}",
        f"Fournisseur  : {layer.get('provider', '')}",
        f"Type géom.   : {layer.get('geometry_type', '')}",
        f"CRS          : {layer.get('crs', '')}",
        f"Entités      : {layer.get('feature_count', 0)}",
        f"Score qualité: {score}/100 ({grade})",
        "",
        "Géométrie :",
        f"  - vides     : {geom.get('empty_count', 0)}",
        f"  - invalides : {geom.get('invalid_count', 0)}",
        f"  - doublons  : {geom.get('duplicate_count', 0)} (approx.)",
    ]
    warnings = audit.get("warnings", [])
    if warnings:
        lines.append("")
        lines.append("Avertissements :")
        lines.extend(f"  - {w}" for w in warnings)
    return "\n".join(lines)


class LayerAuditEngine:
    """Audite une couche vectorielle QGIS et renvoie un rapport structuré."""

    def __init__(self, scan_limit: int = SCAN_LIMIT, unique_max: int = UNIQUE_MAX):
        self.scan_limit = scan_limit
        self.unique_max = unique_max

    # -- API publique -----------------------------------------------------
    def audit_layer(
        self,
        layer: Any,
        progress_callback: Callable[[int], None] | None = None,
    ) -> dict[str, Any]:
        """Analyse la couche et retourne un dictionnaire sérialisable.

        Aucune écriture n'est effectuée sur la source.
        """
        if not _HAS_QGIS:
            raise RuntimeError(
                "QGIS n'est pas disponible : l'audit de couche nécessite "
                "l'environnement QGIS."
            )
        if layer is None or not layer.isValid():
            raise ValueError("Couche invalide ou non chargée.")

        warnings: list[str] = []
        layer_info = self._layer_info(layer)
        has_geometry = layer_info["_has_geometry"]

        scan = self._scan_features(layer, has_geometry, progress_callback, warnings)

        fields = self._build_fields_report(layer, scan)
        geometry_report = {
            "empty_count": scan["empty_count"],
            "invalid_count": scan["invalid_count"],
            "duplicate_count": scan["duplicate_count"],
            "duplicate_approximate": scan["sampled"],
        }

        self._collect_warnings(layer_info, geometry_report, fields, scan, warnings)

        metrics = {
            "has_geometry": has_geometry,
            "feature_count": layer_info["feature_count"],
            "scanned_count": scan["scanned_count"],
            "empty_count": scan["empty_count"],
            "invalid_count": scan["invalid_count"],
            "duplicate_count": scan["duplicate_count"],
            "total_cells": scan["scanned_count"] * max(1, len(fields))
            if scan["scanned_count"] else 0,
            "null_cells": scan["null_cells"],
            "crs_valid": layer_info["_crs_valid"],
            "metadata_ok": layer_info["_metadata_ok"],
            "sampled": scan["sampled"],
        }
        scoring = compute_quality_score(metrics)

        # Nettoyage des clés internes (préfixe "_") pour la sérialisation.
        public_layer = {k: v for k, v in layer_info.items() if not k.startswith("_")}

        audit = {
            "layer": public_layer,
            "geometry": geometry_report,
            "fields": fields,
            "warnings": warnings,
            "score": scoring["score"],
            "score_breakdown": scoring["breakdown"],
            "sampled": scan["sampled"],
            "scanned_count": scan["scanned_count"],
            "audit_timestamp": datetime.now().isoformat(timespec="seconds"),
        }
        _log(
            f"Audit terminé : couche '{public_layer['name']}', "
            f"score {audit['score']}/100."
        )
        return audit

    # -- Informations de couche ------------------------------------------
    def _layer_info(self, layer: Any) -> dict[str, Any]:
        wkb = layer.wkbType()
        geom_type = QgsWkbTypes.geometryType(wkb)
        has_geometry = geom_type != QgsWkbTypes.NullGeometry
        crs = layer.crs()
        feature_count = int(layer.featureCount())

        extent: dict[str, Any] = {}
        if has_geometry and feature_count != 0:
            try:
                rect = layer.extent()
                if rect is not None and not rect.isNull():
                    extent = {
                        "xmin": rect.xMinimum(),
                        "ymin": rect.yMinimum(),
                        "xmax": rect.xMaximum(),
                        "ymax": rect.yMaximum(),
                        "crs": crs.authid(),
                    }
            except Exception as exc:  # pragma: no cover - dépend du fournisseur
                _log(f"Emprise indisponible : {exc}", "warning")

        source = ""
        try:
            # publicSource() masque les identifiants de connexion (pas de secret).
            source = layer.publicSource()
        except Exception:  # pragma: no cover
            source = ""

        return {
            "name": layer.name(),
            "provider": layer.providerType(),
            "source": source,
            "geometry_type": QgsWkbTypes.displayString(wkb) or "Sans géométrie",
            "crs": f"{crs.authid()} - {crs.description()}".strip(" -"),
            "feature_count": feature_count,
            "extent": extent,
            "spatial_index": self._spatial_index_status(layer),
            "_has_geometry": has_geometry,
            "_crs_valid": bool(crs.isValid()),
            "_metadata_ok": bool(layer.providerType()) and bool(source)
            and layer.fields().count() > 0,
        }

    def _spatial_index_status(self, layer: Any) -> str:
        """Présence d'index spatial, uniquement si l'info est fiable.

        L'énumération ``Qgis.SpatialIndexPresence`` varie selon les versions
        de QGIS : la correspondance est construite défensivement via
        ``getattr`` pour ne référencer que les membres réellement présents.
        """
        try:
            presence = layer.hasSpatialIndex()
        except Exception:  # pragma: no cover
            return "indéterminé"
        enum = Qgis.SpatialIndexPresence
        labels = {"Present": "présent", "NotPresent": "absent", "Unknown": "indéterminé"}
        mapping = {
            getattr(enum, member): label
            for member, label in labels.items()
            if hasattr(enum, member)
        }
        return mapping.get(presence, "indéterminé")

    # -- Parcours des entités (une seule passe streaming) ----------------
    def _scan_features(
        self,
        layer: Any,
        has_geometry: bool,
        progress_callback: Callable[[int], None] | None,
        warnings: list[str],
    ) -> dict[str, Any]:
        field_count = layer.fields().count()
        declared = int(layer.featureCount())
        # Nombre d'entités servant de base à la progression.
        total_for_progress = declared if declared > 0 else self.scan_limit

        null_per_field = [0] * field_count
        unique_per_field: list[set | None] = [set() for _ in range(field_count)]
        unique_truncated = [False] * field_count

        empty_count = 0
        invalid_count = 0
        null_cells = 0
        scanned_count = 0
        geom_hashes: set = set()
        duplicate_count = 0
        sampled = False

        last_pct = -1
        for feature in layer.getFeatures():
            if scanned_count >= self.scan_limit:
                sampled = True
                break
            scanned_count += 1

            # -- Géométrie
            if has_geometry:
                geom = feature.geometry()
                if geom is None or geom.isNull() or geom.isEmpty():
                    empty_count += 1
                else:
                    if not geom.isGeosValid():
                        invalid_count += 1
                    try:
                        h = hash(bytes(geom.asWkb()))
                        if h in geom_hashes:
                            duplicate_count += 1
                        else:
                            geom_hashes.add(h)
                    except Exception:  # pragma: no cover
                        pass

            # -- Attributs
            attrs = feature.attributes()
            for idx in range(field_count):
                value = attrs[idx] if idx < len(attrs) else None
                if _is_null(value):
                    null_per_field[idx] += 1
                    null_cells += 1
                else:
                    bucket = unique_per_field[idx]
                    if bucket is not None:
                        bucket.add(value)
                        if len(bucket) > self.unique_max:
                            unique_truncated[idx] = True
                            unique_per_field[idx] = None  # libère la mémoire

            # -- Progression
            if progress_callback is not None and total_for_progress > 0:
                pct = int(100 * scanned_count / total_for_progress)
                if pct != last_pct:
                    last_pct = pct
                    progress_callback(min(pct, 99))

        if progress_callback is not None:
            progress_callback(100)

        if sampled:
            warnings.append(
                f"Analyse échantillonnée sur les {self.scan_limit} premières "
                "entités (couche volumineuse) : comptages non exhaustifs."
            )

        return {
            "scanned_count": scanned_count,
            "empty_count": empty_count,
            "invalid_count": invalid_count,
            "duplicate_count": duplicate_count,
            "null_cells": null_cells,
            "null_per_field": null_per_field,
            "unique_per_field": [
                None if unique_per_field[i] is None else len(unique_per_field[i])
                for i in range(field_count)
            ],
            "unique_truncated": unique_truncated,
            "sampled": sampled,
        }

    # -- Rapport par champ ------------------------------------------------
    def _build_fields_report(self, layer: Any, scan: dict[str, Any]) -> list[dict[str, Any]]:
        fields = layer.fields()
        scanned = scan["scanned_count"]
        report: list[dict[str, Any]] = []
        for idx in range(fields.count()):
            field = fields.at(idx)
            null_count = scan["null_per_field"][idx]
            null_pct = round(100.0 * null_count / scanned, 2) if scanned else 0.0
            unique_val = scan["unique_per_field"][idx]
            truncated = scan["unique_truncated"][idx]
            report.append(
                {
                    "name": field.name(),
                    "type": field.typeName() or field.friendlyTypeString(),
                    "null_count": null_count,
                    "null_pct": null_pct,
                    "unique_count": (
                        f">= {self.unique_max}" if truncated
                        else (unique_val if unique_val is not None else None)
                    ),
                    "unique_truncated": truncated,
                }
            )
        return report

    # -- Avertissements ---------------------------------------------------
    def _collect_warnings(
        self,
        layer_info: dict[str, Any],
        geometry: dict[str, Any],
        fields: list[dict[str, Any]],
        scan: dict[str, Any],
        warnings: list[str],
    ) -> None:
        if layer_info["feature_count"] == 0:
            warnings.append("Couche sans entité.")
        if not layer_info["_crs_valid"]:
            warnings.append("Système de coordonnées non défini ou invalide.")
        if geometry["invalid_count"] > 0:
            warnings.append(
                f"{geometry['invalid_count']} géométrie(s) invalide(s) détectée(s)."
            )
        if geometry["empty_count"] > 0:
            warnings.append(
                f"{geometry['empty_count']} géométrie(s) vide(s) détectée(s)."
            )
        if geometry["duplicate_count"] > 0:
            suffix = " (approximatif, échantillonné)" if scan["sampled"] else " (approximatif)"
            warnings.append(
                f"{geometry['duplicate_count']} doublon(s) géométrique(s){suffix}."
            )
        if not layer_info["_metadata_ok"]:
            warnings.append("Métadonnées essentielles partiellement inaccessibles.")
        for field in fields:
            if field["null_pct"] >= 50.0:
                warnings.append(
                    f"Champ '{field['name']}' : {field['null_pct']}% de valeurs nulles."
                )
