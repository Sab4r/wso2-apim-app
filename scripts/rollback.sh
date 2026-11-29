#!/bin/sh
# GitOps rollback (CDC E09): revert the last "ci: update image tag" commit on wso2-apim-helm@main and push;
# Argo CD (autosync) then redeploys the previous image. Run from Jenkins (post failure of the post-deploy
# smoke tests) with git credentials already configured (gitUsernamePassword), or by hand.
#   HELM_REPO_URL=https://github.com/Sab4r/wso2-apim-helm.git scripts/rollback.sh
# Manual alternative (no Git change, temporary until the next sync): argocd app rollback wso2 <history-id>
set -eu
URL="${HELM_REPO_URL:-https://github.com/Sab4r/wso2-apim-helm.git}"
BRANCH="${HELM_BRANCH:-main}"
DIR="${ROLLBACK_DIR:-helm-rollback-tmp}"

rm -rf "$DIR"
git clone --quiet --branch "$BRANCH" "$URL" "$DIR"
cd "$DIR"
git config user.name  "Jenkins CI"
git config user.email "jenkins-ci@apim-gitops.local"

sha=$(git log --format='%H %s' -n 50 | grep ' ci: update image tag ' | head -1 | cut -d' ' -f1)
[ -n "$sha" ] || { echo "[rollback] no image-tag commit found" >&2; exit 1; }
echo "[rollback] reverting $(git log -1 --format='%h %s' "$sha")"
git revert --no-edit "$sha"
git commit --amend -q -m "ci: rollback $(git log -1 --format=%h "$sha") (post-deploy smoke tests failed) [skip ci]" -m "This reverts commit $sha."
git push --quiet origin "$BRANCH"
echo "[rollback] pushed $(git log -1 --format='%h %s')"
grep -E '^      tag: ' wso2-chart/values.yaml
