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
| 16a | [16a-c1-end-to-end.png](16a-c1-end-to-end.png) | 2026-11-29 10:12 | E09, bonus GitOps | `wso2-apim-app/develop #2`, commit `ced3b26ed` → helm `ce1b555` | 6. Déploiement |
