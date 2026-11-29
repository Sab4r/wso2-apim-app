# À faire par Saber (actions qui demandent le propriétaire du projet)

Mis à jour au fil de l'eau. Les valeurs secrètes restent **uniquement** dans `C:\Users\ayami\.apim-secrets\`
(jamais dans le chat ni dans Git) ; elles sont écrites par les scripts, pas à la main.

## Ouvert

**Avant la soutenance** : relire `docs/rapport/rapport.pdf` (compléter encadrant, date, membres de l'équipe en page de garde et dans `fiche-repartition`), signer la fiche, répéter avec `docs/soutenance/demo-script.md`.

| # | Priorité | Action | Pourquoi | Comment |
|---|---|---|---|---|
| 0 | Haute | **Relancer `minikube tunnel -p apim`** dans un terminal administrateur (à refaire après chaque redémarrage de Docker/Minikube) | Sans tunnel, `am.wso2.com` / `argocd.wso2.com` ne répondent pas (Gateway sur 127.0.0.1). | Terminal admin : `minikube tunnel -p apim`, laisser ouvert. |
| 1 | Basse | Supprimer le tag Docker Hub `ci-push-test` | Tag créé par le test de push du 2026-11-29 ; le token Read & Write n'a pas le droit Delete (HTTP 403). Sans impact. | hub.docker.com → sab4r/wso2am-custom → Tags → `ci-push-test` → Delete. |
| 2 | Basse | Clé API NVD (facultative) | Dependency-Check marche sans, mais la 1re mise à jour NVD est très lente. | Créer la clé sur https://nvd.nist.gov/developers/request-an-api-key et la déposer seule dans `~/.apim-secrets/nvd-api-key.txt` : le script l'injecte. |
| 3 | Basse | Captures GitHub nécessitant une session | Mot de passe GitHub oublié : pas de session Playwright. Remplacées par `gh api` + term2png (voir liste ci-dessous). | Facultatif : réinitialiser le mot de passe GitHub, puis `node deployment-docs/tools/captures/login.mjs github`. |
| 4 | Info | Ancien profil Minikube `minikube` (6 Go) conservé | Rien n'a été supprimé. Le projet utilise le profil `apim` (8 Go, 4 CPU). | Facultatif : `minikube delete -p minikube`. |
| 5 | Info | Anciens volumes Docker Sonar/Nexus (v1) conservés | Instances re-provisionnées sur des volumes `*-v2` après la perte des mots de passe admin (2026-11-29). Les volumes v1 ne contiennent que la configuration initiale. | Facultatif : `docker volume rm apim-tools_sonar-db apim-tools_sonar-data apim-tools_sonar-extensions apim-tools_sonar-logs apim-tools_nexus-data`. |

### Captures qui demanderaient vraiment une session GitHub
| Capture | Pourquoi une session | Remplacement retenu |
|---|---|---|
| Settings → Webhooks → Recent deliveries (03) | Page réservée aux admins du dépôt | `gh api repos/Sab4r/<repo>/hooks/<id>/deliveries` rendu en image (term2png) |
| Détail d'un GitHub Check (sortie complète) | Les check runs publics sont visibles, mais leur détail complet n'est rendu qu'avec la session | Onglet « Checks » public de la PR + `gh api .../check-runs` (term2png) |
| Rulesets / protection de branches (01) | Settings réservés aux admins | `gh api repos/Sab4r/<repo>/rulesets` (term2png) |
| Installation de la GitHub App | Paramètres du compte | `gh api` sur l'App (JWT) : installation et dépôts (term2png) |

## Fait (historique)
- 2026-11-29 : Docker Desktop redémarré, WSL passé à 22 Go / 8 CPU (`.wslconfig`) après la saturation mémoire.
- 2026-11-29 : GitHub App `apim-gitops-jenkins-sab4r` créée (flux manifest) et installée sur les 4 dépôts.
- 2026-11-29 : fichier hosts + `minikube tunnel -p apim` (fenêtre admin) ; Gateway PROGRAMMED sur 127.0.0.1.
- 2026-11-29 : CA locale `apim-gitops-local-ca` importée dans Windows (racines de confiance) ; `https://argocd.wso2.com` validé par le magasin Windows.
- 2026-11-29 : ancien PAT Docker Hub (fuite d'août 2026) révoqué ; nouveau token Read & Write. Test de push réussi.
- 2026-11-29 : EULA Nexus Community et désactivation locale de la validation des webhooks Sonar approuvées (justification dans le runbook, section Sécurité et limites).
- 2026-11-29 : dépôt `apim-devops-workspace` passé en privé.
