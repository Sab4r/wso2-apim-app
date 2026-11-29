# Script de démonstration (15 min) — soutenance

Découpage CDC : 3 / 4 / 3 / 3 / 2 min. Avant la séance (T-30 min) : `minikube start -p apim`, terminal admin
`minikube tunnel -p apim`, outils démarrés (`deployment-docs/scripts/04-tools.sh`), vérifier
`https://am.wso2.com/services/Version` = 200, Grafana et Argo CD connectés dans des onglets.
Plan de secours : `docs/captures/preuves.pdf` (toutes les captures légendées) + captures individuelles.

## 1. Contexte et architecture — 3 min
- Le besoin : image WSO2 APIM 4.7.0 personnalisée, livrée sans intervention manuelle.
- Schéma (`docs/architecture.md`) : GitHub → Jenkins (as code) → Docker Hub / Nexus / Sonar → Git (Helm) → Argo CD →
  Minikube → Prometheus/Grafana.
- Montrer les 4 dépôts et les rulesets (capture 01d).

## 2. Pipeline CI en direct — 4 min
- Ouvrir une petite PR (changement de texte du footer) : le webhook déclenche le build (capture 03b en appui).
- Pendant le build : Stage View (étapes), GitHub Checks sur la PR (capture 04a), verrou heavy.
- Montrer le blocage : PR-6 #1 (test rouge, étapes aval sautées) — captures 04b-d.

## 3. Qualité et sécurité — 3 min
- SonarQube avant/après + Quality Gate (captures 07, 08).
- Dependency-Check qui bloque (PR-7 #1, `uuid`) puis corrigé ; Trivy qui bloque (PR-7 #2) puis exceptions tracées
  avec expiration (`security/EXCEPTIONS.md`).
- Nexus : snapshot `0.6.0-SNAPSHOT` et release `0.6.0` (capture 10) ; Docker Hub (capture 11).

## 4. Déploiement GitOps — 3 min
- Argo CD : application Synced/Healthy, arbre des ressources (WSO2 + MySQL StatefulSet + PVC) (capture 14).
- `kubectl get all,pvc -n apim` ; DevPortal avec le branding (capture 18).
- Rollback : historique Argo CD (tag cassé → revert → image saine) (captures 17a-b) ; expliquer `scripts/rollback.sh`
  et le `[skip ci]` (pas de boucle).

## 5. Observabilité et conclusion — 2 min
- Grafana : disponibilité, CPU/mémoire, redémarrages (capture 19).
- Alerte : `WSO2APIMDown` Firing puis résolue (captures 20a-e).
- Bilan E01-E12 (`docs/PREUVES.md`) et perspectives.

## Questions probables (réponses courtes en fin de récapitulatif)
