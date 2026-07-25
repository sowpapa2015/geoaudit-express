# -*- coding: utf-8 -*-
"""Tests du générateur de rapport HTML et du résumé (purs, sans QGIS)."""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from geoaudit_express.audit_engine import build_text_summary  # noqa: E402
from geoaudit_express.report_generator import generate_html  # noqa: E402


def _sample_audit():
    return {
        "layer": {
            "name": "Parcelles cadastrées",
            "provider": "ogr",
            "source": "/data/parcelles.gpkg|layername=parcelles",
            "geometry_type": "Polygon",
            "crs": "EPSG:2154 - RGF93 / Lambert-93",
            "feature_count": 1200,
            "extent": {"xmin": 0.0, "ymin": 0.0, "xmax": 10.0, "ymax": 10.0,
                       "crs": "EPSG:2154"},
            "spatial_index": "présent",
        },
        "geometry": {"empty_count": 1, "invalid_count": 2, "duplicate_count": 3,
                     "duplicate_approximate": False},
        "fields": [
            {"name": "Libellé_élévation", "type": "String", "null_count": 5,
             "null_pct": 0.42, "unique_count": 40, "unique_truncated": False},
            {"name": "Réf_cadastrale", "type": "Integer", "null_count": 0,
             "null_pct": 0.0, "unique_count": ">= 10000", "unique_truncated": True},
        ],
        "warnings": ["2 géométrie(s) invalide(s) détectée(s).",
                     "Caractères accentués : éàùç préservés."],
        "score": 87,
        "score_breakdown": [
            {"category": "geometry_validity", "max": 30, "awarded": 30,
             "penalty": 0, "detail": "2/1200 géométries invalides."},
            {"category": "crs_defined", "max": 10, "awarded": 10, "penalty": 0,
             "detail": "CRS valide défini."},
        ],
        "sampled": False,
        "scanned_count": 1200,
        "audit_timestamp": "2026-07-25T20:00:00",
    }


class TestReport(unittest.TestCase):
    def test_generate_html_returns_string(self):
        html = generate_html(_sample_audit(), version="0.1.0")
        self.assertIsInstance(html, str)
        self.assertTrue(html.startswith("<!DOCTYPE html>"))

    def test_html_contains_score_and_layer(self):
        html = generate_html(_sample_audit(), version="0.1.0")
        self.assertIn("87", html)
        self.assertIn("Parcelles cadastrées", html)
        self.assertIn("EPSG:2154", html)

    def test_html_is_offline_no_remote_resources(self):
        html = generate_html(_sample_audit(), version="0.1.0")
        self.assertNotIn("http://", html)
        self.assertNotIn("https://", html)
        self.assertNotIn("<script", html)

    def test_html_preserves_accents(self):
        html = generate_html(_sample_audit(), version="0.1.0")
        self.assertIn("éàùç", html)
        self.assertIn("Libellé_élévation", html)

    def test_text_summary_is_string_with_accents(self):
        summary = build_text_summary(_sample_audit())
        self.assertIsInstance(summary, str)
        self.assertIn("Parcelles cadastrées", summary)
        self.assertIn("Score qualité: 87/100", summary)

    def test_audit_dict_is_json_serializable(self):
        payload = json.dumps(_sample_audit(), ensure_ascii=False)
        self.assertIn("Parcelles", payload)
        reloaded = json.loads(payload)
        self.assertEqual(reloaded["score"], 87)


if __name__ == "__main__":
    unittest.main()
