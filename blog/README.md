# brew-bro 블로그

GitHub Pages에서 빌드 도구 없이 바로 도는 정적 블로그입니다. HTML/CSS/JS 세 파일과 글 파일 몇 개가 전부입니다.

- 주소: https://brew-bro.github.io/Home-Cafe/blog/
- 글 목록: `posts/index.json` (제목·날짜·카테고리·태그·요약·대표 이미지)
- 글 본문: `posts/<slug>.md` (마크다운 일부 문법)
- 이미지: `images/<날짜>/`
- 화면: `index.html`, `assets/style.css`, `assets/app.js`

## 글 한 편 올리는 법

1. 이미지를 `images/<YYYY-MM-DD>/`에 넣는다. (가로 1344px JPEG 권장)
2. 초안을 글 파일로 바꾼다.

       python3 tools/draft_to_post.py \
         --draft <초안.md> --slug 2026-12-16-example --cat it-ai \
         --excerpt "한 줄 요약" --published 2026-12-16T10:20:00+09:00 \
         --img images/2026-12-16/01.jpg --img images/2026-12-16/02.jpg

   `--cat` 은 `it-ai`(IT·AI), `life`(알뜰·생활 꿀팁), `homecafe`(홈카페 레시피) 중 하나다.
   초안 형식이 다르면 `posts/<slug>.md` 를 직접 써도 되고, `posts/index.json` 에 항목 하나만 추가하면 된다.
3. 커밋하고 푸시한다.

       git add -A && git commit -m "글: 2026-12-16 ..." && git push origin main && git push origin main:gh-pages

4. 30~60초 뒤 주소에서 확인한다.

## 글 파일에서 쓰는 문법

| 문법 | 결과 |
| --- | --- |
| `## 제목` | 소제목 (위쪽에 구분선) |
| `### 제목` | 작은 소제목 |
| `- 항목` | 목록 |
| `1. 항목` | 번호 목록 |
| `\| 표 \|` + 다음 줄 `\| --- \|` | 표 (좁은 화면에서는 가로 스크롤) |
| `![설명](경로 "캡션")` | 이미지 + 캡션 |
| `> 인용` | 인용 블록 |
| `**굵게**`, `*기울임*`, `` `코드` `` | 글자 모양 |
| `[글자](https://...)` | 링크 (맨 주소도 자동으로 링크) |

경로는 `blog/` 폴더 기준 상대 경로다. 예: `images/2026-12-16/01.jpg`

## 원칙

- 실명·가족·주소·연락처·계정 같은 개인정보는 글, 이미지, 메타데이터 어디에도 넣지 않는다.
- 돈·일정·법령이 걸린 글은 기준일과 출처를 본문에 남기고, 바뀔 수 있다는 안내를 붙인다.
- 외부 글을 그대로 옮기지 않고 자기 말로 다시 쓴다. 출처는 `## 참고자료`에 링크로 남긴다.
