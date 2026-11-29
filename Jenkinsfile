final String comparatorRegex   = 'REGEXP'
final String branchMain        = 'main'
final String branchDevelop     = 'develop'
final String releaseBranchPattern = /^release\/(\d+\.\d+\.\d+)$/
final String hotfixBranchPattern  = /^hotfix\/(\d+\.\d+\.\d+)$/

// Docker tags may not contain '+' -> replace with '_'
String dockerTag(String version) {
    return version.replace('+', '_')
}

// Splits "4.7.0+0.4.0-RC1" into [wso2: '4.7.0', custom: '0.4.0', tag: 'RC1']
Map parseVersion(String raw) {
    def m = raw.trim() =~ /^(\d+\.\d+\.\d+)\+(\d+\.\d+\.\d+)(?:-(.+))?$/
    if (!m) {
        error("VERSION file malformed: '${raw}' (expected <WSO2>+<MAJOR.MINOR.PATCH>[-TAG])")
    }
    return [wso2: m[0][1], custom: m[0][2], tag: m[0][3] ?: '']
}

void runCheckedStep(String checkName, String title, Closure body) {
    String completed = 'COMPLETED'
    publishChecks name: checkName, title: title, status: 'IN_PROGRESS'
    try {
        body()
        publishChecks name: checkName, title: title,
                      status: completed, conclusion: 'SUCCESS'
    } catch (err) {
        publishChecks name: checkName, title: title,
                      status: completed, conclusion: 'FAILURE',
                      summary: "Failed: ${err.message}"
        throw err
    }
}

pipeline {
    // The deployment guide runs builds on the Jenkins controller (no 'slave_1' agent exists).
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    environment {
        IMAGE_NAME      = "sab4r/wso2am-custom"
        DOCKER_REGISTRY = "index.docker.io/v1/"
        GITHUB_CREDS    = "github-credentials"
        GITHUB_APP      = "github-app-jenkins"
        DOCKER_CREDS    = "dockerhub-credentials"
        REPO_OWNER      = "Sab4r"
        APP_REPO        = "wso2-apim-app"
        HELM_REPO       = "wso2-apim-helm"
        HELM_BRANCH     = "main"
        HELM_PATH       = "wso2-chart"
        // Unique docker compose project per build for the integration tests
        COMPOSE_PROJECT_NAME = "it-${env.BUILD_TAG.toLowerCase().replaceAll('[^a-z0-9-]', '-')}"
    }

    stages {

        stage('Init') {
            steps {
                script {
                    runCheckedStep('init', 'Resolve version & image tag') {

                        env.GIT_SHA = sh(
                            script: 'git rev-parse --short HEAD',
                            returnStdout: true
                        ).trim()

                        env.RAW_VERSION = readFile('VERSION').trim()
                        def v = parseVersion(env.RAW_VERSION)
                        env.WSO2_VERSION   = v.wso2
                        env.CUSTOM_VERSION = v.custom
                        env.VERSION_TAG    = v.tag

                        // release/* resolves its tag later in 'Compute RC tag'
                        if (env.BRANCH_NAME ==~ releaseBranchPattern) {
                            env.DEPLOY_ENV = 'staging'
                            echo "Release branch detected - IMAGE_TAG deferred to 'Compute RC tag'"

                        } else if (env.BRANCH_NAME == branchMain) {
                            if (v.tag) {
                                error("main must carry a final VERSION, got pre-release tag '-${v.tag}'")
                            }
                            env.IMAGE_TAG  = dockerTag("${v.wso2}+${v.custom}")
                            env.DEPLOY_ENV = 'production'

                        } else if (env.BRANCH_NAME == branchDevelop) {
                            if (v.tag != 'SNAPSHOT') {
                                error("${env.BRANCH_NAME} expects a -SNAPSHOT VERSION, got '-${v.tag ?: '(none)'}'")
                            }
                            env.IMAGE_TAG  = dockerTag("${v.wso2}+${v.custom}-SNAPSHOT-${env.GIT_SHA}")
                            env.DEPLOY_ENV = 'staging'

                        } else if (env.BRANCH_NAME ==~ hotfixBranchPattern) {
                            // Jenkinsfile.hotfix (ci-app-pipelines) writes a FINAL version X+Y.Z.W
                            if (v.tag) {
                                error("${env.BRANCH_NAME} expects a final VERSION (no suffix), got '-${v.tag}'")
                            }
                            def hm = env.BRANCH_NAME =~ hotfixBranchPattern
                            String hotfixVersion = hm[0][1]
                            if (hotfixVersion != v.custom) {
                                error("Branch version (${hotfixVersion}) != VERSION file custom version (${v.custom})")
                            }
                            env.IMAGE_TAG  = dockerTag("${v.wso2}+${v.custom}-${env.GIT_SHA}")
                            env.DEPLOY_ENV = 'staging'

                        } else if (env.CHANGE_ID) {
                            env.IMAGE_TAG  = dockerTag("${v.wso2}+${v.custom}-pr${env.CHANGE_ID}-${env.GIT_SHA}")
                            env.DEPLOY_ENV = 'none'

                        } else {
                            env.IMAGE_TAG  = dockerTag("${v.wso2}+${v.custom}-${env.GIT_SHA}")
                            env.DEPLOY_ENV = 'none'
                        }

                        if (env.IMAGE_TAG) {
                            currentBuild.displayName = "[${env.BRANCH_NAME}] ${env.IMAGE_NAME}:${env.IMAGE_TAG}"
                        }

                        echo """
                        Branch      : ${env.BRANCH_NAME}
                        Git SHA     : ${env.GIT_SHA}
                        VERSION     : ${env.RAW_VERSION}
                        Image Tag   : ${env.IMAGE_TAG ?: '(deferred)'}
                        Deploy Env  : ${env.DEPLOY_ENV}
                        """
                    }
                }
            }
        }

        stage('Compute RC tag') {
            when {
                allOf {
                    not { changeRequest() }
                    branch pattern: 'release/.*', comparator: comparatorRegex
                }
            }
            steps {
                script {
                    runCheckedStep('rc-tag', 'Compute, commit & create RC tag') {
                        def m = env.BRANCH_NAME =~ releaseBranchPattern
                        if (!m) { error("Branch doesn't match release/X.Y.Z: ${env.BRANCH_NAME}") }
                        env.RELEASE_VERSION = m[0][1]

                        if (env.RELEASE_VERSION != env.CUSTOM_VERSION) {
                            error("Branch version (${env.RELEASE_VERSION}) != VERSION file custom version (${env.CUSTOM_VERSION})")
                        }

                        withCredentials([gitUsernamePassword(credentialsId: env.GITHUB_APP)]) {
                            sh 'git fetch --tags --force'

                            // Match both legacy '-rc.N' and current '-RCN'
                            def existing = sh(
                                script: "git tag -l 'v${env.RELEASE_VERSION}-RC*' 'v${env.RELEASE_VERSION}-rc.*'",
                                returnStdout: true
                            ).trim()

                            int nextRc = 1
                            if (existing) {
                                int highest = 0
                                existing.readLines().each { line ->
                                    def rc = line.trim() =~ /-[Rr][Cc]\.?(\d+)$/
                                    if (rc) {
                                        int n = rc[0][1] as int
                                        if (n > highest) { highest = n }
                                    }
                                }
                                nextRc = highest + 1
                            }

                            env.RC_NUMBER  = "${nextRc}"
                            env.RC_TAG     = "v${env.RELEASE_VERSION}-RC${nextRc}"
                            env.NEW_VERSION = "${env.WSO2_VERSION}+${env.RELEASE_VERSION}-RC${nextRc}"
                            env.IMAGE_TAG   = dockerTag(env.NEW_VERSION)

                            writeFile file: 'VERSION', text: "${env.NEW_VERSION}\n"

                            sh """
                                git config user.email 'jenkins-ci@wso2-project'
                                git config user.name 'Jenkins CI'

                                git add VERSION
                                git commit -m 'ci: bump VERSION to ${env.NEW_VERSION} [skip ci]'
                                git tag -a ${env.RC_TAG} -m 'Release candidate ${nextRc} for ${env.RELEASE_VERSION}'

                                git push origin HEAD:${env.BRANCH_NAME}
                                git push origin ${env.RC_TAG}
                            """
                        }

                        currentBuild.displayName = "[${env.BRANCH_NAME}] ${env.IMAGE_NAME}:${env.IMAGE_TAG}"
                        echo "RC tag ${env.RC_TAG} created - image tag ${env.IMAGE_TAG}"
                    }
                }
            }
        }

        stage('Unit Tests') {
            steps {
                script {
                    runCheckedStep('unit-tests', 'Unit tests (Jest + React Testing Library)') {
                        sh '''
                          set -e
                          mkdir -p reports
                          cd ui-customization
                          npm ci --no-audit --no-fund
                          npm run test:ci
                        '''
                    }
                }
            }
        }

        stage('Secrets Scan') {
            steps {
                script {
                    runCheckedStep('secrets-scan', 'gitleaks (full history)') {
                        sh '''
                          mkdir -p reports
                          gitleaks detect --no-banner --redact --report-format json --report-path reports/gitleaks.json
                        '''
                    }
                }
            }
        }

        // SonarQube Community keeps one analysis history per project: concurrent analyses (develop + main)
        // are rejected ("date older than last analysis", main #2). Analysis + Quality Gate run under lock "sonar".
        stage('Quality (SonarQube)') {
            options { lock(resource: 'sonar') }
            stages {
                stage('SonarQube') {
                    steps {
                        script {
                            runCheckedStep('sonarqube', 'SonarQube analysis') {
                                // Holding the "sonar" lock means no heavy block runs: make sure SonarQube is not left paused
                            sh 'docker unpause apim-tools-sonarqube-1 apim-tools-sonar-db-1 >/dev/null 2>&1 || true'
                            withSonarQubeEnv('sonarqube') {
                                    sh "sonar-scanner -Dsonar.projectVersion=${env.CUSTOM_VERSION} -Dsonar.scm.revision=${env.GIT_COMMIT}"
                                }
                            }
                        }
                    }
                }

                stage('Quality Gate') {
                    steps {
                        script {
                            runCheckedStep('quality-gate', 'SonarQube Quality Gate') {
                                timeout(time: 5, unit: 'MINUTES') {
                                    waitForQualityGate abortPipeline: true
                                }
                            }
                        }
                    }
                }
            }
        }

        stage('Dependency-Check') {
            steps {
                script {
                    runCheckedStep('dependency-check', 'OWASP Dependency-Check (CVSS >= 7 blocks)') {
                        withCredentials([string(credentialsId: 'nvd-api-key', variable: 'NVD_KEY')]) {
                            sh '''
                              mkdir -p reports/dependency-check
                              # NVD data from the shared cache (dc-data volume), refreshed out of band with the NVD key
                              # (heavy.sh run nvd-update): the build never waits on the NVD API.
                              dependency-check --project wso2-apim-app \
                                --scan ui-customization/package-lock.json --scan packaging/pom.xml \
                                --data /var/cache/dependency-check --noupdate \
                                --disableOssIndex --suppression security/dependency-check-suppressions.xml \
                                --format HTML --format XML --format JSON --out reports/dependency-check \
                                --failOnCVSS 7
                            '''
                        }
                    }
                }
            }
        }

        // One heavy process at a time on the shared Docker host (image build + integration stack):
        // global lock "heavy" (Lockable Resources) + SonarQube/Nexus paused, always resumed afterwards.
        stage('Image + integration (heavy)') {
            // Also holds "sonar": SonarQube is paused here, so no analysis of another job may run meanwhile (PR-8 #1 timed out)
            options { lock(resource: 'heavy', extra: [[resource: 'sonar']]) }
            stages {
                stage('Pause tools') {
                    steps { sh 'docker pause apim-tools-sonarqube-1 apim-tools-sonar-db-1 apim-tools-nexus-1 >/dev/null 2>&1 || true' }
                }
                stage('Build') {
                    steps {
                        script {
                            runCheckedStep('build', 'Build Docker image') {
                                echo "Build ${env.IMAGE_NAME}:${env.IMAGE_TAG}"
                                sh """
                                docker build \\
                                  --load \\
                                  --label git-sha=${env.GIT_SHA} \\
                                  --label branch=${env.BRANCH_NAME} \\
                                  --label version=${env.RAW_VERSION} \\
                                  -t ${env.IMAGE_NAME}:${env.IMAGE_TAG} .
                                """
                            }
                        }
                    }
                }

                stage('Inspect Image') {
                    steps {
                        script {
                            runCheckedStep('inspect', 'Inspect Docker image') {
                                sh "docker image inspect ${env.IMAGE_NAME}:${env.IMAGE_TAG}"
                            }
                        }
                    }
                }

                stage('Trivy Scan') {
                    steps {
                        script {
                            runCheckedStep('trivy', 'Trivy image scan (fixable CRITICAL blocks)') {
                                sh """
                                  mkdir -p reports/trivy
                                  trivy image --quiet --scanners vuln --severity HIGH,CRITICAL --format json \
                                    --output reports/trivy/trivy-image.json ${env.IMAGE_NAME}:${env.IMAGE_TAG} || true
                                  trivy image --quiet --scanners vuln --severity HIGH,CRITICAL --format table \
                                    --output reports/trivy/trivy-image.txt ${env.IMAGE_NAME}:${env.IMAGE_TAG} || true
                                  trivy image --quiet --scanners vuln --severity CRITICAL --ignore-unfixed \
                                    --ignorefile security/.trivyignore --exit-code 1 ${env.IMAGE_NAME}:${env.IMAGE_TAG}
                                """
                            }
                        }
                    }
                }

                stage('Integration Tests') {
                    steps {
                        script {
                            runCheckedStep('integration-tests', 'Integration tests (compose APIM + MySQL, pytest)') {
                                // Throw-away passwords generated per build: no credential stored for the IT stack.
                                sh '''
                                  set -e
                                  mkdir -p reports
                                  set +x   # never trace the throw-away passwords into the build log
                                  export WSO2_ADMIN_PASSWORD="$(openssl rand -hex 16)"
                                  export MYSQL_ROOT_PASSWORD="$(openssl rand -hex 16)"
                                  export MYSQL_APIM_PASSWORD="$(openssl rand -hex 16)"
                                  set -x
                                  export APIM_HTTPS_PORT=0 APIM_GW_PORT=0
                                  sh scripts/compose-up.sh
                                  docker compose --profile it build tests
                                  rc=0
                                  docker compose --profile it run --name "${COMPOSE_PROJECT_NAME}-runner" tests || rc=$?
                                  docker cp "${COMPOSE_PROJECT_NAME}-runner:/reports/junit-it.xml" reports/junit-it.xml || true
                                  if [ "$rc" -ne 0 ]; then
                                    docker compose logs --no-color --tail=200 apim > reports/it-apim.log 2>&1 || true
                                  fi
                                  exit "$rc"
                                '''
                            }
                        }
                    }
                    post {
                        always {
                            sh '''
                              docker rm -f "${COMPOSE_PROJECT_NAME}-runner" >/dev/null 2>&1 || true
                              docker compose --profile it down -v --remove-orphans --rmi local || true
                            '''
                        }
                    }
                }

                stage('Smoke Test') {
                    steps {
                        script {
                            runCheckedStep('smoke-test', 'Smoke test of the image (/services/Version)') {
                                // Container on the "jenkins" network so the controller reaches it by name.
                                sh """
                                  set -e
                                  docker rm -f wso2-test-${env.GIT_SHA} >/dev/null 2>&1 || true
                                  docker run -d --name wso2-test-${env.GIT_SHA} --network jenkins ${env.IMAGE_NAME}:${env.IMAGE_TAG}
                                  sh scripts/wait-for-apim.sh https://wso2-test-${env.GIT_SHA}:9443 600
                                  curl -sk https://wso2-test-${env.GIT_SHA}:9443/services/Version | grep -q 'WSO2'
                                  docker inspect -f '{{.State.Running}}' wso2-test-${env.GIT_SHA} | grep -q true
                                """
                            }
                        }
                    }
                    post {
                        always {
                            sh "docker rm -f wso2-test-${env.GIT_SHA} >/dev/null 2>&1 || true"
                        }
                    }
                }
            }
            post {
                always { sh 'docker unpause apim-tools-sonarqube-1 apim-tools-sonar-db-1 apim-tools-nexus-1 >/dev/null 2>&1 || true' }
            }
        }

        stage('Package & Publish Nexus') {
            when {
                allOf {
                    not { changeRequest() }
                    anyOf { branch branchDevelop; branch branchMain }
                }
            }
            steps {
                script {
                    runCheckedStep('nexus', 'Maven artefact apim-customization -> Nexus') {
                        // UI dist taken from the image just built and tested (no second webpack build)
                        String rev = env.BRANCH_NAME == branchMain ? env.CUSTOM_VERSION : "${env.CUSTOM_VERSION}-SNAPSHOT"
                        sh """
                          set -e
                          rm -rf packaging/target/ui-dist && mkdir -p packaging/target/ui-dist/devportal packaging/target/ui-dist/publisher
                          cid=\$(docker create ${env.IMAGE_NAME}:${env.IMAGE_TAG})
                          W=/home/wso2carbon/wso2am-4.7.0/repository/deployment/server/webapps
                          docker cp \$cid:\$W/devportal/site/public/dist packaging/target/ui-dist/devportal/dist
                          docker cp \$cid:\$W/publisher/site/public/dist packaging/target/ui-dist/publisher/dist
                          docker rm \$cid >/dev/null
                        """
                        configFileProvider([configFile(fileId: 'nexus-maven-settings', variable: 'MVN_SETTINGS')]) {
                            sh "mvn -B -q -s \"\$MVN_SETTINGS\" -f packaging/pom.xml deploy -Drevision=${rev}"
                        }
                        echo "Published tn.esprim.apimgitops:apim-customization:${rev}"
                    }
                }
            }
        }

        stage('Push') {
            when {
                allOf {
                    not { changeRequest() }
                    anyOf {
                        branch branchDevelop
                        branch branchMain
                        branch pattern: 'release/.*', comparator: comparatorRegex
                        branch pattern: 'hotfix/.*',  comparator: comparatorRegex
                    }
                }
            }
            steps {
                script {
                    runCheckedStep('push', 'Push to Docker Hub') {
                        docker.withRegistry("https://${env.DOCKER_REGISTRY}", env.DOCKER_CREDS) {
                            docker.image("${env.IMAGE_NAME}:${env.IMAGE_TAG}").push()
                            echo "Docker image pushed: ${env.IMAGE_NAME}:${env.IMAGE_TAG}"

                            if (env.BRANCH_NAME == branchMain) {
                                docker.image("${env.IMAGE_NAME}:${env.IMAGE_TAG}").push('latest')
                                echo "Docker image pushed: ${env.IMAGE_NAME}:latest"
                            }
                        }
                    }
                }
            }
        }

        stage('Update Helm') {
            when {
                allOf {
                    not { changeRequest() }
                    anyOf {
                        branch branchDevelop
                        branch branchMain
                    }
                }
            }
            steps {
                script {
                    runCheckedStep('helm', 'Update Helm values') {
                        echo 'Update helm-repo values.yaml'

                        // gitUsernamePassword: no token in the clone URL, logs or .git/config
                        withCredentials([gitUsernamePassword(credentialsId: env.GITHUB_CREDS)]) {
                            sh """
                            set -e
                            rm -rf helm-repo-temp

                            git clone --branch ${env.HELM_BRANCH} https://github.com/${env.REPO_OWNER}/${env.HELM_REPO}.git helm-repo-temp
                            cd helm-repo-temp
                            git config user.name  "Jenkins CI"
                            git config user.email "jenkins-ci@wso2-project"

                            # Only wso2.deployment.image.tag (6-space indent) is touched, then verified
                            sed -i -E 's|^(      tag: ).*\$|\\1"${env.IMAGE_TAG}"|' ${env.HELM_PATH}/values.yaml
                            test "\$(grep -c '^      tag: "${env.IMAGE_TAG}"\$' ${env.HELM_PATH}/values.yaml)" -eq 1

                            git add ${env.HELM_PATH}/values.yaml

                            if ! git diff --cached --quiet; then
                                git commit -m "ci: update image tag ${env.IMAGE_TAG} [skip ci]"
                                git push origin ${env.HELM_BRANCH}
                            else
                                echo 'No changes detected.'
                            fi
                            """
                            echo 'Helm repository updated.'
                        }
                    }
                }
            }
        }
        stage('Wait Argo CD Sync') {
            when {
                allOf {
                    not { changeRequest() }
                    anyOf { branch branchDevelop; branch branchMain }
                }
            }
            steps {
                script {
                    runCheckedStep('argocd-sync', 'Argo CD sync + health') {
                        withCredentials([string(credentialsId: 'argocd-token', variable: 'ARGOCD_AUTH_TOKEN')]) {
                            sh '''
                              set -e
                              A="--server 192.168.58.2:30080 --plaintext --grpc-web"
                              argocd app get wso2 $A --refresh >/dev/null
                              # wait until Argo CD has rendered the new tag, then until Synced + Healthy
                              for i in $(seq 1 60); do
                                img=$(argocd app manifests wso2 $A --source live 2>/dev/null | grep -m1 'image: docker.io/sab4r/wso2am-custom' || true)
                                case "$img" in *"$IMAGE_TAG"*) break;; esac
                                sleep 10
                              done
                              argocd app wait wso2 $A --sync --health --timeout 900
                            '''
                        }
                    }
                }
            }
        }

        stage('Post-deploy Smoke Tests') {
            when {
                allOf {
                    not { changeRequest() }
                    anyOf { branch branchDevelop; branch branchMain }
                }
            }
            steps {
                script {
                    runCheckedStep('smoke-k8s', 'Post-deploy smoke tests (health + business call)') {
                        withCredentials([file(credentialsId: 'kubeconfig-minikube', variable: 'KUBECONFIG'),
                                         string(credentialsId: 'wso2-admin', variable: 'WSO2_ADMIN_PASSWORD')]) {
                            sh '''
                              set -e
                              SVC=$(kubectl -n apim get svc -o name | grep -m1 'am-service$' || kubectl -n apim get svc -o name | grep -m1 'wso2am')
                              kubectl -n apim port-forward "$SVC" 19443:9443 >/tmp/pf-$BUILD_TAG.log 2>&1 &
                              PF=$!
                              trap 'kill $PF 2>/dev/null || true' EXIT
                              sleep 5
                              BASE_URL=https://localhost:19443 sh scripts/smoke-k8s.sh
                            '''
                        }
                    }
                }
            }
            post {
                failure {
                    script {
                        // GitOps rollback: revert the image-tag commit, Argo CD redeploys the previous image
                        withCredentials([gitUsernamePassword(credentialsId: env.GITHUB_CREDS)]) {
                            sh "HELM_REPO_URL=https://github.com/${env.REPO_OWNER}/${env.HELM_REPO}.git sh scripts/rollback.sh"
                        }
                    }
                }
            }
        }

    }

    post {
        success {
            echo """
            PIPELINE SUCCESS
            Branch       : ${env.BRANCH_NAME}
            Commit       : ${env.GIT_SHA ?: 'n/a'}
            Version      : ${env.RAW_VERSION ?: 'n/a'}
            Image        : ${env.IMAGE_NAME}:${env.IMAGE_TAG ?: 'n/a'}
            Build Number : ${env.BUILD_NUMBER}
            """
        }
        failure {
            echo """
            PIPELINE FAILED
            Branch       : ${env.BRANCH_NAME}
            Commit       : ${env.GIT_SHA ?: 'n/a'}
            Version      : ${env.RAW_VERSION ?: 'n/a'}
            Image        : ${env.IMAGE_NAME}:${env.IMAGE_TAG ?: 'n/a'}
            Build Number : ${env.BUILD_NUMBER}
            """
        }
        always {
            junit allowEmptyResults: true, testResults: 'reports/junit-*.xml'
            archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/**, coverage/lcov.info, coverage/cobertura-coverage.xml'
            publishHTML(target: [allowMissing: true, alwaysLinkToLastBuild: true, keepAll: true,
                                 reportDir: 'reports/dependency-check', reportFiles: 'dependency-check-report.html',
                                 reportName: 'Dependency-Check'])
            publishHTML(target: [allowMissing: true, alwaysLinkToLastBuild: true, keepAll: true,
                                 reportDir: 'reports/trivy', reportFiles: 'trivy-image.txt',
                                 reportName: 'Trivy image'])
            script {
                if (env.GIT_SHA) {
                    sh "docker rm -f wso2-test-${env.GIT_SHA} 2>/dev/null || true"
                }
                if (env.IMAGE_TAG) {
                    sh "docker rmi ${env.IMAGE_NAME}:${env.IMAGE_TAG} 2>/dev/null || true"
                }
            }
            cleanWs()
        }
    }
}
