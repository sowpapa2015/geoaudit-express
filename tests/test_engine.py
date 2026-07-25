"""Tests d'intégration du moteur d'audit.

CES TESTS NÉCESSITENT UN ENVIRONNEMENT QGIS (module ``qgis`` importable).
Ils sont automatiquement ignorés (``skip``) si QGIS n'est pas disponible.

Exécution recommandée avec le Python de QGIS :
    "C:\\Program Files\\QGIS 3.44.9\\bin\\python-qgis-ltr.bat" -m unittest tests.test_engine
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from qgis.core import (
        QgsApplication,
        QgsCoordinateTransformContext,
        QgsFeature,
        QgsGeometry,
        QgsVectorFileWriter,
        QgsVectorLayer,
    )
    HAS_QGIS = True
except ImportError:
    HAS_QGIS = False

if HAS_QGIS:
    from geoaudit_express.audit_engine import LayerAuditEngine

_QGS_APP = None


def setUpModule():  # noqa: N802
    global _QGS_APP
    if HAS_QGIS and QgsApplication.instance() is None:
        _QGS_APP = QgsApplication([], False)
        _QGS_APP.initQgis()


def tearDownModule():  # noqa: N802
    global _QGS_APP
    if _QGS_APP is not None:
        _QGS_APP.exitQgis()
        _QGS_APP = None


def _make_layer(definition="Point?crs=EPSG:4326&field=id:integer&field=name:string"):
    return QgsVectorLayer(definition, "test", "memory")


def _add(layer, wkt, attrs):
    feat = QgsFeature(layer.fields())
    feat.setAttributes(attrs)
    if wkt is not None:
        feat.setGeometry(QgsGeometry.fromWkt(wkt))
    layer.dataProvider().addFeatures([feat])


def _write_gpkg():
    """Écrit un GeoPackage temporaire de 3 points et retourne son chemin."""
    mem = _make_layer("Point?crs=EPSG:4326&field=id:integer&field=name:string")
    for i in range(3):
        _add(mem, f"POINT({i} {i})", [i, f"n{i}"])
    fd, path = tempfile.mkstemp(suffix=".gpkg")
    os.close(fd)
    os.remove(path)  # QgsVectorFileWriter crée le fichier
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = "GPKG"
    options.layerName = "pts"
    QgsVectorFileWriter.writeAsVectorFormatV3(
        mem, path, QgsCoordinateTransformContext(), options
    )
    return path


@unittest.skipUnless(HAS_QGIS, "QGIS non disponible dans cet environnement")
class TestEngine(unittest.TestCase):
    def setUp(self):
        self.engine = LayerAuditEngine()

    def test_empty_layer(self):
        layer = _make_layer()
        audit = self.engine.audit_layer(layer)
        self.assertEqual(audit["layer"]["feature_count"], 0)
        self.assertTrue(any("sans entité" in w for w in audit["warnings"]))
        self.assertIsInstance(audit["score"], int)

    def test_valid_geometries(self):
        layer = _make_layer()
        _add(layer, "POINT(1 1)", [1, "a"])
        _add(layer, "POINT(2 2)", [2, "b"])
        audit = self.engine.audit_layer(layer)
        self.assertEqual(audit["layer"]["feature_count"], 2)
        self.assertEqual(audit["geometry"]["invalid_count"], 0)
        self.assertEqual(audit["geometry"]["empty_count"], 0)

    def test_empty_geometry_detected(self):
        layer = _make_layer()
        _add(layer, "POINT(1 1)", [1, "a"])
        _add(layer, None, [2, "b"])  # géométrie absente
        audit = self.engine.audit_layer(layer)
        self.assertGreaterEqual(audit["geometry"]["empty_count"], 1)

    def test_invalid_geometry_detected(self):
        layer = _make_layer("Polygon?crs=EPSG:4326&field=id:integer")
        _add(layer, "POLYGON((0 0, 1 1, 1 0, 0 1, 0 0))", [1])  # nœud papillon
        audit = self.engine.audit_layer(layer)
        self.assertGreaterEqual(audit["geometry"]["invalid_count"], 1)

    def test_field_without_null(self):
        layer = _make_layer()
        _add(layer, "POINT(1 1)", [1, "a"])
        _add(layer, "POINT(2 2)", [2, "b"])
        audit = self.engine.audit_layer(layer)
        id_field = next(f for f in audit["fields"] if f["name"] == "id")
        self.assertEqual(id_field["null_count"], 0)
        self.assertEqual(id_field["null_pct"], 0.0)

    def test_field_partially_null(self):
        layer = _make_layer()
        _add(layer, "POINT(1 1)", [1, "a"])
        _add(layer, "POINT(2 2)", [2, None])  # name manquant
        audit = self.engine.audit_layer(layer)
        name_field = next(f for f in audit["fields"] if f["name"] == "name")
        self.assertEqual(name_field["null_count"], 1)
        self.assertAlmostEqual(name_field["null_pct"], 50.0, places=1)

    def test_result_is_json_serializable(self):
        # Nom de champ accentué : vérifie l'encodage ET la sérialisation.
        # (Le moteur n'expose jamais les VALEURS attributaires brutes, seulement
        # des comptages : c'est volontaire — aucune donnée source n'est fuitée.)
        import json
        layer = _make_layer("Point?crs=EPSG:4326&field=libellé:string")
        _add(layer, "POINT(1 1)", ["éàù"])
        audit = self.engine.audit_layer(layer)
        payload = json.dumps(audit, ensure_ascii=False)
        self.assertIn("libellé", payload)
        # Round-trip complet sans perte.
        self.assertEqual(json.loads(payload)["score"], audit["score"])

    def test_duplicate_geometries_detected(self):
        layer = _make_layer()
        _add(layer, "POINT(1 1)", [1, "a"])
        _add(layer, "POINT(1 1)", [2, "b"])  # géométrie identique
        _add(layer, "POINT(2 2)", [3, "c"])
        audit = self.engine.audit_layer(layer)
        self.assertGreaterEqual(audit["geometry"]["duplicate_count"], 1)

    def test_sampled_flag_on_large_layer(self):
        # scan_limit bas pour simuler une couche volumineuse sans coût réel.
        engine = LayerAuditEngine(scan_limit=2)
        layer = _make_layer()
        for i in range(5):
            _add(layer, f"POINT({i} {i})", [i, "x"])
        audit = engine.audit_layer(layer)
        self.assertTrue(audit["sampled"])
        self.assertEqual(audit["scanned_count"], 2)
        self.assertTrue(any("échantillonn" in w for w in audit["warnings"]))

    def test_unique_max_truncation(self):
        engine = LayerAuditEngine(unique_max=1)
        layer = _make_layer()
        for i in range(3):
            _add(layer, f"POINT({i} {i})", [i, f"val{i}"])  # 3 valeurs distinctes
        audit = engine.audit_layer(layer)
        name_field = next(f for f in audit["fields"] if f["name"] == "name")
        self.assertTrue(name_field["unique_truncated"])
        self.assertEqual(name_field["unique_count"], ">= 1")

    def test_geopackage_audit_and_public_source(self):
        gpkg = _write_gpkg()
        layer = QgsVectorLayer(f"{gpkg}|layername=pts", "gpkg", "ogr")
        self.assertTrue(layer.isValid())
        audit = self.engine.audit_layer(layer)
        self.assertEqual(audit["layer"]["provider"], "ogr")
        self.assertEqual(audit["layer"]["feature_count"], 3)
        # La source exposée est EXACTEMENT publicSource() (accesseur QGIS qui
        # masque les identifiants de connexion) — jamais source() brute.
        self.assertEqual(audit["layer"]["source"], layer.publicSource())
        self.assertTrue(audit["layer"]["source"])

    def test_read_only_no_source_mutation(self):
        gpkg = _write_gpkg()
        size_before = os.path.getsize(gpkg)
        mtime_before = os.path.getmtime(gpkg)
        layer = QgsVectorLayer(f"{gpkg}|layername=pts", "gpkg", "ogr")
        count_before = layer.featureCount()
        self.engine.audit_layer(layer)
        del layer
        self.assertEqual(os.path.getsize(gpkg), size_before)
        self.assertEqual(os.path.getmtime(gpkg), mtime_before)
        # Recharge indépendante : le nombre d'entités n'a pas bougé.
        reloaded = QgsVectorLayer(f"{gpkg}|layername=pts", "check", "ogr")
        self.assertEqual(reloaded.featureCount(), count_before)


if __name__ == "__main__":
    unittest.main()
