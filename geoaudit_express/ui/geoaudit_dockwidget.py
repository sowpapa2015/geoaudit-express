"""Panneau latéral (QDockWidget) de GeoAudit Express.

Construit l'interface en code (pas de fichier .ui) et orchestre les appels
au moteur d'audit et au générateur de rapport. Toute la logique métier reste
dans ``audit_engine`` / ``report_generator`` ; ce module ne fait que présenter
les résultats et gérer les interactions utilisateur.
"""

from __future__ import annotations

import os
import tempfile
from typing import Any

from qgis.core import (
    Qgis,
    QgsApplication,
    QgsMessageLog,
    QgsProject,
    QgsVectorLayer,
)
from qgis.PyQt.QtCore import Qt, QUrl, pyqtSignal
from qgis.PyQt.QtGui import QDesktopServices
from qgis.PyQt.QtWidgets import (
    QApplication,
    QComboBox,
    QDockWidget,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ..audit_engine import LayerAuditEngine, build_text_summary, quality_grade
from ..report_generator import generate_html

LOG_TAG = "GeoAudit Express"


def _plugin_version() -> str:
    """Lit la version depuis metadata.txt (sans dépendance externe)."""
    meta = os.path.join(os.path.dirname(os.path.dirname(__file__)), "metadata.txt")
    try:
        with open(meta, encoding="utf-8") as handle:
            for line in handle:
                if line.strip().startswith("version="):
                    return line.split("=", 1)[1].strip()
    except OSError:
        pass
    return "0.1.0"


class GeoAuditDockWidget(QDockWidget):
    """Interface d'audit d'une couche vectorielle."""

    closingPlugin = pyqtSignal()

    def __init__(self, iface, parent=None):
        super().__init__("GeoAudit Express", parent)
        self.iface = iface
        self.engine = LayerAuditEngine()
        self.version = _plugin_version()
        self._last_audit: dict[str, Any] | None = None
        self.setObjectName("GeoAuditExpressDock")
        self._build_ui()

    # -- Construction de l'interface -------------------------------------
    def _build_ui(self):
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(8, 8, 8, 8)

        layout.addWidget(QLabel("Couche vectorielle à auditer :"))
        self.layer_combo = QComboBox()
        layout.addWidget(self.layer_combo)

        self.analyze_btn = QPushButton("Analyser la couche")
        self.analyze_btn.clicked.connect(self.run_audit)
        layout.addWidget(self.analyze_btn)

        self.progress = QProgressBar()
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        self.score_label = QLabel("Score : -")
        self.score_label.setAlignment(Qt.AlignCenter)
        self.score_label.setStyleSheet(
            "font-size: 22px; font-weight: bold; padding: 6px;"
        )
        layout.addWidget(self.score_label)

        self.grade_label = QLabel("")
        self.grade_label.setAlignment(Qt.AlignCenter)
        self.grade_label.setVisible(False)
        layout.addWidget(self.grade_label)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Élément", "Valeur"])
        self.tree.setColumnWidth(0, 220)
        layout.addWidget(self.tree, stretch=1)

        buttons = QHBoxLayout()
        self.export_btn = QPushButton("Exporter le rapport HTML")
        self.export_btn.clicked.connect(self.export_html)
        self.export_btn.setEnabled(False)
        buttons.addWidget(self.export_btn)

        self.copy_btn = QPushButton("Copier le résumé")
        self.copy_btn.clicked.connect(self.copy_summary)
        self.copy_btn.setEnabled(False)
        buttons.addWidget(self.copy_btn)
        layout.addLayout(buttons)

        self.close_btn = QPushButton("Fermer")
        self.close_btn.clicked.connect(self.close)
        layout.addWidget(self.close_btn)

        self.setWidget(container)
        self.refresh_layers()

    # -- Gestion des couches ---------------------------------------------
    def refresh_layers(self):
        """Recharge la liste des couches vectorielles du projet."""
        current = self.layer_combo.currentData()
        self.layer_combo.blockSignals(True)
        self.layer_combo.clear()
        for layer in QgsProject.instance().mapLayers().values():
            # isinstance : robuste et stable de QGIS 3.34 à QGIS 4
            # (évite QgsMapLayerType, déprécié).
            if isinstance(layer, QgsVectorLayer):
                self.layer_combo.addItem(layer.name(), layer.id())
        # Restaure la sélection précédente si elle existe encore.
        if current is not None:
            idx = self.layer_combo.findData(current)
            if idx >= 0:
                self.layer_combo.setCurrentIndex(idx)
        self.layer_combo.blockSignals(False)

    def _selected_layer(self):
        layer_id = self.layer_combo.currentData()
        if layer_id is None:
            return None
        return QgsProject.instance().mapLayer(layer_id)

    # -- Audit ------------------------------------------------------------
    def run_audit(self):
        layer = self._selected_layer()
        if layer is None:
            self._notify("Sélectionnez une couche vectorielle.", Qgis.MessageLevel.Warning)
            return

        self.analyze_btn.setEnabled(False)
        self.export_btn.setEnabled(False)
        self.copy_btn.setEnabled(False)
        self.progress.setValue(0)
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            audit = self.engine.audit_layer(layer, progress_callback=self._on_progress)
            self._last_audit = audit
            self._display(audit)
            self.export_btn.setEnabled(True)
            self.copy_btn.setEnabled(True)
            self._notify(
                f"Audit terminé : score {audit['score']}/100.", Qgis.MessageLevel.Success
            )
        except Exception as exc:  # présentation propre de l'erreur
            QgsMessageLog.logMessage(f"Erreur d'audit : {exc}", LOG_TAG, Qgis.MessageLevel.Critical)
            self.score_label.setText("Score : erreur")
            self._notify(f"Échec de l'audit : {exc}", Qgis.MessageLevel.Critical)
        finally:
            QApplication.restoreOverrideCursor()
            self.analyze_btn.setEnabled(True)

    def _on_progress(self, pct: int):
        self.progress.setValue(pct)
        # Maintient l'interface réactive pendant l'analyse synchrone.
        QApplication.processEvents()

    # -- Affichage des résultats -----------------------------------------
    def _display(self, audit: dict[str, Any]):
        self.tree.clear()
        score = audit.get("score", 0)
        grade = quality_grade(score)
        self.score_label.setText(f"Score : {score}/100")
        self.score_label.setStyleSheet(
            f"font-size: 22px; font-weight: bold; padding: 6px; color: {grade['color']};"
        )
        self.grade_label.setText(grade["label"])
        self.grade_label.setVisible(True)
        self.grade_label.setStyleSheet(
            "font-size: 13px; font-weight: bold; color: #fff; padding: 3px 10px; "
            f"border-radius: 10px; background: {grade['color']};"
        )

        layer = audit.get("layer", {})
        node_layer = self._add_node("Couche")
        for label, key in (
            ("Nom", "name"),
            ("Fournisseur", "provider"),
            ("Source", "source"),
            ("Type géométrique", "geometry_type"),
            ("CRS", "crs"),
            ("Nombre d'entités", "feature_count"),
            ("Index spatial", "spatial_index"),
        ):
            self._add_leaf(node_layer, label, layer.get(key, ""))

        geometry = audit.get("geometry", {})
        node_geom = self._add_node("Géométrie")
        self._add_leaf(node_geom, "Géométries vides", geometry.get("empty_count", 0))
        self._add_leaf(node_geom, "Géométries invalides", geometry.get("invalid_count", 0))
        self._add_leaf(node_geom, "Doublons (approx.)", geometry.get("duplicate_count", 0))

        node_fields = self._add_node(f"Champs ({len(audit.get('fields', []))})")
        for field in audit.get("fields", []):
            item = QTreeWidgetItem(node_fields, [field.get("name", ""), field.get("type", "")])
            self._add_leaf(item, "Valeurs nulles",
                           f"{field.get('null_count', 0)} ({field.get('null_pct', 0)} %)")
            self._add_leaf(item, "Valeurs uniques", field.get("unique_count"))

        warnings = audit.get("warnings", [])
        node_warn = self._add_node(f"Avertissements ({len(warnings)})")
        if warnings:
            for warning in warnings:
                QTreeWidgetItem(node_warn, [warning, ""])
        else:
            QTreeWidgetItem(node_warn, ["Aucun", ""])

        node_score = self._add_node("Détail du score")
        for item in audit.get("score_breakdown", []):
            QTreeWidgetItem(
                node_score,
                [item.get("detail", ""), f"{item.get('awarded')}/{item.get('max')}"],
            )

        node_layer.setExpanded(True)
        node_geom.setExpanded(True)
        node_warn.setExpanded(True)

    def _add_node(self, label: str) -> QTreeWidgetItem:
        node = QTreeWidgetItem(self.tree, [label, ""])
        return node

    def _add_leaf(self, parent: QTreeWidgetItem, label: str, value: Any):
        text = "n/d" if value is None else str(value)
        QTreeWidgetItem(parent, [label, text])

    # -- Export / copie ---------------------------------------------------
    def export_html(self):
        if self._last_audit is None:
            return
        layer_name = self._last_audit.get("layer", {}).get("name", "couche")
        default_name = f"audit_{layer_name}.html"
        default_name = "".join(c if c.isalnum() or c in "._-" else "_" for c in default_name)
        path, _ = QFileDialog.getSaveFileName(
            self, "Exporter le rapport HTML",
            os.path.join(tempfile.gettempdir(), default_name),
            "Fichiers HTML (*.html)",
        )
        if not path:
            return
        try:
            html = generate_html(self._last_audit, version=self.version)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(html)
            self._notify(f"Rapport exporté : {path}", Qgis.MessageLevel.Success)
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))
        except OSError as exc:
            QgsMessageLog.logMessage(f"Export impossible : {exc}", LOG_TAG, Qgis.MessageLevel.Critical)
            self._notify(f"Export impossible : {exc}", Qgis.MessageLevel.Critical)

    def copy_summary(self):
        if self._last_audit is None:
            return
        summary = build_text_summary(self._last_audit)
        QgsApplication.clipboard().setText(summary)
        self._notify("Résumé copié dans le presse-papiers.", Qgis.MessageLevel.Info)

    # -- Utilitaires ------------------------------------------------------
    def _notify(self, message: str, level=Qgis.MessageLevel.Info):
        self.iface.messageBar().pushMessage("GeoAudit Express", message, level=level, duration=5)

    def closeEvent(self, event):  # noqa: N802 (API Qt)
        self.closingPlugin.emit()
        event.accept()
