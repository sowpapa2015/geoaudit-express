# -*- coding: utf-8 -*-
"""GeoAudit Express - point d'entrée du plugin QGIS."""


def classFactory(iface):  # noqa: N802 (nom imposé par l'API QGIS)
    """Instancie le plugin. Appelé par QGIS au chargement.

    :param iface: interface QGIS (qgis.gui.QgisInterface)
    """
    from .geoaudit_express import GeoAuditExpress

    return GeoAuditExpress(iface)
