# -*- coding: utf-8 -*-
"""Génération du rapport HTML d'audit (hors ligne, CSS embarqué).

Module pur : aucune dépendance à QGIS ni au réseau. Prend en entrée le
dictionnaire produit par :class:`audit_engine.LayerAuditEngine` et retourne
une chaîne HTML autonome, ouvrable dans n'importe quel navigateur.
"""

from __future__ import annotations

from html import escape
from typing import Any, Dict, List

PLUGIN_NAME = "GeoAudit Express"

# Libellés lisibles des catégories de score.
_CATEGORY_LABELS = {
    "geometry_validity": "Validité des géométries",
    "non_empty": "Absence de géométries vides",
    "attribute_completeness": "Complétude attributaire",
    "no_duplicates": "Absence de doublons",
    "crs_defined": "Système de coordonnées défini",
    "metadata": "Métadonnées essentielles",
}


def _e(value: Any) -> str:
    """Échappe une valeur pour insertion HTML sûre."""
    return escape("" if value is None else str(value))


def _score_color(score: int) -> str:
    if score >= 80:
        return "#1a7f37"  # vert
    if score >= 50:
        return "#b7791f"  # orange
    return "#c0392b"  # rouge


def _extent_html(extent: Dict[str, Any]) -> str:
    if not extent:
        return "<p>Emprise non disponible.</p>"
    return (
        "<table class='kv'>"
        f"<tr><th>X min</th><td>{_e(extent.get('xmin'))}</td></tr>"
        f"<tr><th>Y min</th><td>{_e(extent.get('ymin'))}</td></tr>"
        f"<tr><th>X max</th><td>{_e(extent.get('xmax'))}</td></tr>"
        f"<tr><th>Y max</th><td>{_e(extent.get('ymax'))}</td></tr>"
        f"<tr><th>CRS</th><td>{_e(extent.get('crs'))}</td></tr>"
        "</table>"
    )


def _fields_rows(fields: List[Dict[str, Any]]) -> str:
    if not fields:
        return "<tr><td colspan='5'>Aucun champ.</td></tr>"
    rows = []
    for field in fields:
        unique = field.get("unique_count")
        unique_txt = "n/d" if unique is None else _e(unique)
        rows.append(
            "<tr>"
            f"<td>{_e(field.get('name'))}</td>"
            f"<td>{_e(field.get('type'))}</td>"
            f"<td class='num'>{_e(field.get('null_count'))}</td>"
            f"<td class='num'>{_e(field.get('null_pct'))} %</td>"
            f"<td class='num'>{unique_txt}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def _breakdown_rows(breakdown: List[Dict[str, Any]]) -> str:
    rows = []
    for item in breakdown:
        label = _CATEGORY_LABELS.get(item["category"], item["category"])
        rows.append(
            "<tr>"
            f"<td>{_e(label)}</td>"
            f"<td class='num'>{_e(item['awarded'])} / {_e(item['max'])}</td>"
            f"<td class='num'>-{_e(item['penalty'])}</td>"
            f"<td>{_e(item['detail'])}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def _warnings_html(warnings: List[str]) -> str:
    if not warnings:
        return "<p class='ok'>Aucun avertissement détecté.</p>"
    items = "\n".join(f"<li>{_e(w)}</li>" for w in warnings)
    return f"<ul class='warnings'>{items}</ul>"


def generate_html(audit: Dict[str, Any], version: str = "") -> str:
    """Retourne le rapport HTML complet et autonome."""
    layer = audit.get("layer", {})
    geometry = audit.get("geometry", {})
    score = int(audit.get("score", 0))
    color = _score_color(score)
    sampled = audit.get("sampled", False)
    scanned = audit.get("scanned_count", 0)

    sampled_note = ""
    if sampled:
        sampled_note = (
            f"<p class='note'>Analyse échantillonnée sur les {_e(scanned)} "
            "premières entités : les comptages géométriques et attributaires "
            "ne sont pas exhaustifs.</p>"
        )

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>{_e(PLUGIN_NAME)} - {_e(layer.get('name'))}</title>
<style>
  :root {{ color-scheme: light; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
         margin: 0; padding: 24px; color: #1f2933; background: #f4f6f8; }}
  .wrap {{ max-width: 960px; margin: 0 auto; background: #fff;
          border: 1px solid #e1e5ea; border-radius: 8px; padding: 28px; }}
  header {{ border-bottom: 2px solid #0e7c86; padding-bottom: 12px;
           margin-bottom: 20px; }}
  header h1 {{ margin: 0; font-size: 22px; color: #0e7c86; }}
  header .meta {{ color: #52606d; font-size: 13px; margin-top: 4px; }}
  h2 {{ font-size: 16px; margin: 26px 0 10px; color: #0e7c86;
       border-left: 4px solid #0e7c86; padding-left: 8px; }}
  .score-box {{ display: flex; align-items: center; gap: 18px; margin: 14px 0; }}
  .score-badge {{ font-size: 40px; font-weight: 700; color: #fff;
                 background: {color}; border-radius: 8px; padding: 14px 22px;
                 min-width: 120px; text-align: center; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ border: 1px solid #e1e5ea; padding: 6px 9px; text-align: left;
           vertical-align: top; }}
  th {{ background: #eef2f5; }}
  td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  table.kv th {{ width: 180px; }}
  .warnings {{ margin: 0; padding-left: 20px; }}
  .warnings li {{ color: #8a4b00; margin: 3px 0; }}
  .ok {{ color: #1a7f37; font-weight: 600; }}
  .note {{ background: #fff8e1; border: 1px solid #f0d98c; padding: 8px 12px;
          border-radius: 6px; font-size: 13px; }}
  footer {{ margin-top: 28px; border-top: 1px solid #e1e5ea; padding-top: 12px;
           color: #7b8794; font-size: 12px; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>{_e(PLUGIN_NAME)}</h1>
    <div class="meta">Version {_e(version)} &middot; Audit du {_e(audit.get('audit_timestamp'))}</div>
  </header>

  <h2>Score global de qualité</h2>
  <div class="score-box">
    <div class="score-badge">{score}<span style="font-size:16px">/100</span></div>
    <div>Score synthétique calculé de façon transparente. Le détail des
    pénalités figure dans la section « Méthodologie du score ».</div>
  </div>
  {sampled_note}

  <h2>Informations sur la couche</h2>
  <table class="kv">
    <tr><th>Nom</th><td>{_e(layer.get('name'))}</td></tr>
    <tr><th>Fournisseur</th><td>{_e(layer.get('provider'))}</td></tr>
    <tr><th>Source / URI</th><td>{_e(layer.get('source'))}</td></tr>
    <tr><th>Type géométrique</th><td>{_e(layer.get('geometry_type'))}</td></tr>
    <tr><th>Système de coordonnées</th><td>{_e(layer.get('crs'))}</td></tr>
    <tr><th>Nombre d'entités</th><td>{_e(layer.get('feature_count'))}</td></tr>
    <tr><th>Index spatial</th><td>{_e(layer.get('spatial_index'))}</td></tr>
  </table>

  <h2>Emprise géographique</h2>
  {_extent_html(layer.get('extent', {}))}

  <h2>Résultats géométriques</h2>
  <table class="kv">
    <tr><th>Géométries vides</th><td>{_e(geometry.get('empty_count'))}</td></tr>
    <tr><th>Géométries invalides</th><td>{_e(geometry.get('invalid_count'))}</td></tr>
    <tr><th>Doublons (approximatif)</th><td>{_e(geometry.get('duplicate_count'))}</td></tr>
  </table>

  <h2>Champs attributaires</h2>
  <table>
    <thead><tr><th>Champ</th><th>Type</th><th>Nb nuls</th><th>% nuls</th>
    <th>Valeurs uniques</th></tr></thead>
    <tbody>
    {_fields_rows(audit.get('fields', []))}
    </tbody>
  </table>

  <h2>Avertissements</h2>
  {_warnings_html(audit.get('warnings', []))}

  <h2>Méthodologie du score</h2>
  <p>Le score part de 100 points répartis entre six critères. Chaque critère
  applique une pénalité proportionnelle au défaut mesuré.</p>
  <table>
    <thead><tr><th>Critère</th><th>Points obtenus</th><th>Pénalité</th>
    <th>Détail</th></tr></thead>
    <tbody>
    {_breakdown_rows(audit.get('score_breakdown', []))}
    </tbody>
  </table>

  <footer>
    Rapport informatif généré par {_e(PLUGIN_NAME)}. Les analyses sont
    réalisées en lecture seule : <strong>aucune donnée source n'a été
    modifiée</strong>. Ce document ne constitue pas une certification de
    conformité.
  </footer>
</div>
</body>
</html>"""
