# -*- coding: utf-8 -*-
"""Intégration QGIS de GeoAudit Express.

Responsabilité limitée au cycle de vie du plugin : ajout de l'action dans
l'interface, ouverture/fermeture du panneau, journalisation. Aucune logique
d'audit ni de rapport ici (voir ``audit_engine`` et ``report_generator``).
"""

from __future__ import annotations

import os
from typing import Optional

from qgis.core import Qgis, QgsMessageLog
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction

from .ui.geoaudit_dockwidget import GeoAuditDockWidget

PLUGIN_DIR = os.path.dirname(__file__)
LOG_TAG = "GeoAudit Express"


class GeoAuditExpress:
    """Plugin principal enregistré auprès de QGIS."""

    def __init__(self, iface):
        self.iface = iface
        self.action: Optional[QAction] = None
        self.dock: Optional[GeoAuditDockWidget] = None
        self.menu = "&GeoAudit Express"

    # -- Cycle de vie QGIS ------------------------------------------------
    def initGui(self):  # noqa: N802 (API QGIS)
        icon_path = os.path.join(PLUGIN_DIR, "icon.png")
        icon = QIcon(icon_path) if os.path.exists(icon_path) else QIcon()
        self.action = QAction(icon, "GeoAudit Express", self.iface.mainWindow())
        self.action.setToolTip("Auditer la qualité de la couche active")
        self.action.setCheckable(True)
        self.action.triggered.connect(self.toggle_dock)

        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToVectorMenu(self.menu, self.action)
        QgsMessageLog.logMessage("Plugin initialisé.", LOG_TAG, Qgis.Info)

    def unload(self):
        if self.dock is not None:
            self.iface.removeDockWidget(self.dock)
            self.dock.deleteLater()
            self.dock = None
        if self.action is not None:
            self.iface.removeToolBarIcon(self.action)
            self.iface.removePluginVectorMenu(self.menu, self.action)
            self.action = None
        QgsMessageLog.logMessage("Plugin déchargé.", LOG_TAG, Qgis.Info)

    # -- Panneau ----------------------------------------------------------
    def toggle_dock(self, checked: bool):
        if self.dock is None:
            self.dock = GeoAuditDockWidget(self.iface)
            self.dock.closingPlugin.connect(self._on_dock_closed)
            self.iface.addDockWidget(Qt.RightDockWidgetArea, self.dock)
        self.dock.setVisible(checked)
        if checked:
            self.dock.refresh_layers()

    def _on_dock_closed(self):
        if self.action is not None:
            self.action.setChecked(False)
