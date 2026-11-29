# PREUVES — exigences du CDC ↔ preuves

Mis à jour à la fin de chaque phase. Les captures sont rangées dans `docs/preuves/<phase>/`
et nommées `AAAA-MM-JJ_HHMM_<sujet>.png` (horodatage visible).

Légende : ✅ fait et prouvé · 🟡 partiel · ❌ à faire · 🛑 preuve qui dépend d'une action manuelle

## 1. Exigences E01 → E12

| Exig. | Intitulé (résumé) | Phase | État | Preuve(s) | Fichier(s) / capture(s) |
|---|---|---|---|---|---|
| E01 | Dépôt Git, Gitflow, traçabilité | 0 | 🟡 | Branches `main` / `develop` / `feature/phase-0` dans les 4 dépôts `Sab4r/*` ; commits conventionnels ; PR vers `develop` | `git log`, PR phase 0 (liens à ajouter après ouverture) |
| E02 | Déclenchement automatique (webhook) | 1 | ❌ | — | — |
| E03 | Pipeline Jenkins déclaratif, étapes identifiables | 0 → 1 | 🟡 | `Jenkinsfile` corrigé (agent, Update Helm, garde-fou hotfix) ; chaque étape publie un GitHub Check | `Jenkinsfile`, `docs/CHANGELOG-DEVOPS.md` |
| E04 | Tests unitaires | 1 | ❌ | — | — |
| E05 | Tests d'intégration (WSO2 + MySQL) | 1 | ❌ | — | — |
| E06 | SonarQube + Quality Gate bloquant | 2 | ❌ | — | — |
| E07 | Artéfact Nexus versionné | 2 | ❌ | — | — |
| E08 | Image Docker / docker compose | 0 → 2 | 🟡 | `docker build .` réparé et passant en local (1 436 s, 799 Mo compressée, labels OCI corrects) | `Dockerfile`, §3 ci-dessous |
| E09 | Déploiement multi-tiers sur Minikube | 3 | ❌ | — | — |
| E10 | Prometheus / Grafana / alerte | 4 | ❌ | — | — |
| E11 | DevSecOps (scans, secrets) | 0 → 4 | 🟡 | Mot de passe admin et clé de chiffrement retirés de `values.yaml`, lus depuis le Secret `apim-secret` ; `admin`/`admin` codé en dur supprimé de `deployment.toml` | `wso2-apim-helm/wso2-chart/values.yaml`, `confs/instance-1/deployment.toml` ; 🛑 capture `kubectl get secret apim-secret -n apim` (sans `-o yaml`) |
| E12 | Runbook / exploitation | 0 → 5 | 🟡 | Squelette du runbook + procédure Secret K8s | `docs/runbook.md` |
| Bonus | Helm + GitOps Argo CD | existant | 🟡 | Chart `wso2am-all-in-one`, application Argo CD sur `wso2-apim-helm` | `wso2-apim-helm/`, `deployment-docs/README.md` §9 ; 🛑 capture Argo CD Synced/Healthy |

## 2. Checklist du jury (CDC §12)

| ☐ | Critère | Où le prouver | État |
|---|---|---|---|
| ☐ | Dépôt remis, traçabilité Git et documentation reproductible | 4 dépôts `Sab4r/*`, `docs/`, `deployment-docs/README.md`, `docs/runbook.md` | 🟡 |
| ☐ | Pipeline Jenkins déclenché automatiquement et stages identifiables | Webhook (E02), Stage View, GitHub Checks | ❌ |
| ☐ | Tests unitaires et tests d'intégration exécutés, rapports présents et blocage démontré | `reports/junit-*.xml`, PR `feature/demo-failing-test` rouge | ❌ |
| ☐ | Quality Gate Sonar bloquant et scans de sécurité intégrés | Sonar avant/après, rapports Dependency-Check / Trivy / gitleaks | ❌ |
| ☐ | Artéfact Nexus et image Docker versionnés et consultables | Nexus `maven-snapshots`/`maven-releases`, Docker Hub `sab4r/wso2am-custom` | ❌ |
| ☐ | Application + base de données fonctionnelles sur Minikube | `kubectl get all,pvc,secret -n apim`, persistance MySQL | ❌ |
| ☐ | Smoke tests post-déploiement concluants | Étape `Post-deploy Smoke Tests`, rollback démontré | ❌ |
| ☐ | Dashboard Grafana, métriques Prometheus, une alerte opérationnelle | Captures dashboard + alerte Firing | ❌ |
| ☐ | Absence de secret en clair dans le dépôt ou les démonstrations | `existingSecret` (phase 0), gitleaks (phase 4) | 🟡 |
| ☐ | Rapport complet et soutenance avec participation de tous les membres | `docs/rapport/plan.md`, `docs/demo-script.md` | ❌ |

## 3. Mesures et résultats par phase

### Phase 0 (2026-11-29)

| Vérification | Commande | Résultat |
|---|---|---|
| Build de l'image | `docker build -t sab4r/wso2am-custom:phase0-local .` (Docker Desktop 29.4, cache de l'image de base présent, sans `--no-cache` des couches node) | ✅ exit 0 en **1 436 s (~24 min)** : `npm install` 131 s, `npm run bootstrap` 190 s, build devportal 284 s, build publisher 656 s |
| Taille de l'image | `docker image ls` | **2,42 Go** sur disque / **799 Mo** compressée (base `wso2/wso2am:4.7.0` : 2,15 Go / 748 Mo → +51 Mo) |
| Labels OCI dans l'image finale | `docker image inspect … --format '{{json .Config.Labels}}'` | ✅ `org.opencontainers.image.source=https://github.com/Sab4r/wso2-apim-app`, `title`, `base.name` ; `User=wso2carbon` |
| Override Publisher présent | `grep "Custom Branding"` dans `publisher/site/public/dist/*.js` | ✅ trouvé ; `index.jsp` régénéré par webpack (bundle `index.<hash>.bundle.js`) |
| Lint du chart | `helm lint wso2-apim-helm/wso2-chart` | ✅ `1 chart(s) linted, 0 chart(s) failed` |
| Rendu du chart (Secret) | `helm template t wso2-apim-helm/wso2-chart` | ✅ `password = "$env{WSO2_ADMIN_PASSWORD}"`, `secretKeyRef: apim-secret`, image `docker.io/sab4r/wso2am-custom` |
| Fail-fast sans Secret ni mot de passe | `helm template … --set …existingSecret.secretName=` | ✅ erreur explicite `Admin password is required…` |
| `sed` de l'étape Update Helm | simulé sur une copie de `values.yaml` | ✅ une seule ligne modifiée (`wso2.deployment.image.tag`) |
