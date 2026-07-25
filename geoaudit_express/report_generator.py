# -*- coding: utf-8 -*-
"""Génération du rapport HTML d'audit (hors ligne, CSS embarqué).

Module pur : aucune dépendance à QGIS ni au réseau. Prend en entrée le
dictionnaire produit par :class:`audit_engine.LayerAuditEngine` et retourne
une chaîne HTML autonome, ouvrable dans n'importe quel navigateur.

Aucune ressource distante, aucun script : le rapport est intégralement
auto-porté (CSS en ligne uniquement) et peut être transmis tel quel.
"""

from __future__ import annotations

from html import escape
from typing import Any, Dict, List

from .audit_engine import quality_grade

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


def _extent_html(extent: Dict[str, Any]) -> str:
    if not extent:
        return "<p class='muted'>Emprise non disponible.</p>"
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
        return "<tr><td colspan='5' class='muted'>Aucun champ.</td></tr>"
    rows = []
    for field in fields:
        unique = field.get("unique_count")
        unique_txt = "n/d" if unique is None else _e(unique)
        pct = field.get("null_pct", 0) or 0
        pct_class = "bad" if pct >= 50 else "warn" if pct > 0 else "good"
        rows.append(
            "<tr>"
            f"<td class='mono'>{_e(field.get('name'))}</td>"
            f"<td>{_e(field.get('type'))}</td>"
            f"<td class='num'>{_e(field.get('null_count'))}</td>"
            f"<td class='num {pct_class}'>{_e(pct)}&nbsp;%</td>"
            f"<td class='num'>{unique_txt}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def _breakdown_rows(breakdown: List[Dict[str, Any]]) -> str:
    rows = []
    for item in breakdown:
        label = _CATEGORY_LABELS.get(item["category"], item["category"])
        penalty = item["penalty"]
        pcls = "bad" if penalty > 0 else "good"
        rows.append(
            "<tr>"
            f"<td>{_e(label)}</td>"
            f"<td class='num'>{_e(item['awarded'])} / {_e(item['max'])}</td>"
            f"<td class='num {pcls}'>-{_e(penalty)}</td>"
            f"<td class='muted'>{_e(item['detail'])}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def _warnings_html(warnings: List[str]) -> str:
    if not warnings:
        return "<p class='good'>&#10003; Aucun avertissement détecté.</p>"
    items = "\n".join(f"<li>{_e(w)}</li>" for w in warnings)
    return f"<ul class='warnings'>{items}</ul>"


def _stat_cards(audit: Dict[str, Any]) -> str:
    """Résumé exécutif sous forme de cartes chiffrées."""
    layer = audit.get("layer", {})
    geometry = audit.get("geometry", {})
    fields = audit.get("fields", [])
    warnings = audit.get("warnings", [])
    cards = [
        ("Entités", layer.get("feature_count", 0), "neutral"),
        ("Champs", len(fields), "neutral"),
        ("Géom. invalides", geometry.get("invalid_count", 0),
         "bad" if geometry.get("invalid_count", 0) else "good"),
        ("Géom. vides", geometry.get("empty_count", 0),
         "bad" if geometry.get("empty_count", 0) else "good"),
        ("Doublons", geometry.get("duplicate_count", 0),
         "warn" if geometry.get("duplicate_count", 0) else "good"),
        ("Avertissements", len(warnings),
         "warn" if warnings else "good"),
    ]
    html = []
    for label, value, tone in cards:
        html.append(
            f"<div class='card {tone}'><div class='card-val'>{_e(value)}</div>"
            f"<div class='card-lbl'>{_e(label)}</div></div>"
        )
    return "<div class='cards'>" + "".join(html) + "</div>"


def generate_html(audit: Dict[str, Any], version: str = "") -> str:
    """Retourne le rapport HTML complet et autonome."""
    layer = audit.get("layer", {})
    geometry = audit.get("geometry", {})
    score = int(audit.get("score", 0))
    grade = quality_grade(score)
    color = grade["color"]
    sampled = audit.get("sampled", False)
    scanned = audit.get("scanned_count", 0)

    sampled_note = ""
    if sampled:
        sampled_note = (
            f"<p class='note'>&#9888; Analyse échantillonnée sur les "
            f"{_e(scanned)} premières entités : les comptages géométriques et "
            "attributaires ne sont pas exhaustifs.</p>"
        )

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_e(PLUGIN_NAME)} - {_e(layer.get('name'))}</title>
<style>
  :root {{ color-scheme: light; --brand:#0e7c86; --brand-dark:#0a5b62;
           --ink:#1f2933; --muted:#6b7684; --line:#e3e8ee; --bg:#eef2f5; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
         margin: 0; padding: 24px; color: var(--ink); background: var(--bg); }}
  .wrap {{ max-width: 980px; margin: 0 auto; background: #fff;
          border-radius: 12px; overflow: hidden;
          box-shadow: 0 6px 24px rgba(15,40,50,.10); }}
  header {{ background: linear-gradient(135deg, var(--brand), var(--brand-dark));
           color: #fff; padding: 26px 32px; }}
  .brand {{ display: flex; align-items: center; gap: 14px; }}
  .logo {{ width: 44px; height: 44px; border-radius: 10px; background: #fff;
          position: relative; flex: none; }}
  .logo::before {{ content: ""; position: absolute; width: 18px; height: 18px;
          border: 4px solid var(--brand); border-radius: 50%;
          left: 8px; top: 8px; }}
  .logo::after {{ content: ""; position: absolute; width: 12px; height: 4px;
          background: var(--brand); transform: rotate(45deg);
          left: 24px; top: 27px; border-radius: 2px; }}
  header h1 {{ margin: 0; font-size: 22px; letter-spacing: .2px; }}
  header .sub {{ opacity: .9; font-size: 13px; margin-top: 2px; }}
  main {{ padding: 8px 32px 32px; }}
  h2 {{ font-size: 15px; text-transform: uppercase; letter-spacing: .6px;
       margin: 30px 0 12px; color: var(--brand-dark);
       border-bottom: 2px solid var(--line); padding-bottom: 6px; }}
  .hero {{ display: flex; align-items: center; gap: 24px; margin-top: 22px;
          flex-wrap: wrap; }}
  .score-ring {{ width: 132px; height: 132px; border-radius: 50%; flex: none;
          background: conic-gradient({color} calc({score}*1%), var(--line) 0);
          display: flex; align-items: center; justify-content: center; }}
  .score-ring .inner {{ width: 104px; height: 104px; border-radius: 50%;
          background: #fff; display: flex; flex-direction: column;
          align-items: center; justify-content: center; }}
  .score-ring .val {{ font-size: 34px; font-weight: 800; color: {color};
          line-height: 1; }}
  .score-ring .max {{ font-size: 12px; color: var(--muted); }}
  .grade {{ display: inline-block; color: #fff; background: {color};
          font-weight: 700; font-size: 14px; padding: 5px 14px;
          border-radius: 20px; }}
  .hero-text {{ flex: 1; min-width: 240px; }}
  .cards {{ display: grid; grid-template-columns: repeat(auto-fit,minmax(130px,1fr));
          gap: 12px; margin-top: 16px; }}
  .card {{ border: 1px solid var(--line); border-radius: 10px; padding: 14px;
          text-align: center; }}
  .card-val {{ font-size: 26px; font-weight: 800; }}
  .card-lbl {{ font-size: 12px; color: var(--muted); margin-top: 2px; }}
  .card.good .card-val {{ color: #1a7f37; }}
  .card.bad .card-val {{ color: #c0392b; }}
  .card.warn .card-val {{ color: #b7791f; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ border-bottom: 1px solid var(--line); padding: 8px 10px;
           text-align: left; vertical-align: top; }}
  thead th {{ background: #f5f8fa; color: var(--brand-dark);
             text-transform: uppercase; font-size: 11px; letter-spacing: .5px; }}
  tbody tr:nth-child(even) {{ background: #fafcfd; }}
  td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  td.mono {{ font-family: "Consolas", monospace; }}
  table.kv th {{ width: 200px; background: #f5f8fa; }}
  .good {{ color: #1a7f37; }} .bad {{ color: #c0392b; }} .warn {{ color: #b7791f; }}
  .muted {{ color: var(--muted); }}
  .warnings {{ margin: 0; padding-left: 20px; }}
  .warnings li {{ color: #8a4b00; margin: 4px 0; }}
  .note {{ background: #fff8e1; border: 1px solid #f0d98c; padding: 10px 14px;
          border-radius: 8px; font-size: 13px; margin-top: 14px; }}
  footer {{ background: #f5f8fa; color: var(--muted); font-size: 12px;
           padding: 16px 32px; border-top: 1px solid var(--line); }}
  footer strong {{ color: var(--ink); }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div class="brand">
      <div class="logo" aria-hidden="true"></div>
      <div>
        <h1>{_e(PLUGIN_NAME)}</h1>
        <div class="sub">Rapport d'audit qualité &middot; version {_e(version)}
        &middot; {_e(audit.get('audit_timestamp'))}</div>
      </div>
    </div>
  </header>
  <main>
    <div class="hero">
      <div class="score-ring">
        <div class="inner">
          <div class="val">{score}</div>
          <div class="max">/ 100</div>
        </div>
      </div>
      <div class="hero-text">
        <span class="grade">{_e(grade['label'])}</span>
        <p style="margin:10px 0 0">Score synthétique de qualité de la couche
        <strong>{_e(layer.get('name'))}</strong> ({_e(layer.get('geometry_type'))},
        {_e(layer.get('crs'))}). Le détail des pénalités figure dans la section
        « Méthodologie du score ».</p>
      </div>
    </div>
    {sampled_note}

    <h2>Résumé exécutif</h2>
    {_stat_cards(audit)}

    <h2>Informations sur la couche</h2>
    <table class="kv">
      <tr><th>Nom</th><td>{_e(layer.get('name'))}</td></tr>
      <tr><th>Fournisseur</th><td>{_e(layer.get('provider'))}</td></tr>
      <tr><th>Source / URI</th><td class="mono">{_e(layer.get('source'))}</td></tr>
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
    <p class="muted">Le score part de 100 points répartis entre six critères.
    Chaque critère applique une pénalité proportionnelle au défaut mesuré.</p>
    <table>
      <thead><tr><th>Critère</th><th>Points obtenus</th><th>Pénalité</th>
      <th>Détail</th></tr></thead>
      <tbody>
      {_breakdown_rows(audit.get('score_breakdown', []))}
      </tbody>
    </table>
  </main>
  <footer>
    Rapport informatif généré par <strong>{_e(PLUGIN_NAME)}</strong>
    version {_e(version)}. Les analyses sont réalisées en lecture seule :
    <strong>aucune donnée source n'a été modifiée</strong>. Ce document ne
    constitue pas une certification de conformité.
  </footer>
</div>
</body>
</html>"""
