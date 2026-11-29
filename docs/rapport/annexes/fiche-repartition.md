# Fiche de répartition du travail et des contributions individuelles

**Projet** : chaîne CI/CD DevSecOps et déploiement GitOps de WSO2 API Manager 4.7.0 — tag de référence `0.6.0`
(commit `4840f02be`).
**Équipe** : Saber Nciri. *(Compléter avec les autres membres le cas échéant ; les pourcentages doivent faire 100 %
par ligne.)*

| Lot | Contenu | Réalisé par | Part | Preuves |
|---|---|---|---|---|
| Audit et corrections (phase 0) | audit des 4 dépôts, 6 corrections bloquantes, secret retiré de `values.yaml`, jeton fuité révoqué | Saber Nciri | 100 % | `docs/CHANGELOG-DEVOPS.md` |
| Plateforme locale as code | scripts Minikube, Envoy Gateway + CA, Argo CD, Jenkins (JCasC, job-dsl), SonarQube, Nexus, smee, GitHub App | Saber Nciri | 100 % | `deployment-docs/scripts/`, `tools/` |
| Gitflow et dépôts (E01) | branches, PR, rulesets, release 0.6.0, corrections des pipelines Gitflow | Saber Nciri | 100 % | captures 01a-d |
| Pipeline CI (E02, E03) | webhook, Jenkinsfile, GitHub Checks, verrous heavy/sonar | Saber Nciri | 100 % | `Jenkinsfile`, captures 02a-c, 03b |
| Tests unitaires et chart (E04) | 14 tests Jest/RTL, 12 tests helm-unittest, démo du blocage | Saber Nciri | 100 % | captures 04a-d |
| Tests d'intégration (E05) | compose WSO2 + MySQL, 4 scénarios pytest | Saber Nciri | 100 % | capture 05b |
| Qualité et sécurité (E06, E11) | SonarQube avant/après, Dependency-Check, Trivy, gitleaks, politique d'exceptions | Saber Nciri | 100 % | captures 07-08, 12a, 13a, 21 |
| Artéfacts et conteneurs (E07, E08) | module Maven, Nexus snapshot/release, image Docker, compose | Saber Nciri | 100 % | captures 10, 11 |
| Déploiement Kubernetes (E09, bonus) | chart MySQL, Argo CD, smoke tests, rollback | Saber Nciri | 100 % | captures 14-17b |
| Supervision (E10) | kube-prometheus-stack, dashboard, alertes, test d'alerte | Saber Nciri | 100 % | captures 19-20e |
| Documentation (E12) et soutenance | runbook, preuves, rapport, support, script de démo, vidéo | Saber Nciri | 100 % | `docs/` |

## Déclaration d'originalité

Je soussigné, Saber Nciri, déclare que ce travail est personnel, que les sources externes utilisées (documentation
officielle WSO2, Jenkins, Argo CD, Helm, outils open source) sont citées, et qu'aucune partie n'a été copiée sans
attribution.

## Déclaration d'utilisation d'assistants d'IA

Un assistant d'IA a été utilisé pour l'aide à la génération de code, de scripts et de documentation ; le travail a été
vérifié, testé et compris par l'étudiant, qui en assume l'entière responsabilité.

Fait le ……………………, à ……………………          Signature : ……………………
