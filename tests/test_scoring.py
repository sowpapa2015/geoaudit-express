# -*- coding: utf-8 -*-
"""Tests du calcul de score (fonctions pures, sans QGIS).

Exécutables avec la bibliothèque standard :
    python -m unittest tests.test_scoring
ou avec pytest.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from geoaudit_express.audit_engine import (  # noqa: E402
    WEIGHTS,
    compute_quality_score,
    quality_grade,
)


def _base_metrics(**overrides):
    metrics = {
        "has_geometry": True,
        "feature_count": 10,
        "scanned_count": 10,
        "empty_count": 0,
        "invalid_count": 0,
        "duplicate_count": 0,
        "total_cells": 20,
        "null_cells": 0,
        "crs_valid": True,
        "metadata_ok": True,
        "sampled": False,
    }
    metrics.update(overrides)
    return metrics


class TestScoring(unittest.TestCase):
    def test_perfect_layer_scores_100(self):
        result = compute_quality_score(_base_metrics())
        self.assertEqual(result["score"], 100)
        self.assertEqual(len(result["breakdown"]), len(WEIGHTS))

    def test_invalid_geometry_penalizes_validity(self):
        result = compute_quality_score(_base_metrics(invalid_count=5))
        # 30 * (10-5)/10 = 15 -> total 85
        self.assertEqual(result["score"], 85)
        validity = next(b for b in result["breakdown"]
                        if b["category"] == "geometry_validity")
        self.assertEqual(validity["awarded"], 15)
        self.assertEqual(validity["penalty"], 15)

    def test_empty_geometry_penalizes_non_empty(self):
        result = compute_quality_score(_base_metrics(empty_count=5))
        non_empty = next(b for b in result["breakdown"]
                         if b["category"] == "non_empty")
        self.assertEqual(non_empty["awarded"], 10)

    def test_null_cells_penalize_completeness(self):
        result = compute_quality_score(_base_metrics(null_cells=10))
        completeness = next(b for b in result["breakdown"]
                            if b["category"] == "attribute_completeness")
        self.assertEqual(completeness["awarded"], 10)

    def test_missing_crs_costs_ten_points(self):
        result = compute_quality_score(_base_metrics(crs_valid=False))
        self.assertEqual(result["score"], 90)

    def test_layer_without_geometry_awards_geometry_points(self):
        metrics = _base_metrics(
            has_geometry=False, empty_count=0, invalid_count=0,
            duplicate_count=0, total_cells=0, null_cells=0,
        )
        result = compute_quality_score(metrics)
        self.assertEqual(result["score"], 100)

    def test_score_is_clamped_between_0_and_100(self):
        result = compute_quality_score(
            _base_metrics(invalid_count=10, empty_count=10, duplicate_count=10,
                          null_cells=20, crs_valid=False, metadata_ok=False)
        )
        self.assertGreaterEqual(result["score"], 0)
        self.assertLessEqual(result["score"], 100)

    def test_empty_layer_does_not_crash(self):
        result = compute_quality_score(
            _base_metrics(feature_count=0, scanned_count=0, total_cells=0)
        )
        self.assertIsInstance(result["score"], int)


class TestGrade(unittest.TestCase):
    def test_grade_labels(self):
        self.assertEqual(quality_grade(95)["label"], "Excellent")
        self.assertEqual(quality_grade(80)["label"], "Excellent")
        self.assertEqual(quality_grade(70)["label"], "Bon")
        self.assertEqual(quality_grade(45)["label"], "Moyen")
        self.assertEqual(quality_grade(10)["label"], "Faible")

    def test_grade_returns_color(self):
        grade = quality_grade(90)
        self.assertIn("color", grade)
        self.assertTrue(grade["color"].startswith("#"))

    def test_grade_clamps_out_of_range(self):
        self.assertEqual(quality_grade(150)["label"], "Excellent")
        self.assertEqual(quality_grade(-10)["label"], "Faible")


if __name__ == "__main__":
    unittest.main()
