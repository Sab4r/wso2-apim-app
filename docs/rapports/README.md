# Rapports horodatés (exports des builds Jenkins)

Exportés le 2026-11-29 depuis Jenkins (http://localhost:9000) et SonarQube. Référence de livraison : tag `0.6.0`
(commit `4840f02be`), image `sab4r/wso2am-custom:4.7.0_0.6.0`, artéfact Maven `apim-customization:0.6.0`.
Les secrets éventuellement tracés dans les logs sont masqués (`****`) ; gitleaks : aucune fuite dans ce dossier.

| Rapport | Fichier(s) | Build | Résultat |
|---|---|---|---|
| Build complet (console) | `main-3_console.log` | `wso2-apim-app/main #3` (release 0.6.0) | ✅ SUCCESS : unitaires → Sonar → QG → DC → build → Trivy → intégration → smoke → Nexus release → push → GitOps → Argo CD → smoke post-déploiement |
| Tests unitaires (JUnit) | `main-3_junit-unit.xml`, `develop-7_junit-unit.xml` | main #3, develop #7 | 14 tests, 0 échec |
| Tests d'intégration (JUnit) | `main-3_junit-it.xml`, `develop-7_junit-it.xml` | main #3, develop #7 | 4 scénarios WSO2 + MySQL, 0 échec |
| Couverture | `*_lcov.info`, `*_cobertura-coverage.xml` | main #3, develop #7 | ~67 % (lignes, overrides React) |
| SonarQube | `sonar-quality-gate.json`, `sonar-measures-apres.json` | analyse après corrections | Quality Gate OK ; 0 bug, 0 vulnérabilité ouverte, notes A |
| OWASP Dependency-Check | `*_dependency-check-report.html` ; blocage : `PR-7-1_dependency-check-blocked.txt` | main #3 ; PR-7 #1 | aucun CVSS ≥ 7 ; PR-7 #1 bloqué (uuid, CVSS 7,5) |
| Trivy (image) | `*_trivy-image.txt` ; blocage : `PR-7-2_trivy-blocked.txt` | main #3 ; PR-7 #2 | CRITICAL corrigeables bloquants ; 3 CVE amont exceptées (voir `security/EXCEPTIONS.md`) |
| gitleaks | `*_gitleaks.json` | main #3, develop #7 | `[]` : aucune fuite |
| Démo du test rouge | `PR-6-1_console-demo-test-rouge.log` | PR-6 #1 | ❌ voulu : Unit Tests, étapes aval sautées |
| Déploiement + smoke tests | `main-3_console.log` (étapes `Wait Argo CD Sync`, `Post-deploy Smoke Tests`) | main #3 | Synced/Healthy ; smoke 1/2 santé OK, 2/2 métier OK |
| Dashboard Grafana (JSON) | `grafana-dashboard.json` | — | importable ; preuve d'alerte : captures 20a-20e |
