# Palette graphique — GeoAudit Express

Toutes les ressources visuelles sont **générées** (SVG / CSS) — aucune image
sous licence externe.

## Couleurs de marque

| Rôle | Hex | Usage |
|---|---|---|
| Brand | `#0e7c86` | teal principal (logo, en-têtes, accents) |
| Brand Dark | `#0a5b62` | dégradés, survol, bordures fortes |
| Ink | `#1f2933` | texte principal |
| Muted | `#6b7684` | texte secondaire |
| Line | `#e3e8ee` | séparateurs, bordures |
| Background | `#eef2f5` | fond de page du rapport |

## Couleurs de score (classes qualité)

| Classe | Seuil | Hex |
|---|---|---|
| Excellent | ≥ 80 | `#1a7f37` |
| Bon | 60–79 | `#2f855a` |
| Moyen | 40–59 | `#b7791f` |
| Faible | 0–39 | `#c0392b` |

Ces seuils sont définis dans `geoaudit_express/audit_engine.py`
(`GRADE_THRESHOLDS`) — source unique partagée par l'interface et le rapport HTML.

## Ressources

- `logo.svg` — marque carrée (128×128).
- `favicon.svg` — icône réduite (32×32).
- `banner.svg` — bannière large (1280×320).
- `icon.png` (dans `geoaudit_express/`) — icône QGIS 64×64, générée.

## Typographie

Police système : `Segoe UI, -apple-system, Roboto, Arial, sans-serif`
(aucune police web distante).
