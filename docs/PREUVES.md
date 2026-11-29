# PREUVES — exigences du CDC ↔ preuves

Captures horodatées (Africa/Tunis) dans [`docs/captures/`](captures/INDEX.md) ; numéros de build Jenkins
`wso2-apim-app` / `wso2-apim-helm` (http://localhost:9000). Légende : ✅ fait et prouvé · 🟡 partiel.

## 1. Exigences E01 → E12

| Exig. | Intitulé | État | Preuve(s) | Fichiers / captures |
|---|---|---|---|---|
| E01 | Dépôt Git, Gitflow, traçabilité | ✅ | 4 dépôts `Sab4r/*` ; branches `main` / `develop` / `feature/*` / `fix/*` ; commits conventionnels ; PR systématiques ; rulesets `protect-main-develop` (PR obligatoire, pas de force-push ni de suppression, check `Jenkins` requis, GitHub App en bypass) | captures 01a, 01b, 01c, 01d |
| E02 | Déclenchement automatique | ✅ | Webhooks GitHub → relais smee.io → `/github-webhook/` (livraisons 200) ; builds « Push event to branch develop » ; scan périodique réduit à un filet de sécurité (1 j) | capture 03b, `deployment-docs/tools/docker-compose.tools.yml` (smee), `tools/jenkins/casc/jobs.groovy` |
| E03 | Pipeline Jenkins déclaratif, étapes identifiables | ✅ | `Jenkinsfile` multibranche : Init → Unit Tests → Secrets Scan → SonarQube → Quality Gate → Dependency-Check → [verrou heavy : Build → Inspect → Trivy → Integration Tests → Smoke Test] → Nexus → Push → Update Helm → Wait Argo CD Sync → Post-deploy Smoke Tests (+ rollback) ; un GitHub Check par étape (`runCheckedStep()`) ; Jenkins **as code** (JCasC + job-dsl) | captures 02a, 04a, 04c ; `Jenkinsfile`, `deployment-docs/tools/jenkins/` |
| E04 | Tests unitaires | ✅ | 14 tests Jest + RTL (Publisher Footer & Base, DevPortal Base), dont 2 cas d'erreur ; couverture lignes 76,8 % ; 12 tests helm-unittest ; **blocage démontré** : build **PR-6 #1** rouge, étapes aval sautées, check `unit-tests` FAILURE. Le test d'erreur a révélé un vrai bug (hook React dans une classe) | captures 04b, 04c, 04d ; `ui-customization/tests/`, `wso2-apim-helm/wso2-chart/tests/` |
| E05 | Tests d'intégration (WSO2 + MySQL) | ✅ | `docker-compose.yml` MySQL 8.0.46 (schémas WSO2 officiels) + image testée ; 4 scénarios pytest : DCR → token → création d'API → **ligne `AM_API` en MySQL** ; publication → DevPortal ; 401 sans token ; 400 payload invalide ; rapport séparé `reports/junit-it.xml` ; verts en CI (**PR-5 #2**, **develop #4**, **PR-7 #3**) | capture 05b ; `it/`, `scripts/compose-up.sh`, `scripts/wait-for-apim.sh` |
| E06 | SonarQube + Quality Gate bloquant | ✅ | Étapes `SonarQube` (`withSonarQubeEnv`) + `Quality Gate` (`waitForQualityGate abortPipeline: true`) ; analyse **avant** (PR-7 #1 : 1 bug, 3 vulnérabilités, sécurité D, fiabilité C) → corrections (bug `cd/*` dans l'override admin, `COPY` explicite) + 2 exceptions justifiées → analyse **après** (PR-7 #3) | captures 07 (avant), 08 (après) ; `sonar-project.properties`, `security/EXCEPTIONS.md` |
| E07 | Artéfact Nexus versionné | ✅ | Module Maven `packaging/` (`tn.esprim.apimgitops:apim-customization`, zip UI + `conf/` + `VERSION`), version = CUSTOM_VERSION ; `mvn deploy` snapshot sur develop, release sur main ; `settings.xml` par Config File Provider (`nexus-maven-settings`), utilisateur `ci-deployer` | captures 10, 02c ; `packaging/`, étape `Package & Publish Nexus` |
| E08 | Image Docker / docker compose | ✅ | Image multi-stage `sab4r/wso2am-custom` (pilote MySQL épinglé + SHA-256, `HEALTHCHECK`, `USER wso2carbon`, labels OCI) ; compose APIM + MySQL (`scripts/compose-up.sh`) ; Trivy bloquant sur CRITICAL corrigeables (**PR-7 #2** bloqué, exceptions tracées, **PR-7 #3** vert) | captures 11, 13 ; `Dockerfile`, `docker-compose.yml`, `security/.trivyignore` |
| E09 | Déploiement multi-tiers Minikube | ✅ | Argo CD (autosync, selfHeal, prune) → WSO2 + **MySQL StatefulSet + PVC 2 Gi + Service + init WSO2** ; mots de passe via Secret `apim-secret` ; smoke tests post-déploiement (santé + DCR/token/Publisher) ; **persistance** après suppression du pod MySQL ; **rollback GitOps** (tag cassé → `scripts/rollback.sh` → revert `[skip ci]` → retour à l'image saine) ; bout en bout **develop #2** puis **develop #4** | captures 14, 15a, 16a, 17a, 17b ; `wso2-apim-helm/wso2-chart/templates/mysql/`, `deployment-docs/manifests/argocd-application.yaml` |
| E10 | Prometheus / Grafana / alerte | ✅ | kube-prometheus-stack + blackbox exporter **via Argo CD** ; probes HTTP `/services/Version` et TCP MySQL (aucune modification de l'image) ; dashboard (disponibilité, latence, CPU/mémoire des pods, redémarrages, MySQL up) ; alertes `WSO2APIMDown`, `MySQLDown`, `WSO2HighMemory`, `PodRestarting` ; **test** : autosync suspendu + scale 0 → `WSO2APIMDown` Firing (Prometheus + Alertmanager) → retour à la normale | captures 19, 20a-e ; `wso2-apim-helm/monitoring/`, `deployment-docs/manifests/argocd-monitoring.yaml` |
| E11 | DevSecOps | ✅ | gitleaks (historique complet, étape `Secrets Scan`) ; OWASP Dependency-Check (`--failOnCVSS 7`, **PR-7 #1 bloqué** sur `uuid` GHSA-w5hq-g745-h8pq → corrigé par override) ; Trivy image (bloquant) + Trivy config du chart (non bloquant) ; politique + registre d'exceptions avec expiration ; secrets hors Git (JCasC sur fichiers montés, Secrets K8s), PAT Docker Hub fuité révoqué | captures 12, 13, 21 ; `security/POLICY.md`, `security/EXCEPTIONS.md` |
| E12 | Runbook / exploitation | ✅ | Démarrage scripté (`deployment-docs/scripts/00…08`), credentials (noms), diagnostic, sauvegarde/restauration MySQL, rollback, limites, choix de sécurité | `docs/runbook.md` |
| Bonus | Helm + GitOps Argo CD | ✅ | Chart `wso2am-all-in-one` (MySQL, probes, Secret), GitOps : Jenkins pousse le tag dans `wso2-apim-helm@main`, Argo CD synchronise ; supervision elle aussi déployée par Argo CD | captures 14, 16a, 17b |

## 2. Checklist du jury (CDC §12)

| ☑ | Critère | Où le prouver |
|---|---|---|
| ☑ | Dépôt remis, traçabilité Git, documentation reproductible | 4 dépôts `Sab4r/*`, `docs/`, `deployment-docs/scripts/`, `docs/runbook.md` |
| ☑ | Pipeline déclenché automatiquement, étapes identifiables | captures 03b, 02a, 04a |
| ☑ | Tests unitaires et d'intégration exécutés, rapports présents, blocage démontré | `reports/junit-unit.xml`, `reports/junit-it.xml`, PR-6 #1 (captures 04b-d) |
| ☑ | Quality Gate bloquant et scans de sécurité intégrés | captures 07-08, 12-13 ; PR-7 #1 (DC) et #2 (Trivy) bloqués |
| ☑ | Artéfact Nexus et image Docker versionnés et consultables | captures 10, 11 |
| ☑ | Application + base de données fonctionnelles sur Minikube | captures 15a, 16a |
| ☑ | Smoke tests post-déploiement concluants, rollback | captures 15a, 17a-b ; étapes `Post-deploy Smoke Tests` |
| ☑ | Dashboard Grafana, métriques Prometheus, une alerte opérationnelle | captures 19, 20a-e |
| ☑ | Aucun secret en clair dans le dépôt ou les démos | gitleaks (capture 21), `existingSecret`, JCasC sans valeur |
| ☑ | Rapport complet et soutenance | `docs/rapport/rapport.pdf` (+ `.docx`), `docs/soutenance/soutenance.pdf` (+ `.pptx`), `docs/soutenance/demo-script.md`, `docs/soutenance/demo-secours.mp4`, `docs/soutenance/questions-reponses.md` |

## 3. Builds de référence

| Build | Résultat | Ce qu'il prouve |
|---|---|---|
| `develop #1` | ❌ Inspect | image non chargée (buildx) → `--load` |
| `develop #2` | ✅ | bout en bout C1 : push → tag GitOps → Argo CD → pod Running |
| `develop #3` | ❌ | tué par le crash Docker (mémoire) → `.wslconfig` 22 Go + verrou heavy |
| `PR-5 #2` | ✅ | phase 1 : Unit 14/14, Integration 4/4, Smoke |
| `develop #4` | ✅ | image avec pilote MySQL `6f10ed244`, commit GitOps `446867d` |
| `PR-6 #1` | ❌ voulu | démo du test rouge : étapes aval sautées, check `unit-tests` FAILURE |
| `PR-7 #1` | ❌ voulu | Dependency-Check bloque (CVSS 7,5) |
| `PR-7 #2` | ❌ voulu | Trivy bloque (3 CRITICAL corrigeables de la distribution WSO2) |
| `PR-7 #3` | ✅ | phase 2 complète (Sonar après, QG, DC, Trivy avec exceptions, IT, Smoke) |
| `develop #5` | ❌ | Nexus snapshot + push + GitOps OK ; « Wait Argo CD Sync » refusé (rôle CI sans `projects, get`) → corrigé |
| `develop #6` | ✅ | **pipeline complet** : Nexus snapshot, push, Update Helm, Argo CD Synced/Healthy, smoke post-déploiement 2/2 |
| `main #2` | ❌ | analyses Sonar concurrentes rejetées → verrou `sonar` |
| `main #3` | ✅ | **release 0.6.0** : Nexus `apim-customization:0.6.0`, image `4.7.0_0.6.0` + `latest`, GitOps `eebc257`, smoke post-déploiement 2/2 |
