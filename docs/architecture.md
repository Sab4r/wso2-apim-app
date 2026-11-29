# Architecture — chaîne DevOps/DevSecOps de WSO2 API Manager (fork Sab4r)

## 1. Dépôts et responsabilités

| Dépôt | Rôle | Déclenché par |
|---|---|---|
| [`Sab4r/wso2-apim-app`](https://github.com/Sab4r/wso2-apim-app) | **Build** : image `sab4r/wso2am-custom` (WSO2 APIM 4.7.0 + UI React personnalisée), `Jenkinsfile` multibranche | Push / PR (webhook) |
| [`Sab4r/wso2-apim-helm`](https://github.com/Sab4r/wso2-apim-helm) | **Deploy** : chart `wso2am-all-in-one`, source de vérité GitOps | Commit du tag d'image par le CI |
| [`Sab4r/ci-app-pipelines`](https://github.com/Sab4r/ci-app-pipelines) | **Gitflow** : `Jenkinsfile.release` / `.production` / `.hotfix` (création et clôture des branches, tags) | Manuel (Build with Parameters) |
| [`Sab4r/deployment-docs`](https://github.com/Sab4r/deployment-docs) | Guide Minikube + Envoy Gateway + Argo CD + Jenkins, manifests | — |

## 2. État initial (constaté en phase 0)

```mermaid
flowchart LR
    dev["Développeur"] -->|"push"| gh["GitHub<br/>wso2-apim-app"]
    gh -.->|"scan périodique<br/>(1 min, pas de webhook)"| jk["Jenkins<br/>(conteneur, contrôleur)"]
    subgraph pipeline["Jenkinsfile (existant)"]
      direction LR
      i["Init<br/>VERSION + garde-fous"] --> rc["Compute RC tag<br/>(release/*)"] --> b["Build<br/>docker build"] --> ins["Inspect"] --> p["Push<br/>Docker Hub"] --> h["Update Helm<br/>(develop, main)"]
    end
    jk --> pipeline
    p --> dh[("Docker Hub<br/>sab4r/wso2am-custom")]
    h -->|"commit tag"| helm["GitHub<br/>wso2-apim-helm"]
    helm -->|"poll ~3 min"| argo["Argo CD"]
    argo -->|"sync"| k8s["Minikube<br/>ns apim<br/>WSO2 + H2 embarquée"]
    dh -->|"pull"| k8s
    k8s --- envoy["Envoy Gateway<br/>(Gateway API)"]
```

Constats principaux (détails : [`CHANGELOG-DEVOPS.md`](CHANGELOG-DEVOPS.md)) :
- aucun test (unitaire, intégration, smoke), aucune analyse qualité ni scan de sécurité ;
- base **H2 embarquée** (`databases.type: ""`), pas de MySQL ;
- pas de webhook (scan toutes les minutes), pas de Nexus, pas d'observabilité ;
- build cassé (`index.jsp` manquant), étape Update Helm cassée (`values-gateway.yml`), organisations GitHub erronées,
  mot de passe admin codé en dur dans le chart (corrigés en phase 0).

## 3. Architecture cible (CDC §3 adapté au GitOps)

Le flux du CDC (*Push/PR → Webhook → Jenkins → … → déploiement Kubernetes → smoke tests → Prometheus/Grafana*)
est conservé ; le **déploiement** n'est pas fait par Jenkins (`kubectl apply`) mais par **Argo CD**, à partir du commit
du tag d'image dans `wso2-apim-helm`. Jenkins attend ensuite la synchronisation puis lance les smoke tests.

```mermaid
flowchart TB
    dev["Développeur"] -->|"push / pull request"| gh["GitHub · wso2-apim-app"]
    gh -->|"webhook (smee.io / ngrok)<br/>GitHub App"| jk

    subgraph jk["Jenkins — Jenkinsfile multibranche (chaque étape = GitHub Check)"]
      direction TB
      init["Init<br/>version + garde-fous"] --> rc["Compute RC tag<br/>(release/*)"]
      rc --> ut["Unit Tests<br/>Jest + RTL"] --> hut["Helm Unit Tests<br/>helm lint + helm-unittest"]
      hut --> sq["SonarQube"] --> qg{"Quality Gate"}
      qg --> dc{"Dependency-Check<br/>CVSS ≥ 7 bloque"}
      dc --> nx["Package & Publish Nexus<br/>zip Maven + chart Helm"]
      nx --> db["Docker Build"] --> insp["Inspect"] --> tv{"Trivy<br/>CRITICAL bloque"}
      tv --> it["Integration Tests<br/>compose APIM + MySQL, Newman"]
      it --> smk["Smoke Test image"] --> push["Push Docker Hub"]
      push --> uh["Update Helm (GitOps)"] --> wait["Wait Argo CD Sync"] --> pds{"Post-deploy<br/>Smoke Tests"}
      pds -->|"échec"| rb["Rollback auto<br/>git revert du tag"]
    end

    sq <--> sonar[("SonarQube")]
    nx --> nexus[("Nexus<br/>maven-snapshots / releases<br/>helm-hosted")]
    push --> dh[("Docker Hub<br/>sab4r/wso2am-custom")]
    uh -->|"commit image.tag"| helm["GitHub · wso2-apim-helm"]
    rb -->|"revert"| helm
    helm --> argo["Argo CD<br/>auto-sync, selfHeal, prune"]

    subgraph mk["Minikube"]
      direction TB
      envoy["Envoy Gateway"] --> wso2["WSO2 APIM<br/>(Deployment, probes)"]
      wso2 --> mysql[("MySQL<br/>StatefulSet + PVC")]
      sec["Secret apim-secret"] -.-> wso2
      prom["Prometheus<br/>(JMX exporter, ServiceMonitor)"] --> graf["Grafana<br/>dashboard"]
      prom --> am["Alertmanager<br/>WSO2APIMDown, HighHeap, PodRestarting"]
    end

    argo -->|"sync"| wso2
    dh -->|"pull"| wso2
    wait -.->|"argocd app wait"| argo
    pds -.->|"/services/Version, Publisher API"| envoy
    prom -.-> wso2
```

**Règles** (CDC §3 + plan de travail du projet) :
- tout échec d'une étape bloquante (tests, Quality Gate, CVSS ≥ 7, Trivy CRITICAL) arrête l'aval ;
- **PR** : tout jusqu'au *Smoke Test image*, sans push, sans Nexus release, sans déploiement ;
- **develop** : snapshot Nexus + image `…-SNAPSHOT-<sha>` + déploiement staging ;
- **main** (ou tag validé) : release Nexus + image finale + déploiement de démo ;
- rollback : automatique (revert du commit de tag → Argo CD resynchronise l'image précédente) ou manuel (`argocd app rollback`).

## 4. Équivalence de stack (CDC §2)

Le CDC raisonne sur une application « back-end + front-end + build Maven/npm ». Correspondance pour ce projet :

| Élément attendu par le CDC | Équivalent dans le projet | Justification |
|---|---|---|
| Back-end applicatif | **WSO2 API Manager 4.7.0** (Java 21, plateforme Carbon/OSGi), image `wso2/wso2am:4.7.0` | Produit Java complet : Publisher, DevPortal, Admin, Gateway, Key Manager, Traffic Manager, REST APIs v4. |
| Front-end | Portails **React** (DevPortal, Publisher, Admin) personnalisés par *overrides* (`ui-customization/`) | Mécanisme officiel *Advanced UI customization* de WSO2. |
| Build | **Docker multi-stage** (`webapps-source` → `ui-build` node:22/npm/webpack → image finale) + **npm** ; module **Maven** `packaging/` (phase 2) | Le build npm produit les `dist/` ; Maven empaquette l'artéfact versionné. |
| Artéfact | **zip Maven** `tn.esprim.apimgitops:apim-customization` (dist UI + `conf/` + `VERSION`) dans Nexus · **image Docker** `sab4r/wso2am-custom` · **chart Helm** `wso2am-all-in-one` (Nexus helm-hosted) | Trois artéfacts versionnés depuis le même fichier `VERSION`. |
| Base de données | **MySQL 8.0** (`apim_db`, `shared_db`, scripts officiels `dbscripts/`) | Remplace H2 (phases 1 et 3). |
| Tests unitaires | Jest + React Testing Library (overrides React), helm-unittest (chart) | Phase 1. |
| Tests d'intégration | docker compose APIM + MySQL, Newman sur les REST APIs (DCR, Publisher v4, DevPortal) | Phase 1. |
| Déploiement | Helm + **Argo CD** (GitOps) sur Minikube, Envoy Gateway | **Bonus CDC** Helm + GitOps. |
| Versionnement | `VERSION` = `<WSO2>+<CUSTOM>[-SNAPSHOT]`, Gitflow (develop / release/* / hotfix/* / main) | Garde-fous dans l'étape `Init`. |

## 5. Proposition — protection des branches (NON appliquée)

À configurer dans GitHub (*Settings → Rules → Rulesets*) sur les 4 dépôts `Sab4r/*` — 🛑 action manuelle,
voir [`runbook.md`](runbook.md#protection-des-branches) :

| Règle | `main` | `develop` |
|---|---|---|
| Pull request obligatoire avant fusion | ✅ (1 approbation, sauf dépôt solo : 0) | ✅ |
| Rejeter les approbations après nouveau commit | ✅ | ✅ |
| Status checks requis (GitHub Checks Jenkins, `wso2-apim-app`) | `init`, `build`, `inspect` (+ `unit-tests`, `integration-tests`, `smoke-test`, `quality-gate`, `dependency-check`, `trivy` dès qu'ils existent) | idem |
| Branche à jour avant fusion | ✅ | ✅ |
| Interdire force-push et suppression | ✅ | ✅ |
| Historique linéaire | ❌ (les pipelines Gitflow font des `merge --no-ff`) | ❌ |
| **Contournement (bypass)** | GitHub App Jenkins (`github-credentials`) — indispensable : les pipelines poussent les tags, les merges release/hotfix et le commit `image.tag` dans `wso2-apim-helm` | idem |

Pour `wso2-apim-helm`, la PR obligatoire s'applique aux humains ; le commit `ci: update image tag … [skip ci]`
de Jenkins passe par le bypass de la GitHub App (flux GitOps).
