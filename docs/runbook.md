# Runbook — exploitation de la chaîne apim (fork Sab4r)

> Squelette créé en phase 0, complété à chaque phase (version finale : phase 5).
> Les actions à faire dans une interface (GitHub, Jenkins, Sonar, Nexus, Argo CD) sont marquées
> **🛑 action manuelle** : elles ne sont jamais simulées par l'automatisation.
> Aucune valeur secrète dans ce document : uniquement des **noms** de credentials et des valeurs fictives.

## Sommaire
1. [Prérequis et versions](#1-prérequis-et-versions)
2. [Ordre de démarrage](#2-ordre-de-démarrage)
3. [Secrets Kubernetes](#3-secrets-kubernetes)
4. [Credentials Jenkins](#4-credentials-jenkins)
5. [Protection des branches](#protection-des-branches)
6. [Diagnostic](#6-diagnostic)
7. [Sauvegarde / restauration MySQL](#7-sauvegarde--restauration-mysql)
8. [Rollback](#8-rollback)
9. [Limites connues](#9-limites-connues)
10. [Sécurité : choix assumés](#10-sécurité--choix-assumés)

---

## 1. Prérequis et versions
_À compléter (phase 5)._ Base : Windows + Docker Desktop, Minikube (`--driver=docker --memory=8192 --cpus=4`),
kubectl, Helm 4.x, Argo CD CLI, Jenkins en conteneur (deployment-docs §10), image de base `wso2/wso2am:4.7.0`.

## 2. Ordre de démarrage
Tout est scripté et idempotent dans `deployment-docs/scripts/` (bash ; les secrets sont lus dans
`~/.apim-secrets/secrets.env`, jamais affichés ; sauvegarde automatique `secrets.env.bak`) :

| Ordre | Script | Effet |
|---|---|---|
| 1 | `00-minikube.sh` | profil Minikube `apim` (8 Go, 4 CPU, metrics-server) |
| 2 | `01-envoy-gateway.sh` | Envoy Gateway v1.7.0, CA locale + certificat `*.wso2.com`, Gateway `wso2-apim-gateway` |
| 3 | `02-argocd.sh` | Argo CD (Helm), mot de passe admin, compte CI `jenkins` (apiKey), NodePort 30080 |
| 4 | `03-secrets.sh` | namespace `apim`, `apim-secret`, `dockerhub-pull-secret` |
| 5 | `05-k8s-access.sh` | ServiceAccount `jenkins-deployer` (lecture seule sur `apim`), kubeconfig + token Argo CD pour Jenkins |
| 6 | `04-tools.sh` | Jenkins (JCasC), docker-socket-proxy, SonarQube + Postgres, Nexus, relais smee |
| 7 | `07-sonar-nexus.sh` | configuration Sonar et Nexus par API (mots de passe, token, webhook, dépôts, utilisateur CI) |
| 8 | `kubectl apply -f manifests/argocd-application.yaml` | AppProject + Application `wso2` (autosync, selfHeal, prune) |

Accès navigateur : `minikube tunnel -p apim` dans un terminal **administrateur** laissé ouvert, fichier hosts
`127.0.0.1 am.wso2.com gw.wso2.com argocd.wso2.com grafana.wso2.com`, CA `apim-gitops-local-ca` importée dans
« Autorités de certification racines de confiance » (les domaines `*.wso2.com` sont HSTS : un certificat
auto-signé simple est refusé par Chrome).

| Service | URL locale |
|---|---|
| Jenkins | http://localhost:9000 |
| SonarQube | http://localhost:9002 |
| Nexus | http://localhost:8082 (8081 est occupé par un service Windows local) |
| Argo CD | https://argocd.wso2.com |
| WSO2 Publisher / DevPortal | https://am.wso2.com/publisher, https://am.wso2.com/devportal |

## 3. Secrets Kubernetes

### 3.1 `apim-secret` (namespace `apim`) — 🛑 action manuelle

Lu par le chart via `wso2.apim.configurations.existingSecret` (`wso2-apim-helm/wso2-chart/values.yaml`).
**À créer avant la fusion de la PR phase 0 de `wso2-apim-helm`** (sinon le pod reste en `CreateContainerConfigError`).

| Clé | Usage | Depuis |
|---|---|---|
| `adminPassword` | mot de passe du super admin WSO2 (`$env{WSO2_ADMIN_PASSWORD}`) | phase 0 |
| `encryptionKey` | clé de chiffrement symétrique (`$env{WSO2_ENCRYPTION_KEY}`) | phase 0 |
| `apimDBPassword` | mot de passe MySQL `apim_db` | phase 3 |
| `sharedDBPassword` | mot de passe MySQL `shared_db` | phase 3 |

Création (les valeurs ci-dessous sont **fictives** : remplace-les, ne les commite jamais, ne les colle pas dans un ticket) :

```bash
kubectl create namespace apim --dry-run=client -o yaml | kubectl apply -f -

kubectl create secret generic apim-secret \
  --namespace apim \
  --from-literal=adminPassword='Exemple-Admin-2026!' \
  --from-literal=encryptionKey="$(openssl rand -hex 32)"
```

La clé de chiffrement est générée aléatoirement à la création (`openssl rand -hex 32`, 64 caractères hexadécimaux) :
elle n'apparaît ni dans ce document ni dans l'historique du shell.

Vérification (sans afficher les valeurs) :

```bash
kubectl get secret apim-secret -n apim
kubectl describe secret apim-secret -n apim     # liste les clés et leur taille, pas les valeurs
```

Phase 3 — ajout des clés MySQL sans recréer le Secret :

```bash
kubectl patch secret apim-secret -n apim --type merge \
  -p '{"stringData":{"apimDBPassword":"Exemple-ApimDb-2026!","sharedDBPassword":"Exemple-SharedDb-2026!"}}'
```

Rotation du mot de passe admin : mettre à jour la clé (`kubectl patch …`), puis
`kubectl rollout restart deployment -n apim --all`.
⚠️ Ne pas changer `encryptionKey` une fois des données chiffrées persistées (MySQL, phase 3) : elles deviendraient illisibles.

### 3.2 `dockerhub-pull-secret` (namespace `apim`)
**Obligatoire** : l'image `sab4r/wso2am-custom` est privée et le chart référence ce Secret
(`imagePullSecrets.name`). Créé par `deployment-docs/scripts/03-secrets.sh` à partir de `DOCKERHUB_USER` /
`DOCKERHUB_TOKEN`. Le token doit avoir la portée **Read & Write** (lecture du dépôt privé + push par Jenkins) ;
un token « Public Repo Read-only » donne `ImagePullBackOff` (`insufficient scopes`).

## 4. Credentials Jenkins
Déclarés **as code** dans `deployment-docs/tools/jenkins/casc/jenkins.yaml` (aucune valeur : placeholders
résolus depuis des fichiers montés en lecture seule dans `/run/secrets`). Rechargement après rotation :
`04-tools.sh` (ou *Manage Jenkins → Configuration as Code → Reload*).

| Id | Type | Contenu |
|---|---|---|
| `github-app-jenkins`, `github-credentials` | GitHub App | App `apim-gitops-jenkins-sab4r` (clé PKCS#8) : checkout, GitHub Checks, push du tag Helm |
| `dockerhub-credentials` | user/password | compte `sab4r`, token Read & Write |
| `sonar-token` | secret text | token d'analyse global (Sonar) |
| `sonar-webhook-secret` | secret text | secret HMAC du webhook Sonar → Jenkins |
| `nexus-creds` | user/password | utilisateur Nexus `ci-deployer` (rôle limité à maven-releases/snapshots + helm-hosted) |
| `nvd-api-key` | secret text | clé NVD (facultative) |
| `kubeconfig-minikube` | fichier | ServiceAccount `jenkins-deployer`, lecture seule sur `apim` |
| `argocd-token` | secret text | compte Argo CD `jenkins` (get/sync des applications) |
| `nexus-maven-settings` | Config File Provider | `settings.xml` ; serveurs mappés sur `nexus-creds` |

<a id="protection-des-branches"></a>
## 5. Protection des branches — 🛑 action manuelle (proposition, non appliquée)
Règles proposées : [`architecture.md` §5](architecture.md#5-proposition--protection-des-branches-non-appliquée).
GitHub → dépôt → *Settings → Rules → Rulesets → New branch ruleset* → cibles `main`, `develop` →
*Require a pull request*, *Require status checks* (checks Jenkins), *Block force pushes*, *Restrict deletions* →
*Bypass list* : la GitHub App Jenkins. Captures → `docs/preuves/phase-0/`.

## 6. Diagnostic
_À compléter (phases 3–5)_ : Argo CD OutOfSync, pod en CrashLoopBackOff / CreateContainerConfigError, MySQL indisponible.

| Symptôme | Cause probable | Vérification / correction |
|---|---|---|
| Pod WSO2 en `CreateContainerConfigError` | Secret `apim-secret` absent ou clé manquante | `kubectl describe pod -n apim <pod>` → créer le Secret (§3.1) |
| Build `main` échoue à l'étape Init (`main must carry a final VERSION`) | `VERSION` de `main` contient `-SNAPSHOT` | PR de correction de `VERSION` vers `main` |
| Pod WSO2 en `ImagePullBackOff` (`pull access denied`) | `dockerhub-pull-secret` absent ou token sans portée lecture sur le dépôt privé | Token Read & Write dans `secrets.env`, puis `03-secrets.sh` et `kubectl delete pod -n apim -l deployment` |
| Étape Jenkins `Inspect Image` : `No such image` | buildx (driver docker-container) garde l'image dans son cache | `docker build --load` (corrigé dans le Jenkinsfile) |
| Nexus répond 429 à l'API | verrouillage après des connexions en échec | Ne pas réessayer avec un mauvais mot de passe ; `docker restart apim-tools-nexus-1` lève le verrou (en mémoire) |
| Jenkins ne démarre pas (503), log `ConfigurationAsCode.init` | attribut JCasC inconnu après une mise à jour de plugin | `docker logs jenkins-master`, corriger `casc/jenkins.yaml` (monté en volume) puis redémarrer |
| Webhook GitHub sans effet | relais smee arrêté | `docker logs apim-tools-smee-1` ; livraisons : `gh api repos/Sab4r/<repo>/hooks/<id>/deliveries` |

## 7. Sauvegarde / restauration MySQL
MySQL tourne dans le StatefulSet `apim-mysql` (PVC `data-apim-mysql-0`, 2 Gi). Les mots de passe restent dans
l'environnement du pod (Secret `apim-secret`) : ils n'apparaissent jamais sur la ligne de commande.

Sauvegarde (fichier local horodaté) :
```bash
TS=$(date +%Y%m%d-%H%M)
kubectl -n apim exec apim-mysql-0 -c mysql -- sh -c \
  'mysqldump -uroot -p"$MYSQL_ROOT_PASSWORD" --single-transaction --routines --databases apim_db shared_db' \
  > backup-apim-$TS.sql
ls -lh backup-apim-$TS.sql
```

Restauration (WSO2 arrêté pour éviter les écritures concurrentes) :
```bash
kubectl -n argocd patch applications.argoproj.io wso2 --type merge -p '{"spec":{"syncPolicy":{"automated":null}}}'
kubectl -n apim scale deploy -l deployment --replicas=0
kubectl -n apim exec -i apim-mysql-0 -c mysql -- sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD"' < backup-apim-<TS>.sql
kubectl apply -f deployment-docs/manifests/argocd-application.yaml   # réactive l'autosync -> WSO2 revient à 1 réplica
```
Vérification : `scripts/smoke-k8s.sh` (santé + appel métier). Persistance démontrée : capture 15a.

## 8. Rollback
**Automatique (pipeline)** : si `Post-deploy Smoke Tests` échoue, le `post { failure }` lance `scripts/rollback.sh` :
clone de `wso2-apim-helm@main`, `git revert` du dernier commit « ci: update image tag », message
`ci: rollback … [skip ci]`, push par la GitHub App (bypass du ruleset). Argo CD resynchronise l'image précédente.
Pas de boucle : le revert vit dans le dépôt Helm, qui ne déclenche que le pipeline du chart (lint/tests), jamais le
pipeline applicatif ni un nouveau rollback.

**Manuel (Git, recommandé)** :
```bash
git clone https://github.com/Sab4r/wso2-apim-helm.git && cd wso2-apim-helm
git log --oneline -5 -- wso2-chart/values.yaml          # repérer le commit de tag fautif
git revert --no-edit <sha> && git push origin main      # (PR si l'on n'est pas la GitHub App)
```
**Manuel (Argo CD)** : `argocd app history wso2` puis `argocd app rollback wso2 <id>` — exige de suspendre
l'autosync (sinon Argo CD revient à `main`) ; à réserver à l'urgence, le Git reste la source de vérité.

Démonstration : tag `bad0000` → `rollback.sh` → historique Argo CD #5 → #6 (captures 17a, 17b).

## 9. Limites connues
- **`docker pause` et ports publiés (Docker Desktop)** : le verrou heavy met SonarQube et Nexus en pause pendant les
  builds ; après `unpause`, Docker Desktop peut perdre les redirections de port de l'hôte (`localhost:9002`, `:8082`
  ne répondent plus). Jenkins n'est pas affecté (réseau Docker interne `jenkins`). Correctif :
  `docker restart apim-tools-sonarqube-1 apim-tools-nexus-1` avant d'ouvrir les interfaces.
- **SonarQube Community Build** : pas d'analyse par branche/PR (un seul projet, la dernière analyse fait foi) ; pas de
  détection d'injections (édition commerciale).
- **CVE amont WSO2** : 3 CRITICAL dans les JAR de la distribution 4.7.0, exceptées jusqu'au 2027-02-28
  (`security/EXCEPTIONS.md`) ; à lever avec une mise à jour WSO2.
- **Ressources** : Minikube 8 Go / 4 CPU (WSO2 3 Gi + MySQL 1 Gi + Prometheus 1 Gi + Argo CD) ; VM Docker 22 Go ;
  un seul gros process à la fois (incident develop #3).
- **Gitflow** : `Jenkinsfile.production` s'arrête sur le conflit `VERSION` lors du retour de la release dans develop
  (develop a déjà la version suivante) : résolu par PR (`chore/merge-release-0.6.0`).
- Mode HA (`highAvailability: true`) : le template `instance-2` (ligne `[super_admin]` corrompue) est corrigé et
  couvert par helm-unittest ; le mode reste non testé en cluster (ressources Minikube insuffisantes pour 2 instances).
- CVE amont de l'image de base `wso2/wso2am:4.7.0` (politique : phase 2, `security/POLICY.md`).

## 10. Sécurité : choix assumés
Choix validés par le propriétaire du projet le 2026-11-29. Ils ne concernent que l'environnement local
de démonstration (aucun service n'est exposé hors du poste).

| Choix | Pourquoi | Risque et compensation |
|---|---|---|
| **EULA Nexus Repository Community Edition acceptée** par l'API (`POST /service/rest/v1/system/eula`, script `07-sonar-nexus.sh`) | Depuis Nexus 3.77, l'édition Community refuse l'usage de l'API tant que l'EULA n'est pas acceptée ; l'automatisation complète (CDC E07) l'exige. | Engagement juridique du propriétaire du projet (usage non commercial, limites de l'édition Community). Acceptation tracée dans le script et ici. |
| **Validation des URL de webhook désactivée dans SonarQube** (`sonar.validateWebhooks=false`) | SonarQube ≥ 26 refuse les webhooks vers des adresses privées (protection SSRF). Jenkins n'est joignable que sur le réseau Docker interne `jenkins` (`http://jenkins:8080/sonarqube-webhook/`), ce qui est indispensable au Quality Gate bloquant (`waitForQualityGate`, E06). | Sonar pourrait appeler d'autres adresses internes si un administrateur Sonar malveillant créait un webhook. Compensations : Sonar exposé seulement sur `localhost:9002`, compte admin à mot de passe fort hors dépôt, `sonar.forceAuthentication=true`, webhook signé par un secret HMAC (`sonar-webhook-secret`). À réactiver sur toute instance partagée ou exposée. |
