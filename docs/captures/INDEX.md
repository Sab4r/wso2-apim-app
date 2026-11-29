# Index des captures (preuves horodatées)

Produites par `deployment-docs/tools/captures/` (Playwright) : bandeau horodaté Africa/Tunis (+ commit / build),
secrets masqués, aucune mention d'outil tiers. Chaque image a été ouverte et vérifiée après génération.
Les pages GitHub réservées aux administrateurs (session requise) sont remplacées par des sorties `gh api`
rendues en image (voir `docs/A-FAIRE-PAR-SABER.md`).

| # | Fichier | Date / heure (Tunis) | Exigence | Build / commit | Section du rapport |
|---|---|---|---|---|---|
| 01a | [01a-helm-pull-requests.png](01a-helm-pull-requests.png) | 2026-11-29 09:51 | E01 | PR #1→#4 `wso2-apim-helm` | 3. Gestion de versions |
| 01b | [01b-app-pull-requests.png](01b-app-pull-requests.png) | 2026-11-29 09:51 | E01 | PR #1→#4 `wso2-apim-app` | 3. Gestion de versions |
| 01c | [01c-helm-branches.png](01c-helm-branches.png) | 2026-11-29 09:50 | E01 | branches main / develop / feature / chore | 3. Gestion de versions |
| 01d | [01d-branch-rulesets.png](01d-branch-rulesets.png) | 2026-11-29 10:13 | E01 | rulesets `protect-main-develop` (4 dépôts) | 3. Gestion de versions |
| 02a | [02a-jenkins-develop-stage-view.png](02a-jenkins-develop-stage-view.png) | 2026-11-29 11:03 | E03 | `develop` #1 (Inspect ❌, --load), #2 (✅ bout en bout), #3 (❌ crash Docker) | 4. Intégration continue |
| 02b | [02b-jenkins-develop-full-pipeline.png](02b-jenkins-develop-full-pipeline.png) | 2026-11-29 14:34 | E03 | develop #5-#7 : pipeline complet (Sonar, QG, DC, Trivy, Nexus, Argo CD, smoke post-déploiement), artéfacts | 4. Intégration continue |
| 02c | [02c-jenkins-main-release.png](02c-jenkins-main-release.png) | 2026-11-29 14:34 | E03, E07 | main #3 : release 0.6.0 verte de bout en bout | 4. Intégration continue |
| 03b | [03b-webhook-deliveries.png](03b-webhook-deliveries.png) | 2026-11-29 09:33 | E02 | webhook `wso2-apim-helm` (push / pull_request → 200) | 4. Intégration continue |
| 04a | [04a-helm-pr2-checks.png](04a-helm-pr2-checks.png) | 2026-11-29 09:50 | E02, E03, E04 | PR `wso2-apim-helm#2`, commit `215f6f6` | 4. Intégration continue |
| 04b | [04b-demo-failing-pr-checks.png](04b-demo-failing-pr-checks.png) | 2026-11-29 12:04 | E04 (blocage) | PR `wso2-apim-app#6`, build **PR-6 #1**, check `unit-tests` ❌ | 4. Intégration continue |
| 04c | [04c-demo-failing-stage-view.png](04c-demo-failing-stage-view.png) | 2026-11-29 12:03 | E03, E04 | **PR-6 #1** : Unit Tests ❌, étapes aval sautées | 4. Intégration continue |
| 04d | [04d-demo-failing-test-report.png](04d-demo-failing-test-report.png) | 2026-11-29 12:03 | E04 | **PR-6 #1** : rapport JUnit (1 test en échec) | 4. Intégration continue |
| 05b | [05b-integration-tests-local.png](05b-integration-tests-local.png) | 2026-11-29 11:24 | E05 | 4 scénarios pytest, WSO2 + MySQL 8.0.46 (local, `heavy.sh`) ; même résultat en CI : **PR-5 #2** | 5. Tests |
| 15a | [15a-k8s-mysql-persistence.png](15a-k8s-mysql-persistence.png) | 2026-11-29 12:20 | E09 | image `6f10ed244`, MySQL StatefulSet + PVC, smoke OK, données conservées après suppression du pod MySQL | 6. Déploiement |
| 17a | [17a-rollback-gitops.png](17a-rollback-gitops.png) | 2026-11-29 12:22 | E09 (rollback) | tag `bad0000` (877daf9) → `scripts/rollback.sh` → revert `74566bc` [skip ci] | 6. Déploiement |
| 17b | [17b-rollback-after.png](17b-rollback-after.png) | 2026-11-29 12:24 | E09 (rollback) | historique Argo CD #5 `bad0000` → #6 `6f10ed244`, pod Running, Gateway 200 | 6. Déploiement |
| 15a | [15a-k8s-mysql-persistence.png](15a-k8s-mysql-persistence.png) | 2026-11-29 12:20 | E09 | image `6f10ed244`, MySQL StatefulSet + PVC, smoke OK, données conservées après suppression du pod MySQL | 6. Déploiement |
| 17a | [17a-rollback-gitops.png](17a-rollback-gitops.png) | 2026-11-29 12:22 | E09 (rollback) | tag `bad0000` (877daf9) -> `scripts/rollback.sh` -> revert `74566bc` [skip ci] | 6. Déploiement |
| 17b | [17b-rollback-after.png](17b-rollback-after.png) | 2026-11-29 12:24 | E09 (rollback) | historique Argo CD #5 `bad0000` -> #6 `6f10ed244`, pod Running, Gateway 200 | 6. Déploiement |
| 16a | [16a-c1-end-to-end.png](16a-c1-end-to-end.png) | 2026-11-29 10:12 | E09, bonus GitOps | `wso2-apim-app/develop #2`, commit `ced3b26ed` → helm `ce1b555` | 6. Déploiement |
| 07 | [07-sonar-before.png](07-sonar-before.png) | 2026-11-29 12:55 | E06 (avant) | analyse PR-7 #1 : 1 bug, 3 vulnérabilités, sécurité D, fiabilité C | 6. Qualité |
| 08 | [08-sonar-after.png](08-sonar-after.png) | 2026-11-29 14:34 | E06 (après) | analyse main #3 : notes A, 0 bug, 0 vulnérabilité ouverte, couverture 67,3 %, QG Passed | 6. Qualité |
| 08b | [08b-sonar-activity.png](08b-sonar-activity.png) | 2026-11-29 14:34 | E06 | historique des analyses Sonar | 6. Qualité |
| 10 | [10-nexus-snapshot-release.png](10-nexus-snapshot-release.png) | 2026-11-29 14:33 | E07 | `apim-customization` 0.6.0-SNAPSHOT (develop #5) et 0.6.0 (main) | 6. Artéfacts |
| 11 | [11-dockerhub-tags.png](11-dockerhub-tags.png) | 2026-11-29 14:11 | E08 | tags `sab4r/wso2am-custom` (dépôt privé, API Docker Hub) | 6. Artéfacts |
| 12a | [12a-dependency-check-blocked.png](12a-dependency-check-blocked.png) | 2026-11-29 13:24 | E11 | **PR-7 #1** bloqué : 3 dépendances vulnérables (uuid CVSS 7,5) | 6. Sécurité |
| 12b | [12b-dc-trivy-blocked.png](12b-dc-trivy-blocked.png) | 2026-11-29 14:52 | E11 | extraits des builds bloqués PR-7 #1 (DC) et PR-7 #2 (Trivy) | 6. Sécurité |
| 13a | [13a-trivy-report.png](13a-trivy-report.png) | 2026-11-29 13:24 | E08, E11 | **PR-7 #2** rapport Trivy (3 CRITICAL amont WSO2) | 6. Sécurité |
| 14 | [14-argocd-app-tree.png](14-argocd-app-tree.png) | 2026-11-29 13:23 | E09, bonus | application `wso2` Synced/Healthy, arbre (MySQL, WSO2) | 7. Déploiement |
| 14b | [14b-argocd-applications.png](14b-argocd-applications.png) | 2026-11-29 13:23 | E09, E10 | applications Argo CD (wso2, supervision) | 7. Déploiement |
| 18a | [18a-wso2-devportal-branding.png](18a-wso2-devportal-branding.png) | 2026-11-29 14:16 | E08 | DevPortal via la Gateway, footer de marque | 7. Déploiement |
| 18b | [18b-wso2-publisher-login.png](18b-wso2-publisher-login.png) | 2026-11-29 13:24 | E08 | Publisher via la Gateway | 7. Déploiement |
| 19 | [19-grafana-dashboard.png](19-grafana-dashboard.png) | 2026-11-29 13:11 | E10 | dashboard WSO2 APIM (UP, MySQL UP, latence) | 7. Observabilité |
| 20a | [20a-prometheus-alert-firing.png](20a-prometheus-alert-firing.png) | 2026-11-29 13:18 | E10 | `WSO2APIMDown` FIRING (scale 0) | 7. Observabilité |
| 20b | [20b-alertmanager-firing.png](20b-alertmanager-firing.png) | 2026-11-29 13:18 | E10 | Alertmanager : alerte active | 7. Observabilité |
| 20c | [20c-grafana-wso2-down.png](20c-grafana-wso2-down.png) | 2026-11-29 13:18 | E10 | dashboard : WSO2 DOWN | 7. Observabilité |
| 20d | [20d-prometheus-alert-resolved.png](20d-prometheus-alert-resolved.png) | 2026-11-29 13:20 | E10 | alerte résolue | 7. Observabilité |
| 20e | [20e-grafana-wso2-recovered.png](20e-grafana-wso2-recovered.png) | 2026-11-29 13:20 | E10 | dashboard rétabli (CPU/mémoire, coupure 13:15-13:20) | 7. Observabilité |
| 21 | [21-gitleaks-no-leaks.png](21-gitleaks-no-leaks.png) | 2026-11-29 14:16 | E11 | gitleaks, historique complet des 4 dépôts : aucune fuite | 6. Sécurité |

## Vidéo de secours
`docs/soutenance/demo-secours.mp4` — 3 min 15, 1280×720, 3,5 Mo (versionnée), sous-titres incrustés en français (source : `demo-secours.srt`), enregistrée le 2026-11-29 à 14:54 (Tunis) avec Playwright sur les outils réels.

## PDF de secours
`docs/captures/preuves.pdf` — toutes les captures avec leur légende.
