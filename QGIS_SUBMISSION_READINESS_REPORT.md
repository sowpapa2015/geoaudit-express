# QGIS_SUBMISSION_READINESS_REPORT

**Plugin :** GeoAudit Express — `geoaudit_express`
**Version :** 1.0.0
**Auteur :** Papa Mamadou SOW — sow_papamamadou@yahoo.fr
**Dépôt :** https://github.com/sowpapa2015/geoaudit-express
**Date du dossier :** 2026-07-25
**Environnement de validation :** QGIS 3.44.9 LTR (Python 3.12 / PyQt5) · Python 3.11.9 (tests purs) · ruff 0.16.0

> Discipline appliquée : chaque ligne est **démontrée par une preuve** ou marquée
> explicitement **NON VÉRIFIÉ**. Aucune hypothèse.

---

## PHASE 1 — Audit de cohérence documentaire

| Document | État | Preuve |
|---|---|---|
| `metadata.txt` | VALIDÉ | champs obligatoires présents (name, qgisMinimumVersion=3.34, description, about, version=1.0.0, author, **email**, repository) + tracker/homepage/category/tags/icon/experimental=False/deprecated=False/changelog |
| `README.md` | VALIDÉ | version 1.0.0, bannière, badges, TOC, sections complètes ; liens internes vérifiés |
| `CHANGELOG.md` | VALIDÉ | 1.0.0 + 0.1.0, liens de tags cohérents |
| `RELEASE_NOTES.md` | VALIDÉ | v1.0.0 aligné au CHANGELOG |
| `LICENSE` | VALIDÉ | MIT © 2026 Papa Mamadou SOW |
| `SECURITY.md` / `SUPPORT.md` / `CONTRIBUTING.md` / `CODE_OF_CONDUCT.md` | VALIDÉ | présents, cohérents |
| `docs/` (COMPATIBILITY, assets/, palette) | VALIDÉ | tous les fichiers référencés existent |
| Cohérence de version | VALIDÉ | `1.0.0` identique dans metadata, README, CHANGELOG, RELEASE_NOTES, pyproject |
| Liens Markdown internes | VALIDÉ | 9 cibles locales testées, **0 cassé** |
| Placeholders | VALIDÉ | `grep -rl UTILISATEUR` → **aucun** |

---

## PHASE 2 — Expérience utilisateur en QGIS Desktop interactif

**Statut global : NON VÉRIFIÉ.**

L'environnement de validation ne dispose que d'une exécution **headless / offscreen**
(`QT_QPA_PLATFORM=offscreen`) sans session graphique interactive ni interface
`iface` réelle. Les scénarios suivants n'ont donc **pas** été exécutés en QGIS
Desktop réel avec interactions souris :

| Scénario | Statut |
|---|---|
| Installation du ZIP via l'assistant graphique | NON VÉRIFIÉ |
| Activation via le gestionnaire d'extensions | NON VÉRIFIÉ |
| Ouverture du panneau par clic sur l'icône | NON VÉRIFIÉ |
| Audit mémoire / GeoPackage / Shapefile par clic | NON VÉRIFIÉ |
| Export HTML via boîte de dialogue | NON VÉRIFIÉ |
| Fermeture / réouverture de QGIS + réactivation | NON VÉRIFIÉ |

**Preuves équivalentes disponibles (non interactives, mais réelles) :** le cycle
de vie complet a été exécuté **programmatiquement** sous QGIS 3.44.9 depuis le ZIP
(`classFactory → initGui → toggle_dock → run_audit → export → unload → réinstall`),
avec audit d'un **GeoPackage** et d'un **Shapefile** réels (provider `ogr`),
lecture seule confirmée (fichier inchangé). Voir PHASE 5 / dossier RC2.

**Procédure manuelle à exécuter par un opérateur (pour lever le NON VÉRIFIÉ) :**
1. QGIS → *Extensions → Installer depuis un ZIP* → `GeoAuditExpress_v1.0.0.zip`.
2. Activer **GeoAudit Express** ; cliquer l'icône loupe.
3. Charger successivement une couche mémoire, un `.gpkg`, un `.shp` ; pour chacune : *Analyser*.
4. *Exporter le rapport HTML* ; ouvrir le fichier au navigateur.
5. Fermer QGIS, rouvrir, vérifier que le plugin se recharge sans erreur (onglet *Journal → GeoAudit Express*).

---

## PHASE 3 — Captures officielles

**Statut : NON VÉRIFIÉ (non générables automatiquement).**

Une capture a été tentée par rendu **offscreen** du vrai `QDockWidget` : la
structure s'affiche mais **le texte est absent** (aucune police dans
l'environnement headless). Une telle image donnerait une mauvaise première
impression ; elle a donc été **écartée** (non livrée).

**Liste précise des captures à réaliser en session Desktop** (format PNG,
largeur ≥ 1000 px, thème QGIS clair recommandé) :

| Fichier cible | Contenu attendu |
|---|---|
| `docs/screenshot_dock.png` | Vue générale du panneau ancré à droite, couche sélectionnée |
| `docs/screenshot_select.png` | Liste déroulante des couches ouverte |
| `docs/screenshot_result.png` | Audit terminé : arbre de résultats déplié (Couche/Géométrie/Champs/Avertissements) |
| `docs/screenshot_score.png` | Zone score + badge qualité coloré (Excellent/Bon/Moyen/Faible) |
| `docs/screenshot_report.png` | Rapport HTML ouvert dans un navigateur (anneau de score + résumé exécutif) |

Le `README.md` référence déjà ces emplacements (section *Aperçu*), clairement
marqués comme à produire.

---

## PHASE 4 — Vérification GitHub

Le dépôt **n'a pas encore été poussé** (aucun `git push`, conforme aux consignes).
Tout ce qui dépend de GitHub distant est donc **NON VÉRIFIÉ**.

| Élément | Statut | Justification |
|---|---|---|
| Rendu du README sur GitHub | NON VÉRIFIÉ | requiert le dépôt distant ; structure Markdown valide localement |
| Badges (shields.io) | VALIDÉ (forme) / NON VÉRIFIÉ (affichage) | URLs bien formées ; le badge CI dépendra du 1ᵉʳ run |
| Liens | VALIDÉ (internes) | 9 cibles locales OK ; liens externes GitHub pointent vers `sowpapa2015` |
| Licence détectée par GitHub | NON VÉRIFIÉ | `LICENSE` MIT présent (détection au push) |
| Releases / Tags distants | NON VÉRIFIÉ | tag local `v1.0.0` créé, non poussé |
| GitHub Actions (CI) | NON VÉRIFIÉ (exécution) | workflows présents ; **commandes vérifiées vertes en local** (voir PHASE 5) |
| Issues / Discussions | NON VÉRIFIÉ | gabarits présents ; activation au niveau du dépôt distant |

---

## PHASE 5 — Check-list QGIS

| Contrôle | Statut | Justification / preuve |
|---|---|---|
| ☑ Métadonnées conformes | VALIDÉ | tous champs requis + email valide + URLs réelles |
| ☑ Icône correcte | VALIDÉ | `icon.png` 64×64 présent dans le ZIP, `icon=icon.png` déclaré |
| ☑ Licence présente | VALIDÉ | `LICENSE` MIT (compatible GPL) |
| ☑ Plugin installable | VALIDÉ | cycle de vie depuis le ZIP sous QGIS 3.44.9 (programmatique) |
| ☑ Documentation complète | VALIDÉ | README + 6 docs communauté + COMPATIBILITY |
| ☐ Captures disponibles | NON VÉRIFIÉ | non générables headless ; liste fournie (PHASE 3) |
| ☐ CI verte (run réel) | NON VÉRIFIÉ | non poussé ; `ruff check .` + tests purs **verts en local** |
| ☑ ZIP vérifié | VALIDÉ | 10 fichiers, 17 851 o, SHA256 concordant, `testzip()` OK |
| ☑ Version cohérente | VALIDÉ | `1.0.0` partout |
| ☑ Dépendances documentées | VALIDÉ | aucune dépendance d'exécution hors PyQGIS/stdlib (`requirements-dev.txt`, `pyproject.toml`) |
| ☑ Tests réalisés | VALIDÉ | **33 tests** PASS sous QGIS (21 purs sans QGIS) |
| ☑ Compatibilité documentée | VALIDÉ | `docs/COMPATIBILITY.md` (3.34–3.44 testé, QGIS 4 NON VÉRIFIÉ) |
| ☑ Aucun placeholder | VALIDÉ | grep = 0 |
| ☑ Aucun secret | VALIDÉ | grep password/token/api_key = 0 |
| ☑ Aucun lien mort (interne) | VALIDÉ | 9 cibles OK |
| ☑ Lecture seule | VALIDÉ | tests read-only (GPKG taille+mtime inchangés) |
| ☑ Aucun réseau / eval / subprocess | VALIDÉ | `tests/test_security.py` (AST) PASS |

---

## PHASE 6 — Dossier de soumission

**1. Résumé du plugin**
GeoAudit Express audite en un clic la qualité d'une couche vectorielle QGIS
(géométries, attributs, métadonnées), **en lecture seule**, et produit un score
sur 100, une liste d'avertissements et un rapport HTML hors ligne.

**2. Fonctionnalités**
Infos couche (nom, fournisseur, source masquée, type, CRS, entités, emprise,
index spatial) ; géométries vides/invalides/dupliquées (approx.) ; champs (type,
% nuls, valeurs uniques plafonnées) ; score /100 + badge qualité ; avertissements ;
export HTML hors ligne ; copie d'un résumé texte. Gestion des couches vides,
mémoire, temporaires et volumineuses (échantillonnage explicite > 200 000 entités).

**3. Compatibilité**
Testé : QGIS 3.44.9 LTR, Python 3.11/3.12, PyQt5, providers `memory` et `ogr`
(GeoPackage, Shapefile). `qgisMinimumVersion=3.34`. QGIS 4 / Qt6 : **NON VÉRIFIÉ**
(voir `docs/COMPATIBILITY.md`).

**4. Installation**
ZIP : *Extensions → Installer depuis un ZIP → `GeoAuditExpress_v1.0.0.zip`*.
Manuelle : copier `geoaudit_express/` dans le dossier `python/plugins` du profil.

**5. Procédure de test**
`python -m unittest tests.test_scoring tests.test_report tests.test_security` (sans QGIS) ;
`python-qgis-ltr.bat -m unittest tests.test_engine` (avec QGIS).

**6. Limitations connues**
Pas de correction automatique ; doublons approximatifs ; uniques plafonnés à
10 000/champ ; audit synchrone (pas de `QgsTask`) ; vectoriel uniquement ;
captures et validation Desktop interactive à produire.

**7. Historique des versions**
1.0.0 (stable) ← 0.1.0 (MVP). Détail : `CHANGELOG.md`.

**8. Licence**
MIT © 2026 Papa Mamadou SOW (compatible GPL, conforme au dépôt QGIS).

**9. Coordonnées de maintenance**
Papa Mamadou SOW — sow_papamamadou@yahoo.fr — issues :
https://github.com/sowpapa2015/geoaudit-express/issues

---

## PHASE 7 — Décision

# ⚠ EN ATTENTE DE VALIDATION DESKTOP

**Fondement (preuves uniquement).** Tous les critères *automatisables* sont
**VALIDÉS et démontrés** : métadonnées conformes (email + URLs réels), zéro
placeholder, zéro secret, `ruff check .` vert, **33 tests** PASS sous QGIS 3.44.9
(dont GeoPackage et Shapefile `ogr`, lecture seule, sécurité statique), ZIP
intègre (SHA256 concordant, structure conforme), cycle de vie install→export→
désinstall→réinstall exécuté depuis le ZIP.

**Ce qui bloque le verdict « PRÊT POUR SOUMISSION QGIS » — strictement NON VÉRIFIÉ :**
1. **Session QGIS Desktop interactive** (installation + clics) — non exécutable ici (headless).
2. **Captures officielles** — non générables en headless (texte non rendu).
3. **CI GitHub live** et éléments du dépôt distant — non poussés.

**Sous-décision immédiate, entièrement prouvée :** le **push GitHub est prêt**
(dépôt propre, 16 commits, tag `v1.0.0`, ZIP + checksums, docs cohérentes, lint et
tests verts) — il peut être effectué sans réserve, sur autorisation.

**Pour atteindre « PRÊT POUR SOUMISSION QGIS » :** exécuter la procédure Desktop
de la PHASE 2, produire les 5 captures de la PHASE 3, confirmer le premier run CI
vert après push. Ces trois éléments levés, le plugin sera soumettable à
plugins.qgis.org sans réserve technique connue.

---

## FINAL PUBLICATION EVIDENCE
*(Ajout après exécution des GATES publication — 2026-07-25)*

### Environnement Desktop
**NON VÉRIFIÉ.** La publication a été réalisée depuis un environnement headless.
Aucune session QGIS Desktop graphique interactive n'a été exécutée.

### Scénarios exécutés (preuves)
| Scénario | Mode | Résultat |
|---|---|---|
| Audit couche mémoire / GeoPackage / Shapefile | Programmatique sous QGIS 3.44.9 | **VALIDÉ** (33 tests + cycle de vie depuis ZIP, lecture seule prouvée) |
| Installation/activation/audit/export **par clics** en QGIS Desktop | Interactif | **NON VÉRIFIÉ** (headless) |
| `ruff check .` (0.16.0) + 21 tests purs | Local + CI | **VALIDÉ** |
| CI GitHub (lint, tests 3.11/3.12, package) | Live | **VALIDÉ — success** |

### Captures officielles
**NON VÉRIFIÉ.** Non générables en headless (texte non rendu). Liste et procédure
fournies en PHASE 3. Le README ne contient aucun `<img>` cassé : seuls les SVG
existants (`banner.svg`, `logo.svg`) sont affichés ; les captures sont référencées
en texte.

### Publication GitHub (faits)
| Élément | Valeur |
|---|---|
| URL dépôt | https://github.com/sowpapa2015/geoaudit-express (public) |
| Branche par défaut | `main` |
| Commit publié (HEAD) | `61d35b4` |
| Tag | `v1.0.0` (annoté `a557eca` → `61d35b4`), poussé |
| CI | run `30173987682` — **success** (4 jobs verts) |
| Licence détectée par GitHub | **MIT** |
| README distant | présent (8036 o), SVG rendus |
| Issues | activées |

### Release
| Élément | Valeur |
|---|---|
| URL | https://github.com/sowpapa2015/geoaudit-express/releases/tag/v1.0.0 |
| Titre | GeoAudit Express v1.0.0 |
| Corps | RELEASE_NOTES.md (2733 caractères) |
| Assets | `GeoAuditExpress_v1.0.0.zip` + `.sha256` + `.md5` |
| **Checksum ZIP publié** | **SHA256 `4d6ce421d04382ca3917ec280da5a7faedbc6a8bcf361ace0a235a1a3c6d18ea`** |
| Concordance | asset ZIP == ZIP validé sous QGIS == fichier `.sha256` publié (**vérifié après re-téléchargement**) |

### Anomalies restantes
1. **Validation QGIS Desktop interactive** — NON VÉRIFIÉ (nécessite un opérateur en session graphique).
2. **5 captures officielles** — NON VÉRIFIÉ (à produire en Desktop, liste PHASE 3).
3. **QGIS 4 / Qt6** — non validé, **explicitement documenté** (`docs/COMPATIBILITY.md`) ; cible annoncée = QGIS 3.x.
4. **PostGIS live** — non requis pour v1.0.0 ; masquage `publicSource()` prouvé au niveau contrat ; limitation documentée.

### Check-list de soumission QGIS (GATE 8)
| Exigence | Statut |
|---|---|
| Installation Desktop réelle réussie | **NON VÉRIFIÉ** |
| Activation réelle réussie | **NON VÉRIFIÉ** |
| Audits mémoire/GeoPackage/Shapefile réussis | VALIDÉ (programmatique) |
| Export HTML réel réussi | VALIDÉ (programmatique) / interactif NON VÉRIFIÉ |
| Captures officielles disponibles | **NON VÉRIFIÉ** |
| Dépôt GitHub public accessible | VALIDÉ |
| README correctement rendu | VALIDÉ |
| CI GitHub réellement verte | VALIDÉ |
| ZIP de Release == ZIP validé | VALIDÉ (SHA256 concordant) |
| Aucun secret / placeholder | VALIDÉ |
| Metadata cohérente | VALIDÉ |

### DÉCISION FINALE

# ⚠ EN ATTENTE DE CORRECTIONS MINEURES

**Justification (preuves uniquement).** La publication GitHub est **complète et
prouvée** : dépôt public, `main` par défaut, tag `v1.0.0`, **CI live verte**
(4 jobs), Release avec le **ZIP exactement validé** (SHA256 concordant), licence
MIT détectée, zéro secret, zéro placeholder dans le paquet. Les critères
techniques et de publication de la GATE 8 sont **VALIDÉS**.

Le verdict **PRÊT POUR SOUMISSION QGIS** ne peut **pas** être prononcé car la
GATE 8 l'exige explicitement : **installation Desktop réelle** et **captures
officielles** — deux éléments **NON VÉRIFIÉS**, non exécutables dans un
environnement headless. Ce ne sont pas des défauts du plugin mais des
**validations humaines manquantes**.

**Pour atteindre PRÊT POUR SOUMISSION QGIS** (actions humaines, sans code) :
exécuter la procédure Desktop (PHASE 2), produire les 5 captures (PHASE 3), les
intégrer au README, puis basculer les 3 statuts NON VÉRIFIÉ ci-dessus.

---

*Aucune affirmation de ce dossier n'est supposée : chaque VALIDÉ est adossé à une
commande réellement exécutée ; chaque incertitude est marquée NON VÉRIFIÉ.*
