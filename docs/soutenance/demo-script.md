# Script de démonstration live — 15 minutes (CDC §10)

Support : `docs/soutenance/soutenance.pdf`. Secours : `docs/soutenance/demo-secours.mp4` et `docs/captures/preuves.pdf`.
Version de référence : tag `0.6.0` (commit `4840f02be`), image `sab4r/wso2am-custom:4.7.0_0.6.0`.

## Check-list « 30 minutes avant »

| ✔ | Vérification | Commande / action | Attendu |
|---|---|---|---|
| ☐ | Docker Desktop démarré (WSL 22 Go) | `docker info --format '{{.MemTotal}}'` | ≈ 22 Go |
| ☐ | Minikube | `minikube start -p apim` puis `kubectl get nodes` | `apim Ready` |
| ☐ | Tunnel (terminal **administrateur**, laissé ouvert) | `minikube tunnel -p apim` | pas d'erreur |
| ☐ | Pods applicatifs | `kubectl get pods -n apim` | `apim-mysql-0` et `wso2am-…` en `1/1 Running` |
| ☐ | Argo CD | `kubectl -n argocd get applications.argoproj.io` | `wso2` Synced / Healthy |
| ☐ | Outils | `bash deployment-docs/scripts/04-tools.sh` si besoin | Jenkins :9000, Sonar :9002, Nexus :8082 répondent |
| ☐ | Ports Sonar/Nexus après une pause | `docker restart apim-tools-sonarqube-1 apim-tools-nexus-1` | interfaces accessibles |
| ☐ | Gateway | `curl -s -o /dev/null -w '%{http_code}' https://am.wso2.com/services/Version` | `200` |
| ☐ | Jenkins inactif | page d'accueil Jenkins | aucun build en cours |
| ☐ | Mots de passe | ouvrir `~/.apim-secrets/secrets.env` **hors écran partagé** | — |
| ☐ | Écran : notifications coupées, zoom navigateur 110 %, terminal police 16 | — | — |

Onglets à pré-ouvrir (dans cet ordre) :
1. https://github.com/Sab4r/wso2-apim-app/pulls?q=is%3Apr
2. http://localhost:9000/job/wso2-apim-app/job/develop/ (Stage View)
3. http://localhost:9000/job/wso2-apim-app/job/PR-6/1/ (test rouge)
4. http://localhost:9002/dashboard?id=wso2-apim-app (SonarQube)
5. http://localhost:8082/#browse/browse:maven-releases (Nexus, connecté)
6. https://argocd.wso2.com/applications/argocd/wso2 (Argo CD, connecté)
7. https://am.wso2.com/devportal (DevPortal)
8. https://grafana.wso2.com/d/wso2-apim (Grafana, connecté)
9. Terminal Git Bash dans `C:\Users\ayami\apim-workspace`

---

## 0:00 – 3:00 · Présentation (diapositives 1 à 3)
- Contexte, audit de départ, architecture GitOps.
- **Le jury doit retenir** : Jenkins ne déploie jamais, il écrit le tag dans Git et Argo CD applique.

## 3:00 – 7:00 · CI et tests (diapositives 4 à 7 + démo)
1. **Déclencher un build en direct** (3:30) : petite modification du footer sur une branche, puis PR.
   ```bash
   cd wso2-apim-app && git checkout -b feature/demo-live origin/develop
   sed -i 's/Custom Branding/Custom Branding (démo)/' ui-customization/devportal/override/src/app/components/Base/index.jsx
   git commit -am "feat: demo live footer" && git push -u origin feature/demo-live
   gh pr create -B develop -t "feat: démo live" -b "Démonstration en soutenance"
   ```
   **Constater** : sous une minute, le build `PR-<n>` démarre dans Jenkins (onglet 2), et les GitHub Checks
   apparaissent « in progress » sur la PR (onglet 1).
2. **Pendant que le build tourne** : Stage View d'un build complet (`develop #6`), artéfacts, tendance des tests.
3. **Le test rouge** (onglet 3) : `PR-6 #1`, étape Unit Tests rouge, étapes aval sautées ; check `unit-tests` en échec.
   **Plan B** : si le webhook tarde, cliquer « Scan Repository Now » sur `wso2-apim-app`, ou montrer la capture 03b
   (livraisons du webhook) et le build `develop #6`.

## 7:00 – 10:00 · Qualité et livraison (diapositives 8 à 10)
1. SonarQube (onglet 4) : notes A, Quality Gate Passed, couverture 67 % ; activité : analyse avant puis après.
2. Blocages : diapositive 9 (Dependency-Check PR-7 #1, Trivy PR-7 #2) et `security/EXCEPTIONS.md`.
3. Nexus (onglet 5) : `tn/esprim/apimgitops/apim-customization/0.6.0` (release) et `maven-snapshots`.
4. Docker Hub : diapositive 10 (dépôt privé) — tag `4.7.0_0.6.0`.
   **Plan B** : si Sonar ou Nexus ne répondent pas, `docker restart apim-tools-sonarqube-1 apim-tools-nexus-1`
   (1 min) et montrer les captures 08 et 10 en attendant.

## 10:00 – 13:00 · Déploiement (diapositives 11 et 12)
1. Argo CD (onglet 6) : `wso2` Synced / Healthy, arbre des ressources (StatefulSet MySQL, PVC, Deployment WSO2).
2. Terminal :
   ```bash
   kubectl get deploy,sts,pods,pvc -n apim
   WSO2_ADMIN_PASSWORD=$(grep '^WSO2_ADMIN_PASSWORD=' ~/.apim-secrets/secrets.env | cut -d= -f2-) \
     BASE_URL=https://am.wso2.com sh wso2-apim-app/scripts/smoke-k8s.sh
   ```
   **Constater** : `[smoke] 1/2 health OK`, `[smoke] 2/2 business OK`.
3. DevPortal (onglet 7) : footer de marque.
4. Rollback : historique Argo CD (#5 `bad0000` → #6 `6f10ed244`), diapositive 12 ; expliquer `scripts/rollback.sh`
   et le `[skip ci]` (pas de boucle).
   **Plan B** : si le pod n'est pas prêt, captures 14, 15a, 17a, 17b.

## 13:00 – 15:00 · Supervision et conclusion (diapositives 13 à 15)
1. Grafana (onglet 8) : WSO2 UP, MySQL UP, CPU et mémoire, redémarrages ; la coupure du test d'alerte (13:15-13:20).
2. Alerte : diapositive 13 (`WSO2APIMDown` FIRING puis résolue).
3. Bilan E01-E12 (diapositive 14), conclusion (diapositive 15).
4. Revenir sur la PR lancée à 3:30 : montrer son résultat (vert jusqu'au smoke test).

> Option (si le jury le demande, 3 minutes) : relancer le test d'alerte —
> `kubectl -n argocd patch applications.argoproj.io wso2 --type merge -p '{"spec":{"syncPolicy":{"automated":null}}}'`
> puis `kubectl -n apim scale deploy -l deployment --replicas=0` ; Firing en environ 2,5 min ; pour revenir :
> `kubectl apply -f deployment-docs/manifests/argocd-application.yaml`.

## Après la séance
Fermer la PR de démo (`gh pr close <n>`) et supprimer la branche `feature/demo-live`.
