# Registre des exceptions de sécurité

Règles : voir [POLICY.md](POLICY.md). Toute ligne doit avoir une justification, un approbateur et une expiration.

| ID (CVE / GHSA) | Outil | Composant | Justification | Approbateur | Ajoutée le | Expire le |
|---|---|---|---|---|---|---|
| Sonar `python:S4830` | SonarQube | `it/tests/conftest.py` (vérification TLS désactivée) | Pile de tests d'intégration jetable : WSO2 y sert son certificat autosigné par défaut `wso2carbon.jks` ; aucun trafic de production | Propriétaire du projet (Saber) | 2026-11-29 | 2027-05-31 |
| Sonar `docker:S6471` | SonarQube | `it/db/Dockerfile` (image `mysql` lancée en root) | Image officielle `mysql` : l'entrypoint abandonne les privilèges (`gosu mysql`) avant `mysqld` ; image de test uniquement | Propriétaire du projet (Saber) | 2026-11-29 | 2027-05-31 |
| CVE-2026-75595 | Trivy | `io.netty:netty-handler` 4.2.12.Final (JAR de la distribution `wso2/wso2am:4.7.0`) | Composant amont WSO2 ; correctif 4.2.17 non livré par WSO2 pour 4.7.0. Remplacer un JAR OSGi de Carbon à la main n'est pas supporté. Compensation : TLS terminé par Envoy Gateway, WSO2 non exposé directement. À lever avec la prochaine mise à jour WSO2 (U2) | Propriétaire du projet (Saber) | 2026-11-29 | 2027-02-28 |
| CVE-2026-49875 | Trivy | `org.apache.cxf:cxf-core` 3.6.10 (distribution WSO2) | Idem : composant amont, correctif 3.6.12 attendu dans une mise à jour WSO2 ; pas de service CXF exposé hors du cluster | Propriétaire du projet (Saber) | 2026-11-29 | 2027-02-28 |
| CVE-2026-8763 | Trivy | `org.bouncycastle:bcprov-jdk18on` 1.84 (distribution WSO2) | Idem : bibliothèque crypto embarquée par Carbon, correctif 1.85 attendu côté WSO2 | Propriétaire du projet (Saber) | 2026-11-29 | 2027-02-28 |

## Corrigé plutôt qu'excepté
| ID | Outil | Composant | Correction | Build |
|---|---|---|---|---|
| GHSA-w5hq-g745-h8pq (CVSS 7,5) | Dependency-Check | `uuid@8.3.2` (dépendance de `jest-junit`, outillage de test) | `overrides` npm → `uuid@11.1.1` (version corrigée) | bloqué en PR-7 #1, corrigé en PR-7 #2 |
