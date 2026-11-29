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
