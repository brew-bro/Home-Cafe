#!/usr/bin/env python3
"""초안(.md) → 블로그 글(posts/*.md) + posts/index.json 갱신.

매일 발행 초안은 아래 형식을 따른다고 가정한다.

    ---
    title_real: "제목"
    date: 2026-12-15
    category: IT·AI (categoryNo=12)
    ---
    ## 5. 본문 전문
    ...
    ## 6. 참고자료 (본문 하단에 붙일 출처)
    ...

본문 안의 `01 소제목` 은 `## 01 소제목` 으로, `· 항목` 은 `- 항목` 으로 바꾸고,
`[이미지 N]` 자리는 넘겨받은 이미지 경로 순서대로 <figure> 마크다운으로 채운다.
참고자료는 `## 참고자료` 목록으로 붙인다.

쓰는 법:
    python3 tools/draft_to_post.py \
        --draft ../../work/blog/drafts/2026-12-15-예시.md \
        --slug 2026-12-15-example \
        --cat it-ai \
        --excerpt "한 줄 요약" \
        --img images/2026-12-15/01.jpg --img images/2026-12-15/02.jpg

이미지는 저장소의 images/ 아래로 미리 복사해 두고 상대 경로로 넘긴다.
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS = os.path.join(ROOT, "posts")
INDEX = os.path.join(POSTS, "index.json")

CAT_BY_LABEL = {
    "IT·AI": "it-ai",
    "알뜰·생활 꿀팁": "life",
    "홈카페": "homecafe",
    "홈카페 레시피": "homecafe",
}


def split_front_matter(text):
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    head = text[3:end].strip()
    body = text[end + 4:].lstrip("\n")
    meta = {}
    for line in head.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, body


def section(body, start_pat, end_pat):
    """`## 5. 본문 전문` 처럼 번호가 붙은 절을 뽑는다."""
    lines = body.splitlines()
    out, inside = [], False
    for line in lines:
        if re.match(start_pat, line.strip()):
            inside = True
            continue
        if inside and re.match(end_pat, line.strip()):
            break
        if inside:
            out.append(line)
    return "\n".join(out).strip("\n")


def clean_heading(line):
    m = re.match(r"^(\d{2})\s+(.+)$", line.strip())
    if m:
        return "## %s %s" % (m.group(1), m.group(2).strip())
    return None


def convert_body(raw, images):
    out = []
    img_iter = list(images)
    for line in raw.splitlines():
        s = line.rstrip()
        m = re.match(r"^\[이미지\s*(\d+)\]\s*$", s.strip())
        if m:
            n = int(m.group(1)) - 1
            if n < len(images):
                path = images[n]
                out.append("![글 이미지 %d](%s)" % (n + 1, path))
                out.append("")
            continue
        h = clean_heading(s)
        if h:
            out.append("")
            out.append(h)
            out.append("")
            continue
        if s.startswith("· ") or s.startswith("• "):
            out.append("- " + s[2:].strip())
            continue
        out.append(s)
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    del img_iter
    return text.strip()


def convert_sources(raw):
    items = []
    for line in raw.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith("· ") or s.startswith("- ") or s.startswith("• "):
            items.append("- " + s[2:].strip())
    return "\n".join(items)


def read_tags(body):
    """`## 3. 태그 10개` 줄에서 태그를 뽑는다."""
    sec = section(body, r"^##\s*3\..*태그.*$", r"^##\s*4\..*$")
    if not sec:
        return []
    line = " ".join(l.strip() for l in sec.splitlines() if l.strip())
    parts = re.split(r"\s*/\s*", line)
    tags = []
    for p in parts:
        p = p.strip().strip("`")
        if p and len(p) <= 20:
            tags.append(p)
    return tags


def guess_cat(meta):
    label = (meta.get("category") or "").split("(")[0].strip()
    return CAT_BY_LABEL.get(label, "life")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--cat", default="", help="it-ai / life / homecafe (없으면 초안에서 추정)")
    ap.add_argument("--title", default="")
    ap.add_argument("--excerpt", default="")
    ap.add_argument("--img", action="append", default=[])
    ap.add_argument("--published", default="", help="정렬용 ISO 시각 (없으면 날짜만)")
    args = ap.parse_args()

    with open(args.draft, encoding="utf-8") as f:
        text = f.read()
    meta, body = split_front_matter(text)

    title = args.title or meta.get("title_real") or ""
    if not title:
        m = re.search(r"^#\s+(.+)$", body, re.M)
        title = m.group(1).strip() if m else args.slug
    date = meta.get("date") or args.slug[:10]
    cat = args.cat or guess_cat(meta)

    raw_body = section(body, r"^##\s*5\..*$", r"^##\s*6\..*$")
    raw_src = section(body, r"^##\s*6\..*$", r"^##\s*7\..*$")
    if not raw_body:
        sys.exit("본문 절(## 5. 본문 전문)을 찾지 못했습니다: %s" % args.draft)

    post_md = convert_body(raw_body, args.img)
    src_md = convert_sources(raw_src)
    if src_md:
        post_md += "\n\n## 참고자료\n\n" + src_md

    os.makedirs(POSTS, exist_ok=True)
    post_file = args.slug + ".md"
    with open(os.path.join(POSTS, post_file), "w", encoding="utf-8") as f:
        f.write(post_md.rstrip() + "\n")

    excerpt = args.excerpt
    if not excerpt:
        first = ""
        for para in post_md.split("\n\n"):
            p = para.strip()
            if p and not p.startswith("#") and not p.startswith("!["):
                first = re.sub(r"\s+", " ", p)
                break
        excerpt = first[:110]

    entry = {
        "slug": args.slug,
        "title": title,
        "date": date,
        "cat": cat,
        "tags": read_tags(body),
        "excerpt": excerpt,
        "cover": args.img[0] if args.img else "",
        "file": post_file,
    }
    if args.published:
        entry["published"] = args.published

    data = {"posts": []}
    if os.path.exists(INDEX):
        with open(INDEX, encoding="utf-8") as f:
            data = json.load(f)
    data["posts"] = [p for p in data.get("posts", []) if p.get("slug") != args.slug]
    data["posts"].append(entry)
    data["posts"].sort(key=lambda p: (p.get("published") or p.get("date") or "", p.get("slug") or ""), reverse=True)
    with open(INDEX, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("글 저장: posts/%s" % post_file)
    print("글자 수: %d" % len(post_md))
    print("제목: %s" % title)
    print("카테고리: %s / 태그 %d개 / 이미지 %d장" % (cat, len(entry["tags"]), len(args.img)))


if __name__ == "__main__":
    main()
