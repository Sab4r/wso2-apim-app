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

---

## 1. Prérequis et versions
_À compléter (phase 5)._ Base : Windows + Docker Desktop, Minikube (`--driver=docker --memory=8192 --cpus=4`),
kubectl, Helm 4.x, Argo CD CLI, Jenkins en conteneur (deployment-docs §10), image de base `wso2/wso2am:4.7.0`.

## 2. Ordre de démarrage
_À compléter (phase 5)._ Minikube → Envoy Gateway → Argo CD → **Secrets K8s (§3)** → outils (SonarQube, Nexus) → Jenkins.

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
Voir deployment-docs §9.1 (seulement si l'image `sab4r/wso2am-custom` est privée).

## 4. Credentials Jenkins
Noms seulement (valeurs dans Jenkins → *Manage Jenkins → Credentials*) :
`github-credentials`, `github-app-jenkins`, `dockerhub-credentials` (existants) ;
`sonar-token`, `nexus-creds`, `nvd-api-key`, `argocd-token` ou `kubeconfig-minikube` (phases 2–3) ;
fichier Maven `nexus-maven-settings` (Config File Provider, phase 2).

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

## 7. Sauvegarde / restauration MySQL
_À compléter (phase 3)_ : `kubectl exec … mysqldump`.

## 8. Rollback
_À compléter (phase 3)_ : `scripts/rollback.sh` (revert du commit de tag dans `wso2-apim-helm`) et `argocd app rollback`.

## 9. Limites connues
- Mode HA (`highAvailability: true`) non fonctionnel (template `instance-2` cassé, pré-existant) — cf. `CHANGELOG-DEVOPS.md`.
- CVE amont de l'image de base `wso2/wso2am:4.7.0` (politique : phase 2, `security/POLICY.md`).
