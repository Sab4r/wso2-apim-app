---
title: "Fiche tests en direct (à imprimer)"
---

Terminal PowerShell, `cd C:\Users\ayami\apim-workspace`. Détails et phrases à dire : `GUIDE-TESTS-LIVE.pdf`.

| # | Étape | Commandes exactes | Durée mesurée | Le jury voit | Plan B |
|---|---|---|---|---|---|
| 0 | Préparation | `kubectl get pods -n apim` ; `docker restart apim-tools-sonarqube-1 apim-tools-nexus-1` ; terminal admin : `minikube tunnel -p apim` | 1 min | 2 pods `1/1 Running` | `minikube start -p apim`, puis capture 15a |
| 1 | Tests unitaires | `cd C:\Users\ayami\apim-workspace\wso2-apim-app\ui-customization` ; `npx jest --ci --silent --coverage --coverageReporters=text-summary` | 11 s | `14 passed`, `Lines 76.85%` | rapport JUnit du dernier build develop |
| 2 | Tests Helm | `helm unittest C:\Users\ayami\apim-workspace\wso2-apim-helm\wso2-chart` | 3 s | `12 passed` | capture 04a |
| 3 | Blocage | `cd C:\Users\ayami\apim-workspace\wso2-apim-app` ; `git checkout demo-blocage` ; `git push -u origin demo-blocage` | rouge à 290 s | Unit Tests rouge, étapes suivantes sautées | Jenkins → « Scan Multibranch Pipeline Now » / « Lancer un build » ; captures 04b/c/d |
| 4 | Correction | `git revert --no-edit HEAD` ; `git push origin demo-blocage` ; `git checkout develop` | vert unitaires 4 min 27 ; intégration 4/4 à 11 min 34 ; vert total 13 min 09 | pipeline vert, `4 passed` | dernier build vert de develop, captures 02b, 05b |
| 5 | Déploiement + smoke | `kubectl get pods,svc -n apim -o wide` ; `kubectl get deploy,statefulset -n apim` ; `kubectl -n apim rollout history deploy wso2am-wso2am-all-in-one-am-deployment-1` ; smoke : voir guide, étape 5 | 3 s | `Running`, `health OK`, `business OK` | captures 15a, 16a |
| 6 | Rollback | `kubectl -n apim rollout history deploy wso2am-wso2am-all-in-one-am-deployment-1` ; Argo CD → History and Rollback | 1 min | `bad0000` puis retour à l'image saine | captures 17a, 17b |
| 7 | Alerte | terminal dédié : `kubectl -n monitoring port-forward svc/kps-prometheus 19090:9090` ; `kubectl -n argocd patch applications.argoproj.io wso2 --type merge --patch-file C:\Users\ayami\apim-workspace\deployment-docs\manifests\demo-suspend-autosync.json` ; `kubectl -n apim scale deploy wso2am-wso2am-all-in-one-am-deployment-1 --replicas=0` ; retour : `kubectl apply -f C:\Users\ayami\apim-workspace\deployment-docs\manifests\argocd-application.yaml` | FIRING 126 s ; Running 157 s ; résolue 229 s | `WSO2APIMDown` FIRING, Grafana DOWN puis UP | captures 20a, 20c, 20e |
| 8 | Nettoyage | `cd C:\Users\ayami\apim-workspace\wso2-apim-app` ; `git checkout develop` ; `git pull --ff-only origin develop` ; `git push origin --delete demo-blocage` ; `git branch -D demo-blocage` ; `git checkout -b demo-blocage` ; `git cherry-pick demo-blocage-commit` ; `git checkout develop` | 4 s | `git log --oneline -1 demo-blocage` → `test: démo blocage pipeline` | branche distante absente : continuer |

**Après la soutenance** : si l'alerte a été jouée, `kubectl apply -f C:\Users\ayami\apim-workspace\deployment-docs\manifests\argocd-application.yaml` ; étape 8 ; fermer les terminaux du tunnel et du port-forward ; fermer `secrets.env`.
