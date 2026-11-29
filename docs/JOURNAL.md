# Journal d'exécution (mode autonome)

Une entrée par point de contrôle : date · ce qui est fait · preuves · problèmes.
Les décisions qui demandent une action du propriétaire sont marquées **⚠️ ACTION PROPRIÉTAIRE**.

---

## 2026-11-29 — C0 : clôture de la phase 0

**Fait**
- Phase 0 (audit, 6 corrections §0.3, docs) commitée sur `feature/phase-0` dans les 4 dépôts
  (détail : `docs/CHANGELOG-DEVOPS.md`).
- `gitleaks` 8.30.1 sur l'historique complet + l'arbre de travail des 4 dépôts et du workspace.
- `.gitleaksignore` justifié par dépôt ; `.apim-secrets/`, `*.pem`, `*.key`, `secrets.env` ajoutés à tous les `.gitignore`.

**Résultats gitleaks (avant allowlist)**

| Dépôt | Constat | Qualification |
|---|---|---|
| wso2-apim-app | 6 × `generic-api-key` (commit `618e628`, upstream) | Faux positifs : `keys.json` de dev WSO2 (fichier supprimé depuis), avatars/scopes dans des bundles minifiés |
| wso2-apim-helm | 1 × `generic-api-key` (commit `51a7b5c`, 2026-08-10, upstream) | **Fuite réelle** : PAT Docker Hub (`dckr_pat_…`) du compte `sab4r` dans `values-gateway.yml` (supprimé en `b14330f`) |
| deployment-docs | `private-key` + `kubernetes-secret-yaml` (`manifests/custom-gateway.yml`) | Certificat d'exemple WSO2 autosigné `CN=*.wso2.com` (public). Remplacé par un certificat généré localement en C1 |
| workspace | `generic-api-key` dans `setup-env.ps1` | Faux positif (noms de dépôts) |

**⚠️ ACTION PROPRIÉTAIRE — révoquer le PAT Docker Hub**
- Le token est public depuis août 2026 dans `Sab4r/wso2-apim-helm` **et** `apim-gitops/wso2-apim-helm`
  (dépôts publics). Il faut le considérer comme compromis.
- Remédiation : Docker Hub → Account settings → Personal access tokens → révoquer le token créé vers le 2026-08-10,
  puis en créer un nouveau (Read/Write) pour Jenkins, à déposer dans `~/.apim-secrets/dockerhub-token`.
- Choix retenu : **pas de réécriture d'historique** (des copies publiques existent déjà, donc l'opération n'apporte rien
  et elle est irréversible, cf. §D.3). L'empreinte est ignorée dans `.gitleaksignore` pour ne pas bloquer les pushes ;
  tout **nouveau** secret reste bloquant.
- L'utilisateur a demandé de ne plus être interrompu : la décision est tracée ici et rappelée dans le récapitulatif final.

### Incident C0 : les « copies » Sab4r de app et helm étaient des redirections vers upstream
- Constat : `Sab4r/wso2-apim-app` et `Sab4r/wso2-apim-helm` renvoyaient vers `apim-gitops/*` (même identifiant de dépôt :
  le dépôt avait été transféré à l'organisation). Le premier `git push origin feature/phase-0` est donc arrivé
  **sur upstream**.
- Correction immédiate : suppression des 2 branches `feature/phase-0` poussées par erreur sur `apim-gitops/*`
  (rien d'autre n'a été touché). La branche `develop` d'apim-gitops (même SHA que `main`) date d'une session précédente
  et a été laissée en place.
- Création de vraies copies **non-fork** `Sab4r/wso2-apim-app` et `Sab4r/wso2-apim-helm` (publiques, comme les 2 autres dépôts),
  pour que `gh pr create` ne puisse jamais cibler l'organisation par défaut.
- `wso2-apim-helm` : la protection push de GitHub refuse l'historique, qui contient le PAT Docker Hub. La copie démarre donc
  d'un commit d'import (`2f7931d`, arbre identique à `apim-gitops@b14330f`), sur lequel les commits de la phase 0
  ont été rejoués (arbre final vérifié identique). L'historique complet reste disponible sur apim-gitops et en local
  (`backup/phase-0-pre-import`). Aucun historique distant n'a été réécrit.
- Garde-fou ajouté : avant chaque push, `gh api repos/Sab4r/<repo> -q .full_name` doit renvoyer `Sab4r/<repo>`.

### VERSION
- PR `fix/main-version` → main : `4.7.0+0.5.0` ; PR `fix/develop-version` → develop : `4.7.0+0.6.0-SNAPSHOT`.
- Tags `0.3.0`/`0.4.0` sans `v` : conformes à `Jenkinsfile.production`, rien n'est renommé (voir CHANGELOG-DEVOPS).


---

## 2026-11-29 — C1 : infrastructure locale (en cours)

**Fait**
- Scripts idempotents `deployment-docs/scripts/00…07` (bash) : Minikube profil `apim` (8 Go / 4 CPU ; l'ancien profil
  `minikube` de 6 Go est conservé, rien n'est supprimé), Envoy Gateway v1.7.0, Argo CD (chart 10.20.0, app v3.6.3),
  secrets K8s, outils Docker, accès Jenkins → cluster, configuration Sonar/Nexus par API.
- TLS : CA locale `apim-gitops-local-ca` + certificat `*.wso2.com` signé (les domaines `*.wso2.com` sont HSTS) ;
  le certificat d'exemple WSO2 a été retiré de `manifests/custom-gateway.yml`. CA importée par le propriétaire :
  `https://argocd.wso2.com` est validé par le magasin Windows (HTTP 200, vérification OK).
- Jenkins as code : image `tools/jenkins` (plugins + helm, helm-unittest, kubectl, argocd, trivy, gitleaks,
  sonar-scanner, Dependency-Check, Maven, Node 22, newman), JCasC sans aucune valeur secrète (fichiers montés
  dans `/run/secrets`), jobs job-dsl : multibranch `wso2-apim-app`, `wso2-apim-helm`, dossier `gitflow/`
  (release, production, hotfix).
- GitHub App `apim-gitops-jenkins-sab4r` (id 5975341) créée par le flux manifest (serveur local
  `tools/github-app/callback-server.mjs`) et installée sur les 4 dépôts ; credentials `github-app-jenkins` et
  `github-credentials` de type GitHub App ; le token `gh` du propriétaire a été retiré de Jenkins.
- Webhooks GitHub → smee.io → Jenkins sur `wso2-apim-app` et `wso2-apim-helm` ; livraisons `ping`, `push` et
  `pull_request` en 200.
- Preuve des GitHub Checks : PR `Sab4r/wso2-apim-helm#2` → checks `helm-lint`, `helm-unittest`, `trivy-config`,
  `Jenkins` au vert ; PR #2 (→ develop) puis #3 (develop → main) fusionnées.
- Argo CD : AppProject `wso2-project` + Application `wso2` déclaratives (autosync, selfHeal, prune) sur
  `Sab4r/wso2-apim-helm@main` → **Synced / Healthy**, pod WSO2 `Running 1/1`, `https://am.wso2.com/services/Version` → 200.
- SonarQube 26.11 (Community Build, pas de tag LTA) : mot de passe admin, token d'analyse, webhook signé.
- Nexus 3.98.3 (port hôte 8082) : admin, EULA CE, accès anonyme coupé, `helm-hosted`, rôle + utilisateur `ci-deployer`.
- ServiceAccount `jenkins-deployer` : lecture seule sur `apim` (vérifié depuis le conteneur Jenkins : list pods
  `apim` = yes, delete = no, `argocd` = no) ; compte Argo CD `jenkins` (get/sync).

**Problèmes et corrections**
| Problème | Correction |
|---|---|
| Plugin helm : `--verify` inconnu (helm 3.19) | option retirée du Dockerfile Jenkins |
| JCasC : `excludeClientIPFromCrumb` n'existe plus → Jenkins 503 | `crumbIssuer: standard` ; JCasC monté en volume |
| Port 8081 occupé par un service Windows local | Nexus publié sur 8082 (service local non touché) |
| SonarQube : mot de passe sans caractère spécial refusé ; webhook vers adresse privée refusé | mot de passe complété ; `sonar.validateWebhooks=false` (choix documenté, runbook §10) |
| Git Bash réécrit `/nexus-data/...` et les chemins `--env-file` | `MSYS_NO_PATHCONV` ciblé, `docker exec` sur l'id du conteneur |
| Premier scan multibranch : build automatique de toutes les branches (dont `main`) | builds `main` et branches déjà fusionnées interrompus avant tout push ; seul `develop` conservé |
| Build `develop` #1 : `No such image` à l'étape Inspect | buildx (driver docker-container) : ajout de `docker build --load` (PR wso2-apim-app #4) |
| Token Docker Hub « read-only public » → `ImagePullBackOff` (`insufficient scopes`) | nouveau token Read & Write ; push de test réussi ; `03-secrets.sh` + `04-tools.sh` réappliqués |
| `secrets.env` écrasé lors d'une édition manuelle (09:00) | valeurs récupérées depuis leurs copies déployées (Secret `apim-secret`, fichiers Jenkins) ; mots de passe admin Sonar, Nexus, Argo CD et Grafana régénérés ; Sonar et Nexus re-provisionnés sur des volumes `*-v2` (v1 conservés) ; sauvegarde `secrets.env.bak` à chaque écriture |
| Nexus : verrouillage 429 après des connexions en échec | redémarrage du conteneur (verrou en mémoire) ; le script attend sans réessayer de mauvais mot de passe |
| Mot de passe `ci-deployer` affiché dans une trace de débogage | **rotation immédiate** (Nexus + Jenkins `nexus-creds`) ; plus de `bash -x` sur les scripts qui manipulent des secrets |

**Inventaire des secrets après l'incident `secrets.env` (2026-11-29)**
| Secret | État | Appliqué à |
|---|---|---|
| Token Docker Hub | nouveau (Read & Write) | `dockerhub-pull-secret`, Jenkins `dockerhub-credentials` |
| Admin Jenkins | intact (récupéré) | JCasC |
| Admin Nexus | régénéré | Nexus v2 |
| `ci-deployer` Nexus | régénéré (rotation) | Nexus v2, Jenkins `nexus-creds` |
| Admin Sonar, token d'analyse | régénérés | Sonar v2, Jenkins `sonar-token` |
| Secret webhook Sonar, mot de passe Postgres Sonar | intacts | Sonar v2, Jenkins |
| Admin Argo CD | régénéré | Argo CD (Helm) |
| Token Argo CD `jenkins` | intact (vérifié : GET application = 200) | Jenkins `argocd-token` |
| Admin WSO2, clé de chiffrement, MySQL root/apim | intacts (récupérés du Secret `apim-secret`) | `apim-secret` |
| Admin Grafana | régénéré (Grafana pas encore déployé) | phase 4 |
| Clé GitHub App, URL smee | intactes (fichiers séparés) | Jenkins, compose |

**Confidentialité**
- Dépôt `apim-devops-workspace` passé en privé ; les fichiers de travail locaux n'y sont plus suivis.
- Les 4 dépôts ignorent ces fichiers ; aucun n'est suivi. Dans l'historique amont (antérieur à ce travail) :
  un fichier de travail local ajouté puis supprimé dans `ci-app-pipelines` (commits `d78ab7c`, `80e60c2`, juillet-août 2026,
  autre auteur) et un fichier de configuration embarqué dans un paquet npm (`node_modules/selfsigned/…`,
  commit `618e628`) dans `wso2-apim-app`. Signalé au propriétaire, pas de réécriture d'historique.

---

## 2026-11-29 (10:20) — Point de contrôle C1 terminé, phase 1 en cours, arrêt §D.5

**C1 terminé**
- Bout en bout validé : commit sur develop (PR #4 fusionnée) → webhook → build `wso2-apim-app/develop #2` (SUCCESS)
  → push `sab4r/wso2am-custom:4.7.0_0.6.0-SNAPSHOT-ced3b26ed` → commit GitOps `ce1b555` sur `wso2-apim-helm@main`
  → Argo CD Synced/Healthy → pod `Running 1/1` → `https://am.wso2.com/services/Version` = 200 (capture 16a).
- Startup probe trop courte (110 s) → boucle de redémarrages du nouveau pod ; budget porté à 6 min par PR
  (`wso2-apim-helm#5`, `#6`), vérifié par helm-unittest.
- Rulesets `protect-main-develop` actifs sur les 4 dépôts (PR obligatoire, pas de force-push ni de suppression,
  check `Jenkins` requis pour app et helm, GitHub App Jenkins en bypass) — capture 01d.
- Outillage de captures publié (`deployment-docs#3`) ; captures 01a-d, 03b, 04a, 16a vérifiées une à une.

**Phase 1 (en cours, branche `feature/phase-1`, non poussée)**
- Tests unitaires : 14 tests Jest (3 suites), couverture lignes 76,8 % ; helm-unittest 9 assertions de tests (8 tests).
- Tests d'intégration écrits : `docker-compose.yml` (MySQL 8.0.46 + APIM + runner pytest), scripts WSO2 copiés depuis
  l'image de base, `conf/deployment.toml` MySQL (`$env{}`), pilote `mysql-connector-j` 9.3.0 (SHA-256 vérifié),
  `scripts/wait-for-apim.sh`, 4 scénarios pytest (DCR + token + création API + ligne `AM_API`, publication + DevPortal,
  401 sans token, 400 payload invalide).
- Jenkinsfile : étapes `Unit Tests`, `Integration Tests`, `Smoke Test` via `runCheckedStep()`, JUnit + archives.

**Arrêt (§D.5 ressources)** : pendant le build local de l'image (webpack ~6 Go) avec Minikube (8 Go) et la pile
d'outils (~3 Go), le moteur Docker Desktop ne répond plus (HTTP 500 sur toutes les routes de l'API). Aucune commande
`wsl` ni redémarrage forcé lancé (consigne). Options proposées au propriétaire dans `A-FAIRE-PAR-SABER.md`.

---

## Incidents (builds Jenkins `wso2-apim-app/develop`)

| Build | Date (UTC) | Résultat | Cause | Correction / suite |
|---|---|---|---|---|
| #1 | 2026-11-29 07:34 | ❌ échec à `Inspect Image` (`No such image`) | Dans le conteneur Jenkins, buildx utilise le driver `docker-container` : sans `--load`, l'image reste dans le cache de build et n'arrive pas dans le démon | `docker build --load` (PR `wso2-apim-app#4`, fusionnée) |
| #2 | 2026-11-29 08:33 | ✅ vert de bout en bout (déclenché par webhook « Push event to branch develop ») | — | **Preuve C1.10** : push `sab4r/wso2am-custom:4.7.0_0.6.0-SNAPSHOT-ced3b26ed` → commit GitOps `ce1b555` → Argo CD Synced/Healthy → pod `Running` (capture 16a) |
| #3 | 2026-11-29 09:02 | ❌ tué à l'étape `Build` après 51 min | Relancé par un rechargement JCasC (doublon de #2) ; build en parallèle d'un build local → saturation mémoire de la VM Docker Desktop (15,5 Go), moteur figé (HTTP 500) | Docker Desktop redémarré, `.wslconfig` porté à 22 Go / 8 CPU par le propriétaire ; **verrou `heavy`** (Lockable Resources dans le pipeline + `deployment-docs/scripts/heavy.sh` en local) : un seul gros process à la fois, SonarQube et Nexus en pause pendant les builds d'image et les tests d'intégration ; IP de Jenkins fixée sur le réseau Minikube (192.168.58.100) après un conflit d'adresse au redémarrage. Aucun build relancé à la main (le #2 suffit comme preuve). |

---

## 2026-11-29 12:25 — Point de 2 h (mode « livrable minimal mais réel »)

**Fait**
- Phase 1 ✅ : PR `wso2-apim-app#5` fusionnée ; build **PR-5 #2** vert (Unit 14/14, Build, Integration 4/4 sur WSO2 + MySQL,
  Smoke Test) ; build **develop #4** vert de bout en bout (push `4.7.0_0.6.0-SNAPSHOT-6f10ed244`, commit GitOps `446867d`).
- Démo du test rouge ✅ : PR `wso2-apim-app#6`, build **PR-6 #1** en échec à Unit Tests, étapes aval sautées, check
  `unit-tests` en FAILURE (captures 04b-d) ; PR fermée sans fusion.
- Phase 3 ✅ : MySQL 8.0.46 dans le chart (StatefulSet + PVC 2 Gi + Service + init WSO2), WSO2 branché dessus
  (`wso2-apim-helm#7`, `#8`), smoke tests post-déploiement (santé + DCR/token/Publisher), persistance prouvée après
  suppression du pod MySQL (capture 15a), rollback GitOps démontré : tag cassé → `scripts/rollback.sh` → revert
  `[skip ci]` → Argo CD revient à `6f10ed244` (captures 17a-b). Étapes `Wait Argo CD Sync` / `Post-deploy Smoke Tests`
  / rollback automatique ajoutées au Jenkinsfile (branche phase 2).
- Option A permanente : verrou `heavy` (Lockable Resources) + `heavy.sh`, Sonar/Nexus en pause pendant les builds.
- Supervision : Applications Argo CD créées (kube-prometheus-stack, blackbox, règles, dashboard).
- Clé NVD injectée (JCasC `nvd-api-key`) ; mise à jour NVD unique en cours (cache `dc-data`), pipeline en `--noupdate`.

**Reste** : PR phase 2 (Sonar avant/après + Quality Gate, Dependency-Check, Trivy, Nexus), test d'alerte WSO2Down,
livrables (PREUVES, runbook, plan du rapport, script de démo, PDF).

**Risques** : premier passage Sonar (Quality Gate) et Trivy (CVE amont de l'image WSO2) — exceptions documentées si
besoin ; mémoire du cluster avec la supervision (WSO2 3 Gi + MySQL 1 Gi + Prometheus 1 Gi sur 8 Go).

---

## 2026-11-29 14:20 — Point de 2 h

**Fait** : phase 2 fusionnée (PR #7) ; démonstrations de blocage réelles (PR-7 #1 Dependency-Check, PR-7 #2 Trivy) ;
Sonar avant/après ; **develop #6 vert de bout en bout** (Nexus 0.6.0-SNAPSHOT, push, Update Helm, Wait Argo CD Sync,
Post-deploy Smoke Tests) ; supervision installée et alerte `WSO2APIMDown` testée (Firing → résolue) ; rollback GitOps ;
release Gitflow 0.6.0 (`release/0.6.0` → `main`, tag `0.6.0`) ; livrables (plan du rapport, script de démo, runbook).

**Incidents**
| Build / job | Cause | Correction |
|---|---|---|
| develop #5 | Argo CD : le compte `jenkins` n'avait pas `projects, get` (PermissionDenied à « Wait Argo CD Sync ») | rôle `ci` complété (`02-argocd.sh`) → develop #6 vert |
| gitflow/release #1 (avant correction) | `Jenkinsfile.release` : bloc `parameters` en double (erreur de compilation, pré-existant) | doublon supprimé (`ci-app-pipelines#3`, `#4`) |
| gitflow/production #2 | conflit `VERSION` main (0.5.0) / release (0.6.0) | `main` fusionnée dans `release/0.6.0` en gardant 0.6.0 |
| gitflow/production #3 | conflit `VERSION` au retour dans develop (déjà en 0.7.0-SNAPSHOT) — main, tag et push OK | PR `chore/merge-release-0.6.0` (develop garde sa version) |
| main #2 | analyses Sonar concurrentes develop/main sur le même projet Community (« date antérieure ») | relance (main #3) + verrou `sonar` autour de SonarQube/Quality Gate |
| Docker Desktop | `docker pause`/`unpause` casse les redirections de port de Sonar/Nexus vers l'hôte | `docker restart` avant d'ouvrir les interfaces (runbook §9) |

**Reste** : release Nexus 0.6.0 (main #3), captures 08 et 10, PDF des preuves.
**Risques** : durée du build main (un seul gros process à la fois).

---

## 2026-11-29 15:00 — Livrables de soutenance

**Fait**
- Release 0.6.0 : `gitflow/release` puis `gitflow/production` (corrections : bloc `parameters` en double, conflits
  `VERSION`) → tag `0.6.0` (commit `4840f02be`) ; **main #3 vert** : Nexus `apim-customization:0.6.0` (maven-releases),
  image `4.7.0_0.6.0` + `latest`, GitOps `eebc257`, Argo CD Synced, smoke post-déploiement 2/2.
- develop #6 vert de bout en bout après correction du rôle Argo CD CI (develop #5).
- Livrables : `docs/rapport/rapport.pdf` (24 p., sommaire, liste des figures, numéros de page) + `.docx` ;
  `docs/rapport/annexes/fiche-repartition.pdf` (+ déclarations d'originalité et IA) ; `docs/rapports/` (exports
  horodatés : JUnit, couverture, Sonar, Dependency-Check, Trivy, gitleaks, console main #3, dashboard Grafana) ;
  `docs/soutenance/soutenance.pdf` (15 diapositives) + `.pptx` avec notes ; `demo-script.md` ; `demo-secours.mp4`
  (3 min 15, 720p, sous-titres) ; `questions-reponses.md` ; `docs/captures/preuves.pdf` (39 captures).
- Contrôles : aucune mention interdite ni secret dans les PDF, la vidéo (images clés vérifiées) et les exports (gitleaks).
- Pipeline : verrou `sonar` ; mots de passe des tests d'intégration retirés des traces (`set +x`).
