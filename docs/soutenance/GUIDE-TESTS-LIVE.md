---
title: "Guide pas à pas des tests en direct — soutenance"
subtitle: "Chaîne CI/CD GitOps WSO2 API Manager — tag 0.6.0"
---

# À lire d'abord

Ce guide permet à **chaque membre de l'équipe** de présenter la démonstration sans aide. Toutes les commandes ont été
**exécutées avec succès sur ce PC** le 29/11/2026 (mêmes commandes `git`, `kubectl`, `helm`, `npx`, identiques dans
PowerShell et dans Git Bash). Les durées sont **mesurées**.

Rôles proposés : **Pilote** (clavier, tape les commandes), **Présentateur** (parle, montre l'écran du jury).
Ouvrir **un terminal PowerShell** et le placer dans le dossier de travail :

```powershell
cd C:\Users\ayami\apim-workspace
```

## Le parcours d'un commit

![Parcours d'un commit : du push à la supervision](figures/parcours-commit.png){width=100%}

## Lexique (une phrase par terme)

| Terme | Explication |
|---|---|
| Webhook | Message que GitHub envoie automatiquement à Jenkins dès qu'on pousse du code (relayé ici par smee.io, car Jenkins est local). |
| Multibranch | Type de job Jenkins qui crée automatiquement un pipeline pour chaque branche et chaque pull request. |
| Quality Gate | Seuil de qualité SonarQube : s'il n'est pas respecté, le pipeline s'arrête. |
| CVSS | Note de gravité d'une vulnérabilité, de 0 à 10 ; nous bloquons à partir de 7. |
| Trivy | Scanner qui cherche les vulnérabilités connues dans l'image Docker. |
| Dependency-Check | Scanner OWASP qui cherche les vulnérabilités connues dans les bibliothèques déclarées (`package-lock.json`, `pom.xml`). |
| GitOps | Principe selon lequel l'état du cluster est décrit dans Git : on déploie en modifiant Git, pas en tapant des commandes sur le cluster. |
| Argo CD | Outil qui lit le dépôt Git (Helm) et applique automatiquement son contenu au cluster Kubernetes. |
| Smoke test | Test rapide « ça répond et ça marche » lancé juste après un déploiement. |
| Rollback | Retour à la version précédente ; chez nous par un `git revert` du commit qui a changé le tag d'image. |
| Probe | Sonde Kubernetes qui vérifie qu'un conteneur a démarré, est vivant et prêt à recevoir du trafic. |
| PVC | Demande de disque persistant : les données MySQL survivent à la suppression du pod. |
| StatefulSet | Objet Kubernetes pour les applications avec état (ici MySQL) : nom stable et disque attaché. |

\newpage

# Étape 0 — Préparation (Pilote, avant le jury)

**a. Objectif.** Vérifier que tout tourne pour une démo sans surprise.

**b. Technique.** Minikube héberge WSO2 et MySQL ; le tunnel rend `am.wso2.com` joignable ; Jenkins, SonarQube et Nexus
tournent dans Docker. Après une pause de SonarQube/Nexus, Docker Desktop peut perdre leurs ports : on les redémarre.

**c. Commandes (Pilote).**

```powershell
kubectl get pods -n apim
docker restart apim-tools-sonarqube-1 apim-tools-nexus-1
```
Dans **un second terminal PowerShell ouvert en administrateur**, laissé ouvert pendant toute la soutenance (seule commande du guide lancée par toi et non par l'outil de préparation ; vérifiée par la Gateway qui répond 200) :
```powershell
minikube tunnel -p apim
```

**d. À l'écran.** `apim-mysql-0` et `wso2am-…` en `1/1 Running`.

**f. Durée.** 1 min (le redémarrage de SonarQube prend environ 60 s).

**g. Si ça plante.** Pods absents → `minikube start -p apim` puis attendre 3 min ; montrer `docs/captures/15a`.

# Étape 1 — Tests unitaires (Jest)

**a. Objectif.** Prouver que les surcharges React sont testées automatiquement (**E04**).

**b. Technique.** Jest exécute 14 tests sur les composants Footer et Base du Publisher et du DevPortal, dans un
navigateur simulé (jsdom). Il mesure la couverture : la part des lignes de notre code exécutée par les tests.
Les mêmes tests tournent dans l'étape « Unit Tests » de Jenkins.

**c. Commandes (Pilote).**
```powershell
cd C:\Users\ayami\apim-workspace\wso2-apim-app\ui-customization
npx jest --ci --silent --coverage --coverageReporters=text-summary
```

**d. À l'écran.** `Tests: 14 passed, 14 total` et `Lines : 76.85%`. Référence : capture 05 (rapport JUnit dans Jenkins).

**e. À dire.** « Voici nos tests unitaires : quatorze tests sur les composants que nous avons personnalisés, dont des
cas d'erreur. La couverture de notre code est de 77 %. L'un de ces tests a d'ailleurs trouvé un vrai bug. »

**f. Durée.** 11 s.

**g. Si ça plante.** « jest introuvable » → `node_modules` manquant : ne pas installer en direct ; montrer le rapport
JUnit du dernier build `develop` dans Jenkins (onglet 2).

**h. Question.** « Pourquoi pas 100 % de couverture ? » → « On teste nos surcharges, pas le code de WSO2 ; on vise les
comportements importants, l'objectif était 60 %. »

# Étape 2 — Tests du chart Helm

**a. Objectif.** Prouver que la configuration de déploiement est testée avant d'aller sur le cluster (**E04**, **E09**).

**b. Technique.** helm-unittest génère les manifests Kubernetes à partir du chart et vérifie 12 règles : tag d'image,
secrets lus depuis le Secret, probes, MySQL avec volume persistant, haute disponibilité. Rien n'est déployé.

**c. Commandes (Pilote).**
```powershell
helm unittest C:\Users\ayami\apim-workspace\wso2-apim-helm\wso2-chart
```

**d. À l'écran.** `Tests: 12 passed, 12 total`. Référence : capture 04a (checks du pipeline du chart).

**e. À dire.** « Le chart Helm a aussi ses tests : on vérifie par exemple que les mots de passe viennent d'un Secret
et que MySQL a bien un disque persistant. »

**f. Durée.** 3 s.

**g. Si ça plante.** `helm` introuvable → montrer la capture 04a (PR #2 du chart, checks verts).

**h. Question.** « Que teste-t-on exactement ? » → « Le rendu des manifests : bonnes valeurs, pas de secret en clair,
probes présentes, une seule instance quand la HA est désactivée. »

# Étape 3 — Blocage du pipeline par un test rouge

**a. Objectif.** Prouver qu'un test en échec **bloque** la chaîne (**E02**, **E03**, **E04**).

**b. Technique.** `git push` → webhook GitHub → smee → Jenkins multibranch crée le job `demo-blocage` → étape Unit
Tests → un test échoue → les étapes suivantes (build, intégration, publication, déploiement) ne s'exécutent pas →
le GitHub Check passe au rouge. La branche contient un seul test volontairement faux (texte attendu du footer).

**c. Commandes (Pilote).**
```powershell
cd C:\Users\ayami\apim-workspace\wso2-apim-app
git checkout demo-blocage
git push -u origin demo-blocage
```
Puis ouvrir http://localhost:9000/job/wso2-apim-app/job/demo-blocage/

**d. À l'écran.** Stage View : `Unit Tests` en rouge, étapes suivantes grisées « skipped » ; dans la console
`Tests: 1 failed, 13 passed`. Références : captures 04b, 04c, 04d (même démonstration, PR-6 #1).

**e. À dire.** « Je pousse une modification qui casse un seul test. Le webhook déclenche Jenkins tout seul. Le test
échoue, et tout ce qui suit est sauté : rien n'est construit, publié ni déployé. »

**f. Durée.** Rouge visible **290 s** après le push (dont environ 4 min de clone du dépôt, qui est volumineux).
Pendant l'attente, montrer les captures 04b/04c/04d et expliquer.

**g. Si ça plante.** Pas de build après 1 min → dans Jenkins, job `wso2-apim-app` → **« Scan Multibranch Pipeline
Now »** (ou, si le job `demo-blocage` existe déjà, **« Lancer un build »**). Preuve de secours : captures 04b/c/d.

**h. Question.** « Et si quelqu'un fusionne quand même ? » → « Impossible : les rulesets GitHub exigent le check
Jenkins vert pour fusionner sur develop et main. »

# Étape 4 — Correction : le pipeline repasse au vert (intégration comprise)

**a. Objectif.** Montrer que la correction relance toute la chaîne, y compris les **tests d'intégration**
WSO2 + MySQL (**E04**, **E05**, **E06**, **E08**, **E11**).

**b. Technique.** `git revert` annule le commit fautif ; le push relance le pipeline : tests unitaires, gitleaks,
SonarQube et Quality Gate, Dependency-Check, build de l'image, Trivy, puis docker compose démarre WSO2 + MySQL et
pytest crée une vraie API et vérifie la ligne dans la table `AM_API`. Enfin, un smoke test valide l'image.

**c. Commandes (Pilote).**
```powershell
git revert --no-edit HEAD
git push origin demo-blocage
git checkout develop
```

**d. À l'écran.** Unit Tests vert (4 min 27 s après le push), puis la suite des étapes ; dans la console
`4 passed` pour l'intégration. Références : captures 02b (pipeline complet), 05b (intégration 4/4).

**e. À dire.** « On annule l'erreur avec un revert, et la chaîne repart. Les tests d'intégration démarrent un vrai
WSO2 avec MySQL, créent une API par l'API REST et vérifient qu'elle est bien enregistrée en base. »

**f. Durée.** Unit Tests vert : 4 min 27 s ; intégration 4/4 : 11 min 34 s (début à 8 min 30 s) ; build vert complet : 13 min 09 s.
→ Trop long pour le live : laisser tourner et **revenir dessus à la fin** de la soutenance.

**g. Si ça plante.** Build trop lent ou rouge pour une raison externe (réseau) → montrer le dernier build vert de
develop (onglet 2, capture 02b) et le rapport « Résultats des tests » (unitaires + intégration).

**h. Question.** « Pourquoi des tests d'intégration en plus des unitaires ? » → « Les unitaires testent nos composants
isolés ; l'intégration prouve que WSO2 fonctionne vraiment avec MySQL et que ses API répondent. »

# Étape 5 — Déploiement et smoke tests (Kubernetes)

**a. Objectif.** Montrer l'application déployée par GitOps et vérifiée après déploiement (**E09**, bonus GitOps).

**b. Technique.** Jenkins a écrit le tag d'image dans le dépôt Helm ; Argo CD l'a appliqué : un Deployment WSO2 et un
StatefulSet MySQL avec disque persistant. Le smoke test appelle `/services/Version`, puis fait un vrai parcours métier :
création d'un client OAuth, obtention d'un jeton, liste des API de la Publisher.

**c. Commandes (Pilote).**
```powershell
kubectl get pods,svc -n apim -o wide
kubectl get deploy,statefulset -n apim
kubectl -n apim rollout history deploy wso2am-wso2am-all-in-one-am-deployment-1
& "C:\Program Files\Git\bin\bash.exe" -lc 'export WSO2_ADMIN_PASSWORD=$(grep ^WSO2_ADMIN_PASSWORD= ~/.apim-secrets/secrets.env | cut -d= -f2-); BASE_URL=https://am.wso2.com sh /c/Users/ayami/apim-workspace/wso2-apim-app/scripts/smoke-k8s.sh'
```
(La dernière commande lit le mot de passe dans le fichier local, sans jamais l'afficher.)

**d. À l'écran.** Pods `Running`, `statefulset.apps/apim-mysql 1/1`, révisions du déploiement, puis
`[smoke] 1/2 health OK` et `[smoke] 2/2 business OK`. Puis Argo CD (onglet) : Synced / Healthy (capture 14), DevPortal
avec le footer de marque (capture 18a). Références : captures 15a, 16a.

**e. À dire.** « Ici, personne n'a déployé à la main : Jenkins a écrit la version dans Git, et Argo CD l'a appliquée.
Le smoke test vérifie que WSO2 répond et qu'un vrai appel métier fonctionne. »

**f. Durée.** 3 s.

**g. Si ça plante.** `health` KO → vérifier que le tunnel tourne (étape 0) ; sinon montrer les captures 15a et 16a.

**h. Question.** « Pourquoi Jenkins ne déploie-t-il pas lui-même ? » → « Moindre privilège et traçabilité : Jenkins n'a
qu'un accès en lecture au cluster ; tout changement passe par Git, donc on sait toujours ce qui tourne. »

# Étape 6 — Rollback

**a. Objectif.** Montrer qu'on sait revenir en arrière rapidement et proprement (**E09**).

**b. Technique.** En GitOps, revenir en arrière, c'est annuler le commit qui a changé le tag d'image (`git revert`) ;
Argo CD voit le changement et redéploie l'image précédente. Si les smoke tests post-déploiement échouent, le pipeline le
fait tout seul (`scripts/rollback.sh`, commit marqué `[skip ci]` pour ne pas relancer de build). La démonstration a été
faite avec un tag cassé (`bad0000`) ; en direct, on montre l'historique.

**c. Commandes (Pilote).**
```powershell
kubectl -n apim rollout history deploy wso2am-wso2am-all-in-one-am-deployment-1
```
Puis Argo CD (onglet) → **History and Rollback**.

**d. À l'écran.** Historique Argo CD : révision avec `bad0000`, puis retour à l'image saine. Références : captures 17a, 17b.

**e. À dire.** « On a testé le pire : une image cassée en production. Le retour arrière est un simple revert dans Git ;
Argo CD remet l'ancienne version, et tout reste tracé. »

**f. Durée.** 1 min (montrer l'historique).

**g. Si ça plante.** Argo CD inaccessible → captures 17a et 17b.

**h. Question.** « Le rollback ne relance-t-il pas une boucle de builds ? » → « Non : le revert est dans le dépôt Helm,
marqué `[skip ci]`, et il ne déclenche pas le pipeline applicatif. »

# Étape 7 — Alerte de supervision

**a. Objectif.** Prouver que la supervision détecte une panne (**E10**).

**b. Technique.** Une sonde (blackbox exporter) appelle `/services/Version` toutes les 15 s. Si elle échoue pendant 30 s,
Prometheus déclenche l'alerte `WSO2APIMDown`. Pour la démo, on suspend la synchronisation automatique d'Argo CD (sinon il
remet WSO2 immédiatement), puis on met WSO2 à zéro réplica.

**c. Commandes (Pilote).** Dans **un terminal dédié**, à laisser ouvert :
```powershell
kubectl -n monitoring port-forward svc/kps-prometheus 19090:9090
```
Puis, dans le terminal principal :
```powershell
kubectl -n argocd patch applications.argoproj.io wso2 --type merge --patch-file C:\Users\ayami\apim-workspace\deployment-docs\manifests\demo-suspend-autosync.json
kubectl -n apim scale deploy wso2am-wso2am-all-in-one-am-deployment-1 --replicas=0
```
Ouvrir http://localhost:19090/alerts?search=WSO2 et https://grafana.wso2.com/d/wso2-apim. Pour revenir :
```powershell
kubectl apply -f C:\Users\ayami\apim-workspace\deployment-docs\manifests\argocd-application.yaml
kubectl get pods -n apim
```
(Relancer `kubectl get pods -n apim` toutes les 20 s, jusqu'à voir le pod WSO2 en `1/1 Running`.)

**d. À l'écran.** Alerte `WSO2APIMDown` en **FIRING** (rouge) ; sur Grafana, WSO2 passe à DOWN, puis revient. Références :
captures 20a (FIRING), 20c (DOWN), 20e (retour).

**e. À dire.** « Je simule une panne en arrêtant WSO2. La sonde le détecte et l'alerte passe en rouge en environ
2 minutes. Je remets la synchronisation Argo CD : il redémarre WSO2 tout seul, et l'alerte se résout. »

**f. Durée.** FIRING après **126 s** (WSO2 répond encore environ 70 s pendant son arrêt propre, puis 30 s de `for` et l'évaluation Prometheus toutes les 30 s ; la règle est passée de 2 min à 30 s pour la démo) ; WSO2 de nouveau Running après 2 min 37 s (alerte résolue à 3 min 49 s).

**g. Si ça plante.** L'alerte ne passe pas en FIRING → montrer la capture 20a ; WSO2 ne revient pas → relancer la commande
`kubectl apply -f …argocd-application.yaml` et attendre ; sinon `kubectl -n apim scale deploy
wso2am-wso2am-all-in-one-am-deployment-1 --replicas=1`.

**h. Question.** « Pourquoi une sonde externe plutôt qu'un agent dans WSO2 ? » → « Elle mesure ce que voit l'utilisateur,
et elle ne demande pas de reconstruire l'image WSO2. »

# Étape 8 — Nettoyage (Pilote, après la démo)

**a. Objectif.** Remettre la démo dans l'état « prêt à pousser » pour une nouvelle répétition.

**b. Technique.** On supprime la branche `demo-blocage` sur GitHub et en local, puis on la recrée depuis `develop` avec le
même commit cassé (conservé sous le tag local `demo-blocage-commit`), sans la pousser.

**c. Commandes (Pilote).**
```powershell
cd C:\Users\ayami\apim-workspace\wso2-apim-app
git checkout develop
git pull --ff-only origin develop
git push origin --delete demo-blocage
git branch -D demo-blocage
git checkout -b demo-blocage
git cherry-pick demo-blocage-commit
git checkout develop
```

**d. À l'écran.** `git log --oneline -1 demo-blocage` affiche `test: démo blocage pipeline`.

**f. Durée.** 4 s.

**g. Si ça plante.** « branche distante introuvable » → elle est déjà supprimée : continuer à la ligne suivante.

# Check-list « 30 minutes avant »

- [ ] Docker Desktop démarré ; `kubectl get pods -n apim` → 2 pods `1/1 Running`.
- [ ] Terminal **administrateur** : `minikube tunnel -p apim` (laissé ouvert).
- [ ] `docker restart apim-tools-sonarqube-1 apim-tools-nexus-1`, puis attendre 1 min.
- [ ] Jenkins inactif (aucun build en cours) : http://localhost:9000
- [ ] `git -C C:\Users\ayami\apim-workspace\wso2-apim-app branch` → on est sur `develop`, `demo-blocage` existe.
- [ ] Les onglets de `docs/soutenance/onglets.txt` ouverts et connectés.
- [ ] Notifications Windows coupées, zoom navigateur 110 %, police du terminal agrandie.
- [ ] Vidéo de secours `docs/soutenance/demo-secours.mp4` et `docs/captures/preuves.pdf` prêts à ouvrir.

# Check-list « après la soutenance »

- [ ] Si l'alerte a été jouée : `kubectl apply -f C:\Users\ayami\apim-workspace\deployment-docs\manifests\argocd-application.yaml`, puis vérifier WSO2 `Running`.
- [ ] Étape 8 (nettoyage de `demo-blocage`).
- [ ] Fermer le terminal du port-forward Prometheus et celui du tunnel.
- [ ] Ne laisser aucun mot de passe affiché à l'écran ; fermer `secrets.env`.

# Annexe — scripts raccourcis (non exécutés lors des tests de ce guide)

Les scripts PowerShell `deployment-docs/scripts/tests-live.ps1`, `demo-k8s.ps1`, `demo-alerte.ps1` et `demo-reset.ps1`
regroupent les commandes ci-dessus. Ils n'ont **pas** été exécutés pendant la préparation de ce guide : **les lancer une
fois en répétition** avant de s'en servir. Sinon, utiliser les commandes des étapes, qui ont toutes été testées.
