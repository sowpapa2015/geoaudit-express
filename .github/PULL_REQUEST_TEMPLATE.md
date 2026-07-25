# Pull Request

## Description

<!-- Que fait cette PR ? Quel problème résout-elle ? -->

## Type de changement

- [ ] Correction de bug (non cassant)
- [ ] Nouvelle fonctionnalité (dans le périmètre « diagnostic lecture seule »)
- [ ] Documentation
- [ ] Refactoring / qualité (sans changement de comportement)

## Impact sur le score / la sortie du moteur

<!-- Décrire tout changement des structures de sortie ou du calcul du score. -->

## Liste de contrôle

- [ ] Les tests purs passent : `python -m unittest tests.test_scoring tests.test_report`
- [ ] Les tests moteur passent sous QGIS (si applicable)
- [ ] `ruff check .` ne remonte aucune erreur
- [ ] Aucune écriture sur les données source (lecture seule préservée)
- [ ] Aucun accès réseau, aucun secret, aucun chemin local codé en dur
- [ ] Documentation / CHANGELOG mis à jour si nécessaire
