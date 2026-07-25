# Politique de sécurité

## Modèle de sécurité

GeoAudit Express est conçu pour être **sûr par construction** :

- **Lecture seule** : aucune écriture sur les données source.
- **Hors ligne** : aucun accès réseau, aucune télémétrie, aucune collecte.
- **Pas d'exécution dynamique** : aucun `eval`, `exec`, ni commande système.
- **Pas de secret exposé** : la source de couche est lue via `publicSource()`,
  qui masque les identifiants de connexion.
- **Aucune dépendance binaire** hors de celles fournies par QGIS/PyQt.

## Versions supportées

| Version | Support |
|---|---|
| 1.0.x | ✅ |
| < 1.0 | ❌ |

## Signaler une vulnérabilité

Merci de **ne pas** ouvrir d'issue publique pour une vulnérabilité.

1. Utilisez l'onglet **Security → Report a vulnerability** du dépôt GitHub
   (advisory privé), ou
2. contactez le mainteneur via le canal indiqué dans [SUPPORT.md](SUPPORT.md).

Nous accusons réception sous quelques jours ouvrés et vous tenons informé de la
correction. Merci pour votre divulgation responsable.
