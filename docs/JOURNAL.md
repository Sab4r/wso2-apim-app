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
