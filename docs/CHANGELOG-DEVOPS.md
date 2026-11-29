# CHANGELOG DevOps / DevSecOps

Journal des corrections apportées à la chaîne CI/CD, avec la **raison** de chaque changement.
Format : une section par phase, une entrée par correction (dépôt · fichier · quoi · pourquoi).

---

## Phase 0 — Audit et corrections bloquantes (2026-11-29, branche `feature/phase-0`)

### Préalable Git
- Création de la branche `develop` depuis `main` dans les 4 dépôts `Sab4r/*` (absente des forks) :
  le modèle Gitflow et le pipeline (`branchDevelop`) en dépendent.
- **VERSION (corrigé en C0)** : `main` contenait `4.7.0+0.5.0-SNAPSHOT` (PR upstream #27 develop→main), ce qui
  faisait échouer le garde-fou `Init` sur tout build de `main`. PR `fix/main-version` → `main` = `4.7.0+0.5.0`
  (0.5.0 est la version effectivement livrée par #27) ; PR `fix/develop-version` → `develop` = `4.7.0+0.6.0-SNAPSHOT`.
- **Incohérence de nommage des tags (documentée, non modifiée)** : les tags existants s'appellent `0.3.0` et `0.4.0`
  (sans `v`), alors que le plan de travail (phase 5) prévoit `v<version>`. Aucun tag n'est renommé, car ils sont référencés par des builds
  et des images publiées. La convention retenue est celle de `Jenkinsfile.production` (`tagName` = nom de la branche release sans préfixe, donc **sans `v`** : `0.5.0`). Le « tag final `v<version>` » de la phase 5 sera donc posé sous la forme `0.x.y`.

### Points §0.3 du plan

| # | Dépôt · fichier | Correction | Raison |
|---|---|---|---|
| 1 | app · `Dockerfile` | Suppression de `COPY ui-customization/devportal/index.jsp` | Le fichier n'existe pas → `docker build` échouait (`COPY failed: not found`). L'`index.jsp` est **généré par webpack** (`index.jsp.hbs`) pendant `build:prod` puis copié dans l'étape finale : un fichier statique aurait de toute façon référencé de mauvais bundles. |
| 2 | app · `Jenkinsfile` (Update Helm) | Ne modifie plus que `wso2-chart/values.yaml` ; `sed` ciblé sur `wso2.deployment.image.tag` (indentation 6) + vérification `grep -c == 1` | `values-gateway.yml` n'existe pas dans `wso2-apim-helm` → `sed`/`git add` échouaient. L'ancien `sed 's|tag:.*|…|'` réécrivait **toute** ligne contenant `tag:`. |
| 2b | app · `Jenkinsfile` (Update Helm) | `gitUsernamePassword` au lieu du token dans l'URL de clone ; `git config` local au lieu de `--global` | Le token apparaissait dans l'URL (process list, `.git/config` du workspace) ; `--global` modifiait la config de l'agent pour tous les jobs. |
| 3 | app · `Jenkinsfile`, `Dockerfile`, `README.md` ; helm · `README.md` ; ci-app-pipelines · 3 Jenkinsfiles + `README.md` ; deployment-docs · `README.md` | `WSO2-Project`, `apim-gitops` (cibles), `apim-gitflow`, **`apim-gitgflow`** → `Sab4r` | Les pipelines visaient des organisations qui ne sont pas les nôtres (et une faute de frappe dans `Jenkinsfile.production`) : clones / push / tags impossibles. Les liens vers la documentation d'origine `github.com/apim-gitops` (README d'organisation) sont conservés volontairement. |
| 3b | app · `Dockerfile` | Labels OCI déplacés dans l'**étape finale** ; `org.opencontainers.image.source` → `Sab4r` ; ajout `title`, `base.name` ; suppression du `version="1.0.0"` figé | Les `LABEL` étaient dans l'étape `ui-build` : ils **n'apparaissaient pas** dans l'image publiée. La version est déjà injectée par le CI (`--label version=…`). |
| 4 | app · `Dockerfile` | Suppression des 2 `COPY` admin (`dist/`, `index.jsp`) de l'étape finale, remplacés par un commentaire | Le build admin est commenté : on recopiait le `dist/` **d'origine** de l'image de base sur lui-même (vérifié dans `wso2/wso2am:4.7.0`). Couche inutile, comportement identique. |
| 5 | helm · `confs/instance-1/deployment.toml` | Bloc `[super_admin]` templatisé (Secure Vault → `$env{WSO2_ADMIN_PASSWORD}` → `adminPassword` → `fail`) | `admin`/`admin` était **codé en dur** : `values.yaml` était ignoré sur l'instance 1 (la seule déployée). |
| 5b | helm · `values.yaml` | `existingSecret.secretName: apim-secret`, clés `adminPassword`, `encryptionKey` ; `adminPassword: ""` ; `encryption.key: ""` | Exigence E11 / §0.4 : aucun secret en clair dans Git. La clé de chiffrement symétrique était aussi en clair. Les clés DB (`apimDBPassword`, `sharedDBPassword`) arrivent en phase 3. |
| 5c | helm · `values.yaml` | `repository: changeme` → `sab4r/wso2am-custom` ; tag entre guillemets | Argo CD ne pouvait pas tirer l'image custom. |
| 6 | app · `Jenkinsfile` (Init), `README.md` | `hotfix/*` : VERSION **finale** exigée (pas de suffixe), version custom = nom de branche, tag `<WSO2>_<CUSTOM>-<sha>` | `Jenkinsfile.hotfix` (ci-app-pipelines) écrit `X+Y.Z.W` sans `-SNAPSHOT` → l'ancien contrôle faisait échouer **toute** branche hotfix. Le README avait raison, le code a été aligné. |

### Autres corrections
| Dépôt · fichier | Correction | Raison |
|---|---|---|
| app · `Jenkinsfile` | `agent { label 'slave_1' }` → `agent any` (anticipé de la §1.c) | Le guide (deployment-docs §10–11) exécute les builds sur le contrôleur, aucun agent `slave_1` n'existe → le build restait en attente indéfiniment. Aligné sur ci-app-pipelines. |
| app · `README.md` | Étape *Smoke Test* marquée « non implémentée (phase 1) » ; format du tag PR corrigé (`4.7.0_0.5.0-pr42-<sha>`) ; message de commit Helm réel | La doc décrivait des comportements absents ou différents du code. |
| helm · `README.md`, `wso2-chart/README.md` | Retrait de `values-gateway.yml`, `my-values.yaml`, `default_values.yaml`, `default_openshift_values.yaml` (inexistants) ; tableau des probes aligné sur les valeurs réelles (60 s / 10 s / 5) ; section *Secrets* | Documentation non reproductible. |
| deployment-docs · `README.md` | Étape 9.1b création du Secret `apim-secret` ; image `sab4r/wso2am-custom` ; nouveau `sed` | Sans le Secret, le pod reste en `CreateContainerConfigError`. |

### Problèmes connus, non corrigés en phase 0
- **Mode HA cassé (pré-existant)** : `confs/instance-2/deployment.toml` ligne 16 contient un template malformé
  (`{{ … | quote }"${carbon.protocol}…"}`) → `helm template --set wso2.deployment.highAvailability=true` échoue
  (vérifié avant et après nos modifications). Sans impact tant que `highAvailability: false` ; à traiter avec helm-unittest (phase 1).
- `confs/instance-1/deployment.toml` ne déclare pas de bloc `[encryption]` : la clé `encryptionKey` est injectée
  (`WSO2_ENCRYPTION_KEY`) mais seule l'instance 2 l'utilise. À aligner en phase 3 (MySQL), avant toute donnée persistée.
- Mots de passe par défaut `wso2carbon` (keystores, H2) dans `deployment.toml` : valeurs publiques WSO2 ; keystores
  et H2 remplacés en phase 3/4.
- `imagePullSecrets.enabled: false` dans `values.yaml` alors que le guide (§3.3, §9.1) décrit une image privée :
  à confirmer selon la visibilité de `sab4r/wso2am-custom` sur Docker Hub.
- `npm run bootstrap` (lerna) **passe** (190 s) : on le garde ; `node:22` non épinglé par digest : phase 2 (§2.e).
- Le label `org.opencontainers.image.version` vaut `24.04` (hérité de la base Ubuntu) : le CI pose `--label version=…`
  (clé non standard). À remplacer par `org.opencontainers.image.version` / `.revision` en phase 2 (§2.e).
- Build local de ~24 min, dont 11 min pour le build webpack du Publisher : prévoir des timeouts Jenkins suffisants.


---

## C1 + Phase 1 (2026-11-29)

| # | Dépôt · fichier | Correction | Raison |
|---|---|---|---|
| P1-1 | app · `ui-customization/devportal/override/.../Base/index.jsx` | `getPasswordChangeEnabled` lit `this.context` (Settings) au lieu d'appeler le hook `useSettingsContext()` dans une méthode de classe ; retour booléen défensif | **Bug réel trouvé par le test d'erreur** « settings manquants » : appel de hook hors composant fonction (Rules of Hooks) et `TypeError` à l'ouverture du menu utilisateur quand les settings ne sont pas chargés. |
| P1-2 | helm · `confs/instance-2/deployment.toml` | Ligne `[super_admin] username` réparée | Trouvé par le test helm-unittest « highAvailability true » : le chart ne se rendait pas en mode HA (problème connu de la phase 0, désormais **corrigé et couvert**). |
| P1-3 | helm · `values.yaml` | `imagePullSecrets` activé avec le Secret existant `dockerhub-pull-secret`, aucun identifiant dans les values | Image `sab4r/wso2am-custom` privée (vérifié par l'API Docker Hub) : sans cela, `ImagePullBackOff` (point ouvert de la phase 0, **résolu**). |
| P1-4 | app · `Jenkinsfile` (Build) | `docker build --load` | Dans le conteneur Jenkins, buildx utilise le driver `docker-container` : sans `--load`, l'image reste dans le cache de build et `Inspect`/`Push` échouent (`No such image`, develop #1). |
| P1-5 | app · `Dockerfile` | Pilote `mysql-connector-j` 9.3.0 ajouté dans `repository/components/lib/` par `ADD --checksum=sha256:…` (SHA-1 recoupé avec Maven Central) | Base MySQL (E05, phase 3) ; version épinglée et intégrité vérifiée au build. |
| P1-6 | app · `Jenkinsfile` | Étapes `Unit Tests`, `Integration Tests`, `Smoke Test` (chacune via `runCheckedStep()`), `junit` + archivage des rapports | E02–E05 ; l'étape Smoke Test décrite dans le README existe enfin. |
| P1-7 | app · `docker-compose.yml`, `it/`, `conf/deployment.toml` | Pile APIM + MySQL construite par l'API Docker (scripts WSO2 copiés depuis l'image de base, `deployment.toml` intégré à une image de test) | Les bind mounts ne fonctionnent pas depuis Jenkins (docker-outside-of-docker) ; mots de passe IT générés à chaque build. |
