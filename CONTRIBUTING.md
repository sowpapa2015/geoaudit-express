# Contribuer à GeoAudit Express

Merci de votre intérêt. Ce projet suit un périmètre volontairement resserré :
**diagnostic de qualité en lecture seule**. Les propositions élargissant ce
périmètre (correction automatique, écriture sur les données, réseau, base de
données, télémétrie) sortent du cadre du MVP et ne seront pas retenues en l'état.

## Principes

- **Lecture seule** : aucune modification de la donnée source, jamais.
- **Hors ligne** : aucun accès réseau, aucune dépendance à un service web.
- **Séparation des responsabilités** : la logique métier reste dans
  `audit_engine.py` / `report_generator.py`, l'interface dans `ui/`.
  Le moteur et le rapport doivent rester **importables et testables sans QGIS**.
- **Pas de fallback silencieux** : une erreur explicite vaut mieux qu'une valeur
  inventée. Aucune exception silencieusement ignorée.

## Style de code

- Python 3.11+, typage lorsque pertinent, docstrings utiles, fonctions courtes.
- Messages utilisateur en français.
- Journalisation via le système de messages QGIS (`QgsMessageLog`).
- Aucun secret, aucun chemin local codé en dur, aucun `eval`/`exec`, aucune
  commande système.

## Tests

Avant toute proposition :

```bash
# Tests purs (sans QGIS)
python -m unittest tests.test_scoring tests.test_report

# Tests moteur (avec le Python de QGIS)
"C:\Program Files\QGIS 3.44.9\bin\python-qgis-ltr.bat" -m unittest tests.test_engine
```

Toute évolution du moteur ou du score doit être accompagnée de tests.

## Processus

1. Créer une branche depuis `main` (`feature/...` ou `fix/...`).
2. Committer par unités logiques, messages clairs (style *Conventional Commits*).
3. Ouvrir une *pull request* décrivant le changement et son impact sur le score.

## Signaler un bug

Ouvrir une *issue* avec : version de QGIS, système, type de couche/fournisseur,
étapes de reproduction, message d'erreur (onglet *Journal* → `GeoAudit Express`).
