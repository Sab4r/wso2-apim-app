```{=openxml}
<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="2400" w:after="240"/></w:pPr><w:r><w:rPr><w:b/><w:color w:val="1F3864"/><w:sz w:val="44"/></w:rPr><w:t>Chaîne CI/CD DevSecOps et déploiement GitOps</w:t></w:r></w:p>
<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="480"/></w:pPr><w:r><w:rPr><w:color w:val="1F3864"/><w:sz w:val="32"/></w:rPr><w:t>WSO2 API Manager 4.7.0 personnalisé — Minikube, Jenkins, Argo CD</w:t></w:r></w:p>
<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="120"/></w:pPr><w:r><w:rPr><w:sz w:val="26"/></w:rPr><w:t>Rapport technique — Projet fil rouge DevOps / DevSecOps</w:t></w:r></w:p>
<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="960"/></w:pPr><w:r><w:rPr><w:sz w:val="26"/></w:rPr><w:t>5ᵉ année Cloud &amp; Cybersécurité — année universitaire 2026-2027</w:t></w:r></w:p>
<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="120"/></w:pPr><w:r><w:rPr><w:b/><w:sz w:val="24"/></w:rPr><w:t>Auteur : Saber Nciri</w:t></w:r></w:p>
<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="120"/></w:pPr><w:r><w:rPr><w:sz w:val="24"/></w:rPr><w:t>Encadrant : ……………………    Date de soutenance : ……………………</w:t></w:r></w:p>
<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="720" w:after="60"/></w:pPr><w:r><w:rPr><w:b/><w:sz w:val="22"/></w:rPr><w:t>Version de référence livrée</w:t></w:r></w:p>
<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="60"/></w:pPr><w:r><w:rPr><w:sz w:val="22"/></w:rPr><w:t>Tag Git 0.6.0 — commit 4840f02be (Sab4r/wso2-apim-app, 2026-11-29)</w:t></w:r></w:p>
<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="60"/></w:pPr><w:r><w:rPr><w:sz w:val="22"/></w:rPr><w:t>Image sab4r/wso2am-custom:4.7.0_0.6.0 — artéfact Maven tn.esprim.apimgitops:apim-customization:0.6.0</w:t></w:r></w:p>
<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="60"/></w:pPr><w:r><w:rPr><w:sz w:val="22"/></w:rPr><w:t>Dépôts : Sab4r/wso2-apim-app, Sab4r/wso2-apim-helm, Sab4r/ci-app-pipelines, Sab4r/deployment-docs</w:t></w:r></w:p>
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# Synthèse {.unnumbered}

Ce projet industrialise la livraison d'une image **WSO2 API Manager 4.7.0** personnalisée (surcharges React du
Publisher et du DevPortal) jusqu'à son exploitation sur Kubernetes. Un commit poussé sur GitHub déclenche par webhook
un pipeline Jenkins déclaratif, entièrement décrit en code (JCasC, job-dsl). Le pipeline enchaîne : tests unitaires
(14 tests Jest, 76,8 % de couverture locale, 67 % dans SonarQube), détection de secrets (gitleaks), analyse SonarQube
avec Quality Gate bloquant, analyse des dépendances (OWASP Dependency-Check, blocage à CVSS ≥ 7), construction de
l'image, scan Trivy, tests d'intégration WSO2 + MySQL (4 scénarios REST) et smoke test.

Les artéfacts sont publiés dans Nexus (zip Maven, snapshot et release) et sur Docker Hub. Le déploiement est
**GitOps** : Jenkins écrit le tag d'image dans le dépôt Helm, et Argo CD synchronise WSO2 et MySQL (StatefulSet + PVC)
sur Minikube. Des smoke tests post-déploiement valident la mise en ligne, et un rollback par `git revert` est démontré.

La supervision (Prometheus, Grafana, alertes) est elle aussi déployée par Argo CD ; l'alerte `WSO2APIMDown` a été
testée. Les douze exigences E01 à E12 sont démontrées par des builds réels et des captures horodatées. Les blocages
volontaires (test rouge, Dependency-Check, Trivy) sont documentés, ainsi que les incidents rencontrés et leur
correction. La version de référence est le tag **0.6.0**.

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
<w:p><w:pPr><w:pStyle w:val="TOCHeading"/></w:pPr><w:r><w:t>Sommaire</w:t></w:r></w:p>
<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \o "1-2" \h \z \u </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>(sommaire mis à jour à la génération)</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>
<w:p><w:pPr><w:pStyle w:val="TOCHeading"/><w:spacing w:before="480"/></w:pPr><w:r><w:t>Liste des figures</w:t></w:r></w:p>
<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \h \z \t "Image Caption;1" </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>(liste des figures mise à jour à la génération)</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# 1. État initial et périmètre

## 1.1 Le produit livré

WSO2 API Manager est une plateforme open source de gestion d'API (Publisher pour publier les API, DevPortal pour
les consommer, Gateway pour les exposer, Key Manager pour les jetons OAuth2). Le dépôt `wso2-apim-app` produit
l'image `sab4r/wso2am-custom`. Elle étend `wso2/wso2am:4.7.0` par un build Docker en trois étapes : extraction des
sources des portails, recompilation des portails Publisher et DevPortal avec nos surcharges React (Node 22), puis
image finale. Le dépôt `wso2-apim-helm` contient le chart `wso2am-all-in-one`, source de vérité du déploiement.
`ci-app-pipelines` porte l'automatisation Gitflow (release, production, hotfix) et `deployment-docs` décrit puis
scripte la plateforme locale.

## 1.2 Audit de départ (phase 0)

L'audit initial a relevé des défauts bloquants, tous corrigés et tracés dans `docs/CHANGELOG-DEVOPS.md` :

| Constat | Risque | Correction |
|---|---|---|
| Le `Dockerfile` copiait un `index.jsp` absent du dépôt | build impossible | `index.jsp` régénéré par webpack, copie depuis l'étape de build |
| L'étape *Update Helm* modifiait un fichier inexistant (`values-gateway.yml`) | GitOps inopérant | `sed` ciblé et vérifié sur `values.yaml` |
| Organisation GitHub et labels OCI pointant vers une ancienne organisation | push et clone impossibles | passage à `Sab4r` |
| Mot de passe administrateur et clé de chiffrement **en clair** dans `values.yaml` | fuite de secret (E11) | Secret Kubernetes `apim-secret` (`existingSecret`) |
| **Jeton Docker Hub réel** dans l'historique Git du chart | compromission du registre | jeton révoqué, nouveau jeton hors dépôt, gitleaks systématique |
| Agent Jenkins `slave_1` inexistant, garde-fou `hotfix/*` contradictoire avec la doc | builds en attente infinie | `agent any`, garde-fou aligné |
| Aucun test, base H2 embarquée, aucune supervision | exigences E04-E10 non couvertes | phases 1 à 4 |

## 1.3 Périmètre et équivalence de stack (CDC §2)

| Élément du CDC | Réalisation |
|---|---|
| Application back-end | WSO2 API Manager (Java / Carbon) + surcharges React (front) |
| Build | Docker multi-stage + npm (webpack) |
| Artéfacts | image Docker, zip Maven `apim-customization`, chart Helm |
| Base de données | MySQL 8.0.46 (`apim_db`, `shared_db`, schémas officiels WSO2) |
| Orchestrateur | Minikube (profil `apim`, 8 Go, 4 CPU), Envoy Gateway, Argo CD |
| Outillage CI/CD | Jenkins (as code), SonarQube 26.11, Nexus 3.98, Trivy, OWASP Dependency-Check, gitleaks |

Hors périmètre : haute disponibilité de WSO2 (une instance, le mode HA est corrigé et testé unitairement mais non
déployé faute de ressources), clusters de production, coffre de secrets externe.

# 2. Architecture cible

## 2.1 Vue d'ensemble

La figure 1 présente la chaîne complète. Le principe directeur est la **séparation intégration / livraison** :
Jenkins construit, teste et publie, mais ne déploie jamais directement ; il écrit l'état désiré (le tag d'image)
dans Git, et Argo CD réconcilie le cluster avec cet état. Jenkins n'a dans le cluster qu'un compte de service en
lecture seule, utilisé pour les smoke tests.

![Figure 1 — Architecture CI/CD globale : du commit à l'exploitation (GitOps)](figures/fig-architecture.png){height=20cm}

## 2.2 Choix techniques et justifications

| Choix | Alternative écartée | Justification |
|---|---|---|
| **GitOps (Argo CD)** | `kubectl apply` / `helm upgrade` depuis Jenkins | Git est la seule source de vérité ; rollback par `git revert` ; Jenkins sans droit d'écriture sur le cluster (moindre privilège) ; dérive corrigée par `selfHeal` |
| Jenkins **as code** (JCasC + job-dsl) | configuration manuelle par l'UI | reproductible, versionné, aucune valeur secrète dans le dépôt (fichiers montés dans `/run/secrets`) |
| GitHub App pour Jenkins | jeton personnel | droits limités aux 4 dépôts, GitHub Checks par étape, bypass contrôlé des rulesets pour le commit GitOps |
| Webhook relayé par smee.io | scan périodique | déclenchement immédiat sans exposer Jenkins sur Internet |
| docker-socket-proxy | socket Docker monté dans Jenkins | Jenkins n'accède qu'aux API Docker nécessaires |
| MySQL en templates maison (StatefulSet + PVC) | chart externe | schémas WSO2 officiels intégrés, mots de passe du même Secret, contrôle des ressources |
| Sondes blackbox (HTTP, TCP) | agent JMX dans l'image | supervision sans reconstruire l'image WSO2 |
| Envoy Gateway (Gateway API) + CA locale | Ingress NGINX + certificat autosigné | standard Gateway API ; les domaines `*.wso2.com` sont HSTS, d'où une CA locale importée |

## 2.3 Plateforme locale scriptée

Toute la plateforme est créée par des scripts idempotents (`deployment-docs/scripts/00` à `08`) : Minikube, Envoy
Gateway et CA locale, Argo CD (compte CI dédié), secrets Kubernetes, pile d'outils (Jenkins, SonarQube + Postgres,
Nexus, smee), accès du ServiceAccount Jenkins, configuration SonarQube et Nexus par API, et supervision. Les secrets
sont générés localement dans `~/.apim-secrets/` (hors dépôt, avec sauvegarde automatique) et ne sont jamais affichés.

# 3. Mise en œuvre de l'intégration continue

## 3.1 Gestion de versions et Gitflow (E01)

Les quatre dépôts suivent Gitflow : `main` (versions finales), `develop` (snapshots), `feature/*`, `fix/*`,
`release/*`, `hotfix/*`. La version est portée par le fichier `VERSION` (format `<WSO2>+<custom>[-SNAPSHOT]`) et
contrôlée par l'étape *Init* : snapshot obligatoire sur develop, version finale sur main. Toute modification passe par
une pull request ; des **rulesets** GitHub imposent sur `main` et `develop` la PR, le check `Jenkins` (app et chart),
l'interdiction du force-push et de la suppression, avec la GitHub App Jenkins comme seul contournement (figure 2).

![Figure 2 — Rulesets appliqués aux quatre dépôts (PR obligatoire, check Jenkins requis, bypass GitHub App)](../captures/01d-branch-rulesets.png){width=95%}

La release 0.6.0 a été produite par les pipelines Gitflow : `Jenkinsfile.release` a créé `release/0.6.0` et passé
develop en 0.7.0-SNAPSHOT ; `Jenkinsfile.production` a fusionné la release dans `main` et posé le tag `0.6.0`. Deux
défauts préexistants ont été corrigés à cette occasion (bloc `parameters` en double, conflit du fichier `VERSION`).

## 3.2 Déclenchement automatique (E02)

Les webhooks GitHub (événements *push* et *pull_request*) sont relayés par smee.io vers `/github-webhook/` de Jenkins,
qui n'est pas exposé. Les livraisons sont vérifiables (figure 3) et les builds portent la cause « Push event to branch
develop ». Le scan périodique est réduit à un filet de sécurité quotidien.

![Figure 3 — Livraisons du webhook GitHub (push, pull_request → HTTP 200)](../captures/03b-webhook-deliveries.png){width=95%}

## 3.3 Le pipeline (E03)

Le `Jenkinsfile` multibranche est déclaratif. Chaque étape est encapsulée dans `runCheckedStep()`, qui publie un
**GitHub Check** par étape (en cours, succès, échec avec message). La figure 4 en donne l'enchaînement.

![Figure 4 — Étapes du pipeline wso2-apim-app ; en bleu : exécuté sur les PR ; en vert : develop et main uniquement](figures/fig-pipeline.png){height=19cm}

Extraits commentés du `Jenkinsfile` :

```groovy
// Chaque étape publie un GitHub Check (IN_PROGRESS -> SUCCESS / FAILURE) : traçabilité sur la PR
void runCheckedStep(String checkName, String title, Closure body) {
    publishChecks name: checkName, title: title, status: 'IN_PROGRESS'
    try { body(); publishChecks name: checkName, title: title, status: 'COMPLETED', conclusion: 'SUCCESS' }
    catch (err) { publishChecks name: checkName, title: title, status: 'COMPLETED', conclusion: 'FAILURE',
                                summary: "Failed: ${err.message}"; throw err }   // l'échec arrête l'aval
}

// Un seul gros process à la fois sur l'hôte Docker : verrou global + SonarQube/Nexus en pause
stage('Image + integration (heavy)') {
    options { lock(resource: 'heavy') }
    stages { stage('Build') { ... docker build --load ... }     // --load : voir incident build #1
             stage('Trivy Scan') { ... --severity CRITICAL --ignore-unfixed --exit-code 1 ... }
             stage('Integration Tests') { ... }  stage('Smoke Test') { ... } }
    post { always { sh 'docker unpause ...' } }
}

// Livraison GitOps : le tag d'image est écrit dans le dépôt Helm, Argo CD fait le reste
stage('Update Helm') { when { anyOf { branch 'develop'; branch 'main' } } ...
    sed -i -E 's|^(      tag: ).*$|\\1"${IMAGE_TAG}"|' wso2-chart/values.yaml   // une seule ligne, vérifiée
    git commit -m "ci: update image tag ${IMAGE_TAG} [skip ci]" && git push origin main }

// Échec des smoke tests post-déploiement -> rollback GitOps automatique
post { failure { sh 'sh scripts/rollback.sh' } }   // git revert du commit de tag, [skip ci]
```

Les PR exécutent tout jusqu'au smoke test de l'image, sans publication ni déploiement ; `develop` publie un snapshot
et déploie ; `main` publie la release. La figure 5 montre un build complet de `develop`.

![Figure 5 — Vue des étapes Jenkins : builds develop #5 à #7, artéfacts archivés et tendance des tests](../captures/02b-jenkins-develop-full-pipeline.png){width=100%}

## 3.4 Jenkins as code et exploitation de l'hôte

L'image Jenkins (`deployment-docs/tools/jenkins`) embarque plugins et outils (helm, helm-unittest, kubectl, argocd,
trivy, gitleaks, sonar-scanner, Dependency-Check, Maven, Node 22). JCasC déclare la sécurité, les credentials
(`github-app-jenkins`, `dockerhub-credentials`, `sonar-token`, `nexus-creds`, `nvd-api-key`, `kubeconfig-minikube`,
`argocd-token`, `wso2-admin`), le serveur SonarQube et le `settings.xml` Maven. Suite à une saturation mémoire
(section 8.2), un verrou global `heavy` garantit qu'un seul gros traitement s'exécute à la fois.

# 4. Validation automatisée

## 4.1 Matrice des tests

| Niveau | Outil | Portée | Scénarios | Résultat de référence |
|---|---|---|---|---|
| Unitaires (front) | Jest + React Testing Library | surcharges Publisher `Footer`, Publisher `Base`, DevPortal `Base` | 14 tests dont 2 cas d'erreur (utilisateur nul, settings manquants) | 14/14, couverture 76,8 % des lignes (67 % mesurés par SonarQube) |
| Unitaires (chart) | helm-unittest | tag d'image, pull secret, références au Secret, mots de passe DB, probes, ressources, HA, MySQL | 12 tests | 12/12 (pipeline `wso2-apim-helm`) |
| Intégration | pytest + docker compose (WSO2 + MySQL 8.0.46) | DCR → jeton → création d'API (Publisher v4) → ligne `AM_API` ; publication → DevPortal ; 401 ; 400 | 4 | 4/4 (PR-5 #2, develop #4, PR-7 #3, main #3) |
| Smoke image | `wait-for-apim.sh` | `/services/Version` = 200, API Publisher joignable | 1 | vert sur chaque build |
| Smoke post-déploiement | `smoke-k8s.sh` | santé + appel métier (DCR, jeton, liste des API) sur le déploiement Argo CD | 2 | develop #6, main #3 |

Les tests d'erreur ont une vraie valeur : le cas « settings manquants » a révélé un **défaut réel** dans la surcharge
DevPortal (un hook React appelé dans une méthode de classe faisait planter le menu utilisateur), corrigé. Un test
helm-unittest a révélé un template HA corrompu, également corrigé.

## 4.2 Tests d'intégration WSO2 + MySQL

La pile de test est construite uniquement par l'API Docker : l'image MySQL embarque les schémas officiels copiés
depuis l'image de base WSO2, et l'image WSO2 testée reçoit son `deployment.toml` MySQL par `docker cp` avant
démarrage. C'est indispensable depuis Jenkins, où les montages de fichiers locaux sont impossibles. Les mots de passe
sont générés à chaque build et jamais tracés. Le rapport JUnit est séparé (`reports/junit-it.xml`).

![Figure 6 — Tests d'intégration : WSO2 prêt en 97 s, 4 scénarios réussis, rapport JUnit séparé](../captures/05b-integration-tests-local.png){width=100%}

## 4.3 Démonstration du blocage

Une assertion volontairement cassée a été poussée sur `feature/demo-failing-test` (PR #6). Le build **PR-6 #1** échoue
à l'étape *Unit Tests* ; toutes les étapes suivantes (build, intégration, smoke, push, déploiement) sont sautées et le
GitHub Check `unit-tests` passe en échec, ce qui empêche la fusion grâce au ruleset (figures 7 et 8). La PR a ensuite
été fermée sans fusion.

![Figure 7 — PR-6 #1 : Unit Tests en échec, étapes aval sautées](../captures/04c-demo-failing-stage-view.png){width=100%}

![Figure 8 — GitHub Checks de la PR #6 : unit-tests en échec, « 1 tests failed »](../captures/04b-demo-failing-pr-checks.png){width=100%}

# 5. Qualité, artéfacts et conteneurs

## 5.1 SonarQube et Quality Gate (E06)

L'analyse (`sonar-project.properties`) porte sur nos surcharges React, nos scripts et nos tests d'intégration, avec la
couverture lcov de Jest. Les étapes `SonarQube` puis `Quality Gate` (`waitForQualityGate abortPipeline: true`) sont
bloquantes ; un verrou `sonar` sérialise les analyses depuis qu'une analyse concurrente develop/main a été rejetée.

| Indicateur | Avant (PR-7 #1) | Après (main #3) |
|---|---|---|
| Bugs | 1 (fiabilité C) | 0 (A) |
| Vulnérabilités | 3 (sécurité D à E) | 0 ouverte (A) |
| Code smells | 0 | 0 (A) |
| Couverture | 67,0 % | 67,3 % |
| Anomalies acceptées et justifiées | — | 2 |
| Quality Gate | OK | OK |

Corrections : le bug signalé était réel (un `cd` parasite devant l'en-tête de licence de la surcharge Admin, qui aurait
cassé son build) ; la copie récursive du Dockerfile des tests a été rendue explicite. Deux anomalies sont acceptées
avec justification et expiration (`security/EXCEPTIONS.md`) : TLS non vérifié dans la pile de test jetable (certificat
autosigné WSO2) et image MySQL officielle lancée en root (l'entrypoint abandonne les privilèges).

![Figure 9 — SonarQube avant corrections (analyse PR-7 #1)](../captures/07-sonar-before.png){width=86%}

![Figure 10 — SonarQube après corrections : notes A, Quality Gate « Passed »](../captures/08-sonar-after.png){width=86%}

## 5.2 Artéfacts Nexus (E07)

Le module Maven `packaging/` produit `tn.esprim.apimgitops:apim-customization`, un zip contenant les `dist/` des
portails (extraits de l'image testée, sans second build webpack), `conf/` et `VERSION`. La version est la version
custom du fichier `VERSION` (`-Drevision`). Le `settings.xml` est fourni par Config File Provider avec l'utilisateur
`ci-deployer` (rôle limité). Develop publie dans `maven-snapshots`, main dans `maven-releases` (figure 11).

![Figure 11 — Nexus : release 0.6.0 (main #3) et snapshots 0.6.0 / 0.7.0 (develop)](../captures/10-nexus-snapshot-release.png){width=100%}

## 5.3 Image Docker et docker compose (E08)

L'image reste en `USER wso2carbon`. Elle embarque le pilote `mysql-connector-j` 9.3.0 (version épinglée, empreinte
SHA-256 vérifiée au build) et un `HEALTHCHECK`, et ses labels OCI sont corrects. Le `docker-compose.yml` démarre WSO2 +
MySQL, en local comme dans l'étape *Integration Tests*. Les tags publiés suivent les versions (snapshot avec SHA,
release, `latest` sur main) (figure 12).

![Figure 12 — Tags publiés sur Docker Hub (dépôt privé sab4r/wso2am-custom)](../captures/11-dockerhub-tags.png){width=100%}

## 5.4 Analyse des dépendances et de l'image (E11)

**OWASP Dependency-Check** analyse `package-lock.json` et `pom.xml` avec `--failOnCVSS 7`, sur une base NVD en cache
(mise à jour hors pipeline avec une clé API). Le build **PR-7 #1** a été **bloqué** par `uuid@8.3.2`
(GHSA-w5hq-g745-h8pq, CVSS 7,5), une dépendance de l'outillage de test : la correction a été préférée à l'exception
(override npm vers `uuid@11.1.1`).

**Trivy** bloque sur les vulnérabilités CRITICAL corrigeables et archive un rapport HIGH/CRITICAL complet. Le build
**PR-7 #2** a été **bloqué** par trois CVE CRITICAL situées dans des JAR de la distribution WSO2 elle-même (netty-handler,
cxf-core, bcprov). Remplacer des bundles OSGi de Carbon n'étant pas supporté, ces CVE sont **exceptées jusqu'au
2027-02-28**, avec justification, approbateur et contrôles compensatoires (TLS terminé par la Gateway, WSO2 non exposé
directement). Le build PR-7 #3 est passé au vert.

![Figure 13 — Rapport Dependency-Check du build bloqué PR-7 #1 (3 dépendances vulnérables)](../captures/12a-dependency-check-blocked.png){width=86%}

# 6. Déploiement Kubernetes

## 6.1 GitOps avec Argo CD (bonus)

Les objets Argo CD sont déclaratifs (`deployment-docs/manifests/argocd-application.yaml`) : un AppProject restreint au
dépôt Helm et au namespace `apim`, et une Application `wso2` en synchronisation automatique (`prune`, `selfHeal`). Le
dépôt Helm est lu sans credential (public, lecture seule). Le compte Argo CD `jenkins` n'a que `get`/`sync` : il sert
à l'étape *Wait Argo CD Sync*.

![Figure 14 — Argo CD : application wso2 Synced / Healthy et arbre des ressources (WSO2, MySQL)](../captures/14-argocd-app-tree.png){width=100%}

## 6.2 Architecture multi-tiers et secrets (E09)

![Figure 15 — Déploiement sur Minikube : namespaces, WSO2, MySQL, supervision](figures/fig-k8s.png){height=17cm}

Le chart déploie WSO2 et un **MySQL 8.0.46** (StatefulSet, PVC de 2 Gi, Service ClusterIP, ConfigMap contenant les
schémas WSO2 officiels, vagues de synchronisation Argo CD pour démarrer MySQL avant WSO2). Un initContainer fait
attendre WSO2 jusqu'à ce que MySQL accepte les connexions. Les mots de passe (admin WSO2, clé de chiffrement, MySQL)
proviennent tous du Secret `apim-secret`, créé hors Git par script. Le `deployment.toml` les lit par `$env{...}`.
Les probes startup, liveness et readiness sont définies ; le budget de démarrage a été porté à 6 minutes (section 8.2).

## 6.3 Smoke tests et persistance

Le script `smoke-k8s.sh` vérifie la santé (`/services/Version`) puis une fonction métier (enregistrement DCR, jeton
OAuth2, liste des API de la Publisher). La persistance a été prouvée en supprimant le pod MySQL : le StatefulSet le
recrée sur le même PVC et les données de WSO2 sont intactes (figure 16).

![Figure 16 — Ressources du namespace apim, smoke tests via la Gateway, persistance après suppression du pod MySQL](../captures/15a-k8s-mysql-persistence.png){width=100%}

## 6.4 Rollback

Le rollback suit le principe GitOps : on revient en arrière **dans Git**. Si les smoke tests post-déploiement
échouent, le pipeline exécute `scripts/rollback.sh`, qui fait un `git revert` du dernier commit de tag avec
`[skip ci]` et le pousse ; Argo CD redéploie alors l'image précédente. Le revert, situé dans le dépôt Helm, ne
déclenche jamais le pipeline applicatif : aucune boucle n'est possible. La démonstration (figures 17 et 18) pousse un
tag d'image inexistant (`bad0000`), puis restaure l'image saine `6f10ed244` ; l'historique Argo CD conserve les
deux révisions.

![Figure 17 — Rollback : tag cassé poussé, puis revert automatique par rollback.sh](../captures/17a-rollback-gitops.png){width=100%}

![Figure 18 — Après rollback : historique Argo CD (#5 bad0000 → #6 6f10ed244), pod Running, Gateway 200](../captures/17b-rollback-after.png){width=100%}

# 7. Observabilité et sécurité

## 7.1 Supervision (E10)

kube-prometheus-stack (Prometheus, Alertmanager, Grafana) et le blackbox exporter sont installés **par Argo CD**, comme
les sondes, règles et dashboard versionnés dans `wso2-apim-helm/monitoring/`. La disponibilité est mesurée par une sonde
HTTP sur `/services/Version` et une sonde TCP sur MySQL, sans modifier l'image WSO2. Le dashboard montre la
disponibilité, la latence de la sonde, le CPU et la mémoire des pods ainsi que les redémarrages (figure 19).

![Figure 19 — Dashboard Grafana : WSO2 et MySQL UP, ressources des pods, coupure de 13:15 à 13:20 lors du test d'alerte](../captures/20e-grafana-wso2-recovered.png){width=100%}

Alertes définies : `WSO2APIMDown` (sonde en échec pendant 2 min), `MySQLDown`, `WSO2HighMemory` (> 85 % de la limite
pendant 5 min), `PodRestarting`. **Test** : synchronisation automatique suspendue, WSO2 mis à 0 réplica,
`WSO2APIMDown` passe en *Firing* dans Prometheus et Alertmanager (figure 20) ; à la réactivation de la synchronisation,
Argo CD restaure le pod et l'alerte se résout.

![Figure 20 — Alerte WSO2APIMDown à l'état FIRING dans Prometheus](../captures/20a-prometheus-alert-firing.png){width=86%}

## 7.2 Sécurité de la chaîne (E11)

| Mesure | Mise en œuvre |
|---|---|
| Secrets hors Git | JCasC sans aucune valeur (fichiers montés) ; Secrets Kubernetes ; `secrets.env` local sauvegardé ; mots de passe jetables pour les tests |
| Détection de secrets | gitleaks à chaque build et sur l'historique complet des 4 dépôts : aucune fuite (figure 21) ; le jeton Docker Hub historique a été révoqué |
| Dépendances | Dependency-Check bloquant à CVSS ≥ 7 |
| Image | Trivy bloquant sur CRITICAL corrigeable ; Trivy config sur le chart (non bloquant) |
| Moindre privilège | ServiceAccount Jenkins en lecture seule sur `apim` ; compte Argo CD `get`/`sync` ; utilisateur Nexus `ci-deployer` ; GitHub App limitée aux 4 dépôts |
| Exceptions | politique (`security/POLICY.md`) et registre avec justification, approbateur et expiration (`security/EXCEPTIONS.md`) |
| Choix assumés | EULA Nexus Community acceptée ; validation des webhooks SonarQube désactivée en local (Jenkins sur réseau privé), justifiés dans le runbook |

![Figure 21 — gitleaks sur l'historique complet des quatre dépôts : aucune fuite](../captures/21-gitleaks-no-leaks.png){width=90%}

# 8. Résultats et limites

## 8.1 Exigences et preuves

| Exig. | Intitulé | Preuve principale | État |
|---|---|---|---|
| E01 | Gitflow, traçabilité | rulesets, PR, release 0.6.0 (fig. 2) | ✅ |
| E02 | Déclenchement automatique | webhooks smee → Jenkins (fig. 3) | ✅ |
| E03 | Pipeline déclaratif | Jenkinsfile, GitHub Checks, Stage View (fig. 4-5) | ✅ |
| E04 | Tests unitaires + blocage | 14 Jest, 12 helm-unittest, PR-6 #1 (fig. 7-8) | ✅ |
| E05 | Tests d'intégration WSO2 + MySQL | 4 scénarios, ligne `AM_API` (fig. 6) | ✅ |
| E06 | SonarQube + Quality Gate | avant / après (fig. 9-10) | ✅ |
| E07 | Artéfact Nexus | snapshot + release 0.6.0 (fig. 11) | ✅ |
| E08 | Image Docker / compose | image, compose, Trivy (fig. 12) | ✅ |
| E09 | Déploiement multi-tiers | WSO2 + MySQL, smoke, rollback (fig. 14-18) | ✅ |
| E10 | Prometheus / Grafana / alerte | dashboard, alerte testée (fig. 19-20) | ✅ |
| E11 | DevSecOps | gitleaks, DC, Trivy, exceptions (fig. 13, 21) | ✅ |
| E12 | Runbook | `docs/runbook.md` (démarrage, diagnostic, sauvegarde, rollback) | ✅ |
| Bonus | Helm + GitOps Argo CD | chart étendu, applications déclaratives | ✅ |

Builds de référence : develop #2 (premier bout en bout), PR-5 #2 (phase 1), PR-6 #1 (test rouge), PR-7 #1 et #2
(blocages Dependency-Check et Trivy), develop #6 (pipeline complet avec smoke post-déploiement), **main #3** (release
0.6.0 : Nexus release, image `4.7.0_0.6.0`, synchronisation et smoke tests).

## 8.2 Incidents (cause → correction)

| Incident | Cause | Correction |
|---|---|---|
| develop #1 : « No such image » à l'étape *Inspect* | dans le conteneur Jenkins, buildx (driver docker-container) garde l'image dans son cache | `docker build --load` |
| develop #3 tué après 51 min, moteur Docker figé | build Jenkins + build local en parallèle : saturation de la VM Docker (15,5 Go) | `.wslconfig` à 22 Go / 8 CPU ; verrou `heavy` (un seul gros process, SonarQube et Nexus en pause) |
| Boucle de redémarrages du pod WSO2 | startup probe de 110 s, trop courte pour WSO2 sur Minikube | budget porté à 6 min, vérifié par helm-unittest |
| Grafana en CrashLoopBackOff | limite mémoire de 256 Mi (OOMKilled au chargement des dashboards) | 512 Mi, via l'Application Argo CD |
| PR-7 #1 bloqué | `uuid@8.3.2`, CVSS 7,5 | override vers `uuid@11.1.1` |
| PR-7 #2 bloqué | 3 CVE CRITICAL amont dans la distribution WSO2 | exceptions tracées et datées |
| Tests d'intégration KO dans Jenkins | buildx ne voit pas les images locales (`FROM <image testée>`) | image testée inchangée + `docker cp` du `deployment.toml` |
| WSO2 sans base au démarrage | `&` non échappé dans l'URL JDBC (rendue en XML) | `&amp;` dans le `deployment.toml` |
| Wait Argo CD Sync refusé (develop #5) | rôle CI sans `projects, get` | rôle complété → develop #6 vert |
| Analyses Sonar concurrentes (main #2) | un seul historique par projet en édition Community | verrou `sonar` |

## 8.3 Limites

- Une seule instance WSO2 ; les ressources de Minikube (8 Go) ne permettent pas la haute disponibilité.
- Trois CVE CRITICAL amont exceptées jusqu'en février 2027 ; elles seront levées par une mise à jour WSO2.
- SonarQube Community : pas d'analyse par branche ou par PR, pas de détection d'injections.
- Après `docker pause`, Docker Desktop peut perdre les redirections de port de SonarQube et Nexus (redémarrage du
  conteneur nécessaire pour l'interface ; Jenkins, sur le réseau interne, n'est pas affecté).
- Un seul environnement ; develop et main déploient la même application Argo CD.

## 8.4 Améliorations

Environnements staging et production séparés (deux Applications, promotion par PR), secrets externes (External
Secrets ou Vault), signature et attestation des images (cosign, SBOM), WSO2 en haute disponibilité, mise à jour WSO2
pour lever les exceptions Trivy, analyse par branche avec une édition SonarQube supérieure.

# Conclusion

La chaîne livrée couvre l'ensemble du cycle : un commit déclenche automatiquement des contrôles qui **bloquent
réellement** en cas de problème (test rouge, dépendance vulnérable, CVE critique). Ces blocages ont été démontrés,
puis la version validée est publiée (Nexus, Docker Hub) et déployée par GitOps avec base de données persistante,
smoke tests, rollback et supervision. L'approche « tout en code » (scripts, Jenkins as code, Applications Argo CD)
rend la plateforme reproductible, et les incidents rencontrés ont chacun abouti à une correction durable. Le bonus
Helm + GitOps structure la livraison : Git est la source de vérité, Argo CD l'applique, Jenkins ne déploie jamais
directement.

# Annexes {.unnumbered}

## A. Guide de reproduction (résumé)

1. Prérequis : Windows + Docker Desktop (WSL 22 Go), Minikube, kubectl, Helm, Argo CD CLI, Node 22, gh.
2. `deployment-docs/scripts/00-minikube.sh` à `03-secrets.sh` : cluster, Gateway et CA locale, Argo CD, secrets.
3. `04-tools.sh`, `05-k8s-access.sh`, `07-sonar-nexus.sh` : Jenkins, SonarQube, Nexus et smee, configurés par API.
4. `kubectl apply -f manifests/argocd-application.yaml` puis `08-monitoring.sh`.
5. Terminal administrateur : `minikube tunnel -p apim` ; importer la CA `apim-gitops-local-ca` ; fichier hosts.
6. Détails, diagnostic, sauvegarde MySQL et rollback : `docs/runbook.md`.

## B. Liens

| Ressource | Emplacement |
|---|---|
| Dépôts | github.com/Sab4r/wso2-apim-app, wso2-apim-helm, ci-app-pipelines, deployment-docs |
| Jenkins / SonarQube / Nexus | http://localhost:9000, :9002, :8082 |
| Argo CD / WSO2 / Grafana | https://argocd.wso2.com, https://am.wso2.com, https://grafana.wso2.com |
| Preuves | `docs/PREUVES.md`, `docs/captures/INDEX.md`, `docs/captures/preuves.pdf` |
| Rapports horodatés | `docs/rapports/` (JUnit, couverture, SonarQube, Dependency-Check, Trivy, gitleaks, console main #3) |

## C. Extraits de rapports

- Tests unitaires : 14 tests, 0 échec (`docs/rapports/main-3_junit-unit.xml`).
- Tests d'intégration : 4 tests, 0 échec (`docs/rapports/main-3_junit-it.xml`).
- SonarQube : Quality Gate OK, 0 bug, 0 vulnérabilité ouverte (`docs/rapports/sonar-quality-gate.json`).
- Dependency-Check PR-7 #1 : `uuid:8.3.2 — GHSA-w5hq-g745-h8pq (7.5)` (`docs/rapports/PR-7-1_dependency-check-blocked.txt`).
- Trivy PR-7 #2 : `Total: 3 (CRITICAL: 3)` (`docs/rapports/PR-7-2_trivy-blocked.txt`).
- Déploiement main #3 : `Synced / Healthy`, `[smoke] 1/2 health OK`, `[smoke] 2/2 business OK` (`docs/rapports/main-3_console.log`).

## D. Déclaration d'originalité et d'utilisation d'assistants IA

Je déclare que ce travail est le mien. Un assistant d'IA a été utilisé pour l'aide à la génération de code, de scripts
et de documentation ; l'ensemble du travail a été vérifié, testé et compris par l'étudiant, qui en assume le contenu.
