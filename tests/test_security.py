"""Tests de sécurité statiques (purs, sans QGIS).

Prouvent, par analyse du code source du paquet, l'absence de tout mécanisme
réseau, d'exécution dynamique ou de sous-processus. Exécutables avec la
bibliothèque standard :  python -m unittest tests.test_security
"""

import ast
import os
import pathlib
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_PKG = pathlib.Path(__file__).resolve().parent.parent / "geoaudit_express"

# Modules interdits (réseau / exécution système).
_FORBIDDEN_IMPORTS = {
    "socket", "subprocess", "urllib", "requests", "http",
    "ftplib", "telnetlib", "smtplib", "asyncio", "ssl",
}
# Appels interdits (exécution dynamique / commandes système).
_FORBIDDEN_CALLS = {"eval", "exec", "compile", "__import__"}
_FORBIDDEN_ATTR = {"system", "popen", "spawn", "Popen", "fork", "execv"}


def _py_files():
    return sorted(_PKG.rglob("*.py"))


class TestStaticSecurity(unittest.TestCase):
    def test_no_forbidden_imports(self):
        offenders = []
        for path in _py_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name.split(".")[0] in _FORBIDDEN_IMPORTS:
                            offenders.append(f"{path.name}: import {alias.name}")
                elif isinstance(node, ast.ImportFrom):
                    root = (node.module or "").split(".")[0]
                    if root in _FORBIDDEN_IMPORTS:
                        offenders.append(f"{path.name}: from {node.module}")
        self.assertEqual(offenders, [], f"Imports réseau/système interdits : {offenders}")

    def test_no_dynamic_execution(self):
        offenders = []
        for path in _py_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    func = node.func
                    if isinstance(func, ast.Name) and func.id in _FORBIDDEN_CALLS:
                        offenders.append(f"{path.name}: {func.id}()")
                    if isinstance(func, ast.Attribute) and func.attr in _FORBIDDEN_ATTR:
                        offenders.append(f"{path.name}: .{func.attr}()")
        self.assertEqual(offenders, [], f"Exécution dynamique/système interdite : {offenders}")

    def test_engine_uses_credential_masking_accessor(self):
        # Le moteur lit la source via publicSource() — l'accesseur QGIS qui
        # masque les identifiants de connexion — et jamais via source() brut.
        src = (_PKG / "audit_engine.py").read_text(encoding="utf-8")
        self.assertIn("publicSource()", src)
        self.assertNotRegex(src, r"\.source\(\)")

    def test_no_http_literal_in_sources(self):
        # Aucune URL http(s) codée en dur dans le code exécuté du plugin.
        offenders = []
        for path in _py_files():
            text = path.read_text(encoding="utf-8")
            if "http://" in text or "https://" in text:
                offenders.append(path.name)
        self.assertEqual(offenders, [], f"URL http(s) en dur : {offenders}")


if __name__ == "__main__":
    unittest.main()
