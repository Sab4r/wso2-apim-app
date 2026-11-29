# Politique de sécurité de la chaîne CI/CD (CDC E11)

## Seuils bloquants
| Contrôle | Outil | Portée | Règle bloquante | Rapport |
|---|---|---|---|---|
| Dépendances applicatives | OWASP Dependency-Check | `ui-customization/package-lock.json`, `packaging/pom.xml` | **CVSS ≥ 7** (`--failOnCVSS 7`) | HTML + XML archivés, publishHTML |
| Image Docker | Trivy (`trivy image`) | image construite `sab4r/wso2am-custom:<tag>` | **CRITICAL corrigeable** (`--severity CRITICAL --ignore-unfixed --exit-code 1`) | rapport complet HIGH/CRITICAL (JSON + table) archivé |
| Configuration Kubernetes | Trivy (`trivy config`) | `wso2-apim-helm/wso2-chart` | non bloquant (tracé) | JSON + table archivés |
| Secrets | gitleaks | historique complet des 4 dépôts + étape `Secrets Scan` | **toute fuite** non justifiée | rapport SARIF/JSON |
| Qualité | SonarQube | code de nos overrides et scripts | Quality Gate (`waitForQualityGate abortPipeline: true`) | tableau de bord Sonar |

Tout échec d'un contrôle bloquant arrête les étapes suivantes (pas de push d'image, pas de publication Nexus,
pas de déploiement).

## Image de base WSO2
`wso2/wso2am:4.7.0` embarque des centaines de JAR et des paquets Ubuntu dont certains ont des CVE connues
en amont, que nous ne pouvons pas corriger nous-mêmes. Règle :
- **CRITICAL avec correctif disponible** → bloquant : mise à jour du composant si possible, sinon exception tracée.
- **CRITICAL sans correctif** (`--ignore-unfixed`) et **HIGH** → tracés dans le rapport, revus à chaque phase.
- Les JAR WSO2 de l'image de base sont couverts par **Trivy**, pas par Dependency-Check (qui ne scanne que nos manifestes).

## Exceptions
Une exception n'est valable que si elle figure à la fois :
- dans le fichier technique (`security/.trivyignore` ou `security/dependency-check-suppressions.xml`) ;
- dans `security/EXCEPTIONS.md` avec : identifiant CVE, composant, justification, approbateur, **date d'expiration**.

Une exception expirée est supprimée et la vulnérabilité redevient bloquante. Revue à chaque fin de phase.
