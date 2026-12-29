#!/usr/bin/env bash
# Called only by the two write jobs after rechecking the candidate.
set -euo pipefail
kind=$1 file=$2 digest=$3
[[ $kind == apk || $kind == book ]]
[[ $GITHUB_REF == refs/heads/main && $GITHUB_EVENT_NAME == workflow_dispatch ]]
[[ -f $file && ! -L $file && $digest =~ ^[0-9a-f]{64}$ ]]
tag="$kind-$GITHUB_RUN_ID-$GITHUB_RUN_ATTEMPT"
name=${file##*/}
[[ $name =~ ^[a-zA-Z0-9_.-]+$ ]]
current() {
  [[ $(gh api "repos/$GITHUB_REPOSITORY/git/ref/heads/main" --jq .object.sha) == "$GITHUB_SHA" ]]
}
check() {
  printf '%s  %s\n' "$digest" "$1" | sha256sum -c -
}
download() {
  local dir
  dir=$(mktemp -d)
  gh release download "$tag" --pattern "$name" --dir "$dir" || return 1
  check "$dir/$name"
}
check "$file"
current
gh release create "$tag" "$file" --draft --target "$GITHUB_SHA" --latest=false --notes "SHA-256 $digest"
download
current
gh release edit "$tag" --draft=false --latest=false
download || { echo "::error::SEC-09 stop distribution and verify public asset"; exit 1; }
