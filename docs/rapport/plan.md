# Rapport — Projet fil rouge DevOps / DevSecOps : chaîne CI/CD GitOps pour WSO2 API Manager

> Plan imposé par le CDC §9, rédigé avec le contenu réel du projet. Les renvois « (capture NN) » pointent vers
> `docs/captures/INDEX.md` ; les numéros de build vers le Jenkins local (`wso2-apim-app`, `wso2-apim-helm`).

## Page de garde
- Titre : *Chaîne CI/CD DevSecOps et déploiement GitOps de WSO2 API Manager 4.7.0 personnalisé*
- Formation : 5A Cloud & Cybersécurité — année 2026-2027
- Auteur(s) / équipe : Saber Nciri (+ membres de l'équipe)
- Encadrant, date de soutenance
- Dépôts : `Sab4r/wso2-apim-app`, `Sab4r/wso2-apim-helm`, `Sab4r/ci-app-pipelines`, `Sab4r/deployment-docs`
- Version livrée : tag `0.6.0` (image `sab4r/wso2am-custom:4.7.0_0.6.0`, artéfact Maven `apim-customization:0.6.0`)

## Déclaration d'originalité
Travail réalisé par l'équipe. Un assistant d'IA générative a été utilisé comme outil d'aide (génération de scripts,
de configurations et de documentation), sous la supervision et la validation de l'équipe, qui a vérifié, testé et
assume l'ensemble du contenu livré.

## Résumé
Le projet industrialise la livraison d'une image WSO2 API Manager 4.7.0 personnalisée (overrides React du Publisher
et du DevPortal) : pipeline Jenkins déclaratif déclenché par webhook, tests unitaires (Jest) et d'intégration
(WSO2 + MySQL), analyse SonarQube avec Quality Gate bloquant, scans de sécurité (gitleaks, OWASP Dependency-Check,
Trivy), publication d'artéfacts (Docker Hub, Nexus Maven), puis déploiement GitOps sur Minikube par Argo CD
(WSO2 + MySQL, smoke tests, rollback) et supervision Prometheus/Grafana avec alerte testée. Toute l'infrastructure
est décrite en code (scripts, Jenkins as Code, manifests Argo CD).

## 1. Introduction et contexte
- Contexte : API Manager open source WSO2, besoin d'une image personnalisée (branding) livrée de façon fiable.
- Objectifs du CDC (E01-E12) et bonus Helm/GitOps.
- Point de départ (audit phase 0) : build cassé (`index.jsp` manquant), étape Update Helm visant un fichier inexistant,
  organisation GitHub erronée, mot de passe admin en clair dans `values.yaml`, **PAT Docker Hub fuité dans
  l'historique** (révoqué), aucun test, aucune base MySQL. Voir `docs/CHANGELOG-DEVOPS.md`.

## 2. Architecture et choix techniques
- Schéma (Mermaid, `docs/architecture.md`) : GitHub → smee → Jenkins (conteneur, JCasC) → Docker Hub / Nexus / SonarQube
  → commit du tag dans `wso2-apim-helm` → Argo CD → Minikube (Envoy Gateway, WSO2, MySQL) → Prometheus/Grafana.
- Équivalence de stack (CDC §2) : back-end = WSO2 APIM (Java/Carbon), build = Docker multi-stage + npm,
  artéfacts = image Docker + zip Maven + chart Helm.
- Choix motivés : GitOps (Argo CD) plutôt que `kubectl apply` depuis Jenkins (moindre privilège : le
  ServiceAccount Jenkins est en lecture seule), MySQL en templates maison (StatefulSet + PVC) plutôt qu'un chart
  externe (schémas WSO2 officiels intégrés), probes blackbox plutôt qu'un agent JMX (pas de reconstruction d'image),
  docker-socket-proxy (Jenkins n'a pas le socket Docker complet).

## 3. Gestion de versions et collaboration (E01)
- Gitflow : `main` / `develop` / `feature/*` / `fix/*` / `release/*` / `hotfix/*` ; versions `4.7.0+X.Y.Z[-SNAPSHOT]`
  (fichier `VERSION`) et garde-fous dans l'étape Init.
- Pull requests systématiques, commits conventionnels ; rulesets GitHub sur `main`/`develop` (PR obligatoire, check
  `Jenkins` requis, pas de force-push ni de suppression, GitHub App Jenkins en bypass) (captures 01a-d).
- Release 0.6.0 par les pipelines Gitflow (`Jenkinsfile.release` puis `Jenkinsfile.production`) : branche
  `release/0.6.0`, fusion dans `main`, tag `0.6.0`. Incidents corrigés : bloc `parameters` en double, conflit `VERSION`.

## 4. Intégration continue (E02, E03)
- Déclenchement : webhooks GitHub relayés par smee.io (Jenkins local non exposé) (capture 03b).
- Jenkins as Code : image avec les outils, JCasC sans aucune valeur secrète, jobs job-dsl ; GitHub App pour le
  checkout, les GitHub Checks et le push GitOps.
- Pipeline (capture 02a) : Init → Unit Tests → Secrets Scan → SonarQube → Quality Gate → Dependency-Check →
  [verrou `heavy` : Build → Inspect → Trivy → Integration Tests → Smoke Test] → Nexus → Push → Update Helm →
  Wait Argo CD Sync → Post-deploy Smoke Tests (+ rollback automatique). Un GitHub Check par étape (capture 04a).
- Exploitation de la machine : verrou « un seul gros process à la fois » (Lockable Resources + `heavy.sh`), suite à
  un incident de saturation mémoire (build develop #3).

## 5. Tests (E04, E05)
- Unitaires : 14 tests Jest + React Testing Library sur 3 composants, dont des cas d'erreur ; couverture 76,8 %.
  Le test « settings manquants » a révélé un **vrai bug** (hook React appelé dans une classe → crash du menu).
  12 tests helm-unittest (dont un qui a révélé un template HA corrompu).
- Intégration : docker compose WSO2 + MySQL 8.0.46 (schémas officiels WSO2), 4 scénarios pytest (création d'API et
  ligne `AM_API` en base, publication et visibilité DevPortal, 401, 400), rapport JUnit séparé (capture 05b).
- Blocage démontré : PR-6 #1, assertion cassée → étape Unit Tests rouge, étapes aval sautées, GitHub Check en échec
  (captures 04b-d).

## 6. Qualité, sécurité et artéfacts (E06, E07, E08, E11)
- SonarQube : analyse avant (PR-7 #1 : 1 bug, 3 vulnérabilités) → corrections (bug `cd/*` dans l'override admin,
  `COPY` explicite) + 2 exceptions justifiées → analyse après (PR-7 #3) ; Quality Gate bloquant (captures 07-08).
- Dependency-Check : PR-7 #1 **bloqué** par `uuid@8.3.2` (GHSA-w5hq-g745-h8pq, CVSS 7,5) → override vers 11.1.1
  (capture 12a). Base NVD en cache, mise à jour hors pipeline avec clé API.
- Trivy : PR-7 #2 **bloqué** par 3 CVE CRITICAL corrigeables dans les JAR de la distribution WSO2 → exceptions
  tracées avec expiration et contrôles compensatoires (`security/EXCEPTIONS.md`) (capture 13a).
- gitleaks dans le pipeline (historique complet) ; politique `security/POLICY.md`.
- Artéfacts : image `sab4r/wso2am-custom` (multi-stage, pilote MySQL vérifié par SHA-256, `HEALTHCHECK`, utilisateur non
  root) ; zip Maven `apim-customization` dans Nexus (snapshot sur develop, release `0.6.0` depuis main) (capture 10).

## 7. Déploiement, exploitation et observabilité (E09, E10, E12)
- GitOps : Jenkins écrit le tag d'image dans `wso2-apim-helm@main`, Argo CD synchronise (autosync, selfHeal, prune)
  (captures 14, 16a).
- Multi-tiers : WSO2 + MySQL StatefulSet/PVC, secrets dans `apim-secret` ; persistance prouvée après suppression du
  pod MySQL ; smoke tests post-déploiement (santé + appel métier) (capture 15a).
- Rollback : tag cassé → `scripts/rollback.sh` (git revert `[skip ci]`) → Argo CD revient à l'image saine ; historique
  Argo CD #5 → #6 (captures 17a-b).
- Supervision : kube-prometheus-stack + blackbox via Argo CD, dashboard Grafana, alertes ; test : scale 0 →
  `WSO2APIMDown` Firing → retour à la normale (captures 19, 20a-e).
- Runbook (`docs/runbook.md`) : démarrage, diagnostic, sauvegarde MySQL, rollback, limites.

## 8. Bilan, difficultés et perspectives
- Bilan : toutes les exigences E01-E12 démontrées avec des builds réels ; bonus Helm + GitOps.
- Difficultés : Docker-outside-of-Docker (buildx `--load`, bind mounts impossibles → images de test), saturation
  mémoire (→ verrou heavy), CVE amont de WSO2, conflits Gitflow sur `VERSION`, ports Docker Desktop après `docker pause`.
- Perspectives : HA WSO2 (2 instances), secrets externes (Vault/ESO), signature d'image (cosign), environnements
  staging/production séparés, mise à jour WSO2 pour lever les exceptions Trivy.

## Bonus — Helm + GitOps Argo CD
Chart `wso2am-all-in-one` étendu (MySQL, Secret, probes, tests unitaires), Applications Argo CD déclaratives pour
l'application et la supervision, rollback par Git ; aucun `kubectl apply` manuel hors secrets.

## Annexes
- A. `docs/PREUVES.md` (matrice E01-E12, checklist §12, builds de référence)
- B. `docs/captures/INDEX.md` et `docs/captures/preuves.pdf`
- C. `docs/runbook.md`, `docs/architecture.md`, `docs/CHANGELOG-DEVOPS.md`, `docs/JOURNAL.md`
- D. `security/POLICY.md`, `security/EXCEPTIONS.md`
- E. `docs/demo-script.md`
