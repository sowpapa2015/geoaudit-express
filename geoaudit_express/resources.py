# -*- coding: utf-8 -*-
"""Chargement des ressources Qt de GeoAudit Express.

Le plugin charge son icône directement depuis ``icon.png`` (chemin fichier),
ce qui évite toute dépendance à ``pyrcc5`` pour l'exécution.

Ce module reste néanmoins fourni pour compatibilité : s'il existe une version
compilée de ``resources.qrc`` (générée via ``pyrcc5 resources.qrc -o
resources_rc.py``), elle est chargée ici. En son absence, l'import est
silencieusement ignoré et le plugin fonctionne normalement via le chemin
fichier.

Compilation manuelle (optionnelle) :
    pyrcc5 resources.qrc -o resources_rc.py
"""

try:  # pragma: no cover - ressource compilée optionnelle
    from . import resources_rc  # noqa: F401
except ImportError:  # pragma: no cover
    resources_rc = None
