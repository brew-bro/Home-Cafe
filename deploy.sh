#!/usr/bin/env bash
# 홈카페 레시피 웹앱 재배포.
# 이 폴더의 index.html 등을 수정한 뒤 실행하면 main과 gh-pages 양쪽에 푸시합니다.
# (GitHub Pages는 이 저장소의 gh-pages 브랜치에서 빌드됩니다.)
set -euo pipefail
cd "$(dirname "$0")"

git add -A
git -c user.name="ghqlddy01-lgtm" -c user.email="ghqlddy01-lgtm@users.noreply.github.com" \
    commit -m "${1:-홈카페 레시피 업데이트}"
git push origin main
git push origin main:gh-pages

echo "푸시 완료 — 30~60초 뒤 https://ghqlddy01-lgtm.github.io/Home-Cafe/ 에 반영됩니다."
