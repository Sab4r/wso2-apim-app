# Questions probables du jury — réponses courtes

**1. Pourquoi WSO2 API Manager ?**
C'est une plateforme d'API complète et open source (Publisher, DevPortal, Gateway, Key Manager), avec une vraie base
de données et des API REST testables. Elle donne donc un cas réaliste et non trivial : image lourde (environ 760 Mo),
démarrage lent, configuration par `deployment.toml`, personnalisation front en React. Elle impose les vrais problèmes
d'une chaîne CI/CD d'entreprise.

**2. Pourquoi GitOps plutôt que `helm upgrade` depuis Jenkins ?**
Git devient la seule source de vérité : on sait toujours ce qui tourne (le commit du dépôt Helm). Le rollback se fait
par `git revert`, et Argo CD corrige la dérive (`selfHeal`). Jenkins n'a aucun droit d'écriture sur le cluster
(moindre privilège) : seulement un compte en lecture pour les smoke tests.

**3. Comment prouvez-vous qu'un test qui échoue bloque la livraison ?**
Build PR-6 #1 : une assertion cassée fait échouer *Unit Tests*, toutes les étapes suivantes sont sautées et le GitHub
Check est en échec. Le ruleset exige ce check pour fusionner. La PR a été fermée sans fusion.

**4. Que vérifient vos tests d'intégration ?**
Une vraie pile WSO2 + MySQL : enregistrement DCR, jeton OAuth2, création d'une API par la Publisher REST API, puis
vérification de **la ligne dans la table `AM_API`** de MySQL. Viennent ensuite la publication et la visibilité dans le
DevPortal, et deux cas d'échec contrôlés (401 sans jeton, 400 sur payload invalide).

**5. Votre couverture est de 67 % : pourquoi pas 100 % ?**
Elle porte sur nos surcharges React (les composants que nous avons modifiés). Le reste du portail est le code de WSO2,
que nous ne testons pas. L'objectif fixé était 60 %. Les tests visent les comportements (version affichée, thème,
utilisateur absent, settings manquants) plutôt que le pourcentage, et l'un d'eux a révélé un vrai bug.

**6. Vous avez des CVE critiques sous exception : n'est-ce pas contourner la sécurité ?**
Non. Trivy a bloqué (PR-7 #2). Ces trois CVE sont dans des JAR de la distribution WSO2 elle-même, que nous ne pouvons
pas remplacer sans casser Carbon. Chaque exception a une justification, un approbateur, une **date d'expiration**
(février 2027) et des contrôles compensatoires (TLS terminé par la Gateway, WSO2 non exposé directement). Quand la
correction était à notre portée (`uuid`, CVSS 7,5), nous avons corrigé au lieu d'exempter.

**7. Où sont les secrets ?**
Nulle part dans Git. Jenkins les reçoit par JCasC depuis des fichiers montés en lecture seule, Kubernetes par le Secret
`apim-secret` créé par script, et les tests d'intégration utilisent des mots de passe jetables générés à chaque build.
gitleaks tourne dans le pipeline et sur tout l'historique : aucune fuite. Le jeton Docker Hub trouvé dans l'historique
au départ a été révoqué.

**8. Que se passe-t-il si un déploiement casse la production ?**
Les smoke tests post-déploiement échouent, et le pipeline lance `rollback.sh` : `git revert` du commit de tag avec
`[skip ci]`, puis push. Argo CD redéploie l'image précédente. Il n'y a pas de boucle, car le revert est dans le dépôt
Helm et ne relance pas le pipeline applicatif. C'est démontré avec un tag cassé (`bad0000`), visible dans l'historique
Argo CD.

**9. Que se passe-t-il si le pod MySQL meurt ?**
Le StatefulSet le recrée sur le même PVC : les données sont conservées. C'est démontré en supprimant le pod. WSO2 a un
initContainer qui attend MySQL. Pour une vraie perte de données, le runbook décrit la sauvegarde et la restauration par
`mysqldump`.

**10. Pourquoi un webhook via smee.io ?**
Jenkins tourne en local et n'est pas exposé sur Internet. smee relaie les événements GitHub vers `/github-webhook/`,
ce qui donne un déclenchement immédiat sans ouvrir de port. Les livraisons sont vérifiables (toutes en HTTP 200).

**11. Quel a été l'incident le plus difficile ?**
La saturation mémoire : un build Jenkins et un build local en parallèle ont figé Docker Desktop (build develop #3).
Correction : 22 Go pour la VM WSL et un verrou « un seul gros process à la fois » (Lockable Resources dans le pipeline,
`heavy.sh` en local, SonarQube et Nexus mis en pause pendant les builds). Il y a eu aussi `--load` pour buildx, le
budget de démarrage de WSO2 porté à 6 minutes, et Grafana tué par manque de mémoire.

**12. Comment versionnez-vous ?**
Fichier `VERSION` au format `4.7.0+0.6.0[-SNAPSHOT]` (version WSO2 + version de nos personnalisations). Develop est en
SNAPSHOT, main en version finale, contrôlé par l'étape *Init*. Le tag d'image est `4.7.0_0.6.0`, avec le SHA du commit
pour les snapshots. Les pipelines Gitflow créent la release, puis le tag `0.6.0` sur main.

**13. Pourquoi SonarQube n'a-t-il pas bloqué au premier passage ?**
Le Quality Gate « Sonar way » porte sur le nouveau code ; au premier passage, il était vert. L'analyse « avant » a
quand même montré 1 bug et 3 vulnérabilités, que nous avons corrigés ou acceptés avec justification. L'étape est
bloquante (`abortPipeline: true`). Elle a d'ailleurs arrêté main #2 quand deux analyses concurrentes ont été rejetées,
d'où le verrou `sonar`.

**14. Comment supervisez-vous WSO2 sans agent dans l'image ?**
Avec des sondes blackbox : HTTP sur `/services/Version` et TCP sur MySQL, plus les métriques Kubernetes (CPU, mémoire,
redémarrages). Le tout est déployé par Argo CD. Alerte testée : WSO2 à zéro réplica, `WSO2APIMDown` passe en Firing
puis se résout.

**15. Quelles sont les limites et les prochaines étapes ?**
Limites : une seule instance WSO2 (pas de HA sur Minikube 8 Go), trois CVE amont exceptées, SonarQube Community (pas
d'analyse par branche), un seul environnement. Prochaines étapes : staging et production séparés avec promotion par PR,
secrets externes (Vault), signature des images (cosign + SBOM), HA de WSO2 et mise à jour WSO2 pour lever les
exceptions.
