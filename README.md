# 홈카페 레시피 (Homecafe Recipes)

브레빌 밤비노 + 와블리스 SF64s 세팅에 맞춘 홈카페 레시피 웹앱(PWA).
레시피, 원두 추천, 실전 눈금, 스톱워치, 추출 기록장을 한 화면에서 씁니다.

- 주소: https://ghqlddy01-lgtm.github.io/Home-Cafe/
- 설치: 안드로이드 크롬에서 주소를 연 뒤 메뉴 → **앱 설치 / 홈 화면에 추가**
- 모든 기록은 기기의 localStorage에만 저장되고 서버로 전송되지 않습니다.

## 운영 메모

- GitHub Pages는 이 저장소의 **`gh-pages` 브랜치**에서 빌드됩니다(`build_type: legacy`, `/` 경로).
  `main`은 원본 보관용이므로, 수정할 때는 **두 브랜치를 모두 갱신**해야 사이트에 반영됩니다.
- 재배포: 이 폴더에서 `bash deploy.sh "커밋 메시지"` (main 푸시 → gh-pages 푸시 → 30~60초 뒤 반영).

## 파일

| 파일 | 설명 |
| --- | --- |
| `index.html` | 앱 전체 (단일 파일, HTML/CSS/JS 내장) |
| `manifest.webmanifest` | PWA 매니페스트 (standalone 실행, 아이콘) |
| `icon-192.png`, `icon-512.png`, `icon-512-maskable.png` | 홈 화면 아이콘 |
| `deploy.sh` | 재배포 스크립트 |
| `.nojekyll` | Jekyll 처리 없이 그대로 서빙 |
