# Registre des exceptions de sécurité

Règles : voir [POLICY.md](POLICY.md). Toute ligne doit avoir une justification, un approbateur et une expiration.

| ID (CVE / GHSA) | Outil | Composant | Justification | Approbateur | Ajoutée le | Expire le |
|---|---|---|---|---|---|---|
| Sonar `python:S4830` | SonarQube | `it/tests/conftest.py` (vérification TLS désactivée) | Pile de tests d'intégration jetable : WSO2 y sert son certificat autosigné par défaut `wso2carbon.jks` ; aucun trafic de production | Propriétaire du projet (Saber) | 2026-11-29 | 2027-05-31 |
| Sonar `docker:S6471` | SonarQube | `it/db/Dockerfile` (image `mysql` lancée en root) | Image officielle `mysql` : l'entrypoint abandonne les privilèges (`gosu mysql`) avant `mysqld` ; image de test uniquement | Propriétaire du projet (Saber) | 2026-11-29 | 2027-05-31 |

## Corrigé plutôt qu'excepté
| ID | Outil | Composant | Correction | Build |
|---|---|---|---|---|
| GHSA-w5hq-g745-h8pq (CVSS 7,5) | Dependency-Check | `uuid@8.3.2` (dépendance de `jest-junit`, outillage de test) | `overrides` npm → `uuid@11.1.1` (version corrigée) | bloqué en PR-7 #1, corrigé en PR-7 #2 |
