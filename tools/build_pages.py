#!/usr/bin/env python3
"""GitHub Pages 원본 만들기 — 웹 변환기 + 문서(hmjb 글꼴 적용) (Issue31 · 2026.12.14 사용자 결정 «깃허브 페이지 따로»)

  python3 tools/build_pages.py <출력폴더>     # 공개 저장소의 GitHub Actions 가 실행 → actions/jekyll-build-pages

결과 구조 (https://finfra.github.io/hmjb/):
  index.html · app.js · words.json · js/ · fonts/   ← 웹 변환기 (tools/build_site.py 와 같은 묶음 · 글꼴 zip 은 GitHub Release 링크)
  docs/*.md                                         ← 설명 문서 (Jekyll 이 HTML 로)
  spec/*.md                                         ← 정본 규칙 3편
  _config.yml · _layouts/default.html               ← 문서 화면에 hmjb 글꼴(옛 자모 범위만) 적용

* GitHub 저장소 화면은 웹폰트를 못 붙여 옛 자모가 깨져 보임 — 문서는 이 Pages 에서 읽게 한다
* 공개 저장소(export_public.py 결과) 안에서도, 이 repo 에서도 돌아감(같은 상대 경로)
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_site  # noqa: E402

REPO = "https://github.com/Finfra/hmjb"
SPEC = ["훈민정발-발음정의_v2.md", "훈민정발-정책_v2.md", "중간표기.md"]

CONFIG = """title: 훈민정발 (hmjb)
description: 영어 발음을 훈민정음 자모로 — 정본은 음절을 표기한 IPA, 훈민정발은 그것을 한글로 그린 것
baseurl: /hmjb
url: https://finfra.github.io
markdown: kramdown
plugins:
  - jekyll-relative-links
  - jekyll-readme-index
  - jekyll-optional-front-matter
relative_links:
  enabled: true
  collections: false
defaults:
  - scope: { path: "" }
    values: { layout: default }
exclude: [MANIFEST.txt]
"""

LAYOUT = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ page.title | default: site.title }}</title>
<style>
  /* 옛 자모·첫가끝 범위만 hmjb 글꼴 — 현대 한글·라틴은 시스템 글꼴 그대로 */
  @font-face { font-family: "hmjb Old"; src: url("{{ '/fonts/hmjbGothic/hmjbGothic-Regular.woff2' | relative_url }}") format("woff2");
    unicode-range: U+1100-11FF, U+302E-302F, U+A960-A97F, U+D7B0-D7FF; font-display: swap; }
  :root { --fg:#1d1d1f; --muted:#6e6e73; --line:#e5e5ea; --accent:#0a66c2; --bg:#fff; --soft:#f5f5f7; }
  @media (prefers-color-scheme: dark) { :root { --fg:#f5f5f7; --muted:#a1a1a6; --line:#3a3a3c; --accent:#4ea1ff; --bg:#1c1c1e; --soft:#2c2c2e; } }
  body { margin:0; font: 16px/1.7 "hmjb Old", -apple-system, BlinkMacSystemFont, "Segoe UI", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif; color:var(--fg); background:var(--bg); }
  nav { border-bottom:1px solid var(--line); padding:10px 20px; font-size:14px; display:flex; gap:16px; flex-wrap:wrap; }
  nav a { color:var(--accent); text-decoration:none; }
  main { max-width:880px; margin:0 auto; padding:24px 20px 60px; }
  table { border-collapse:collapse; margin:12px 0; display:block; overflow-x:auto; }
  th, td { border:1px solid var(--line); padding:6px 10px; text-align:left; }
  th { background:var(--soft); }
  code { background:var(--soft); padding:1px 4px; border-radius:4px; font-family: "hmjb Old", ui-monospace, Menlo, monospace; }
  pre { background:var(--soft); padding:12px; overflow-x:auto; }
  pre code { padding:0; }
  blockquote { margin:12px 0; padding:4px 14px; border-left:4px solid var(--line); color:var(--muted); }
  a { color:var(--accent); }
  footer { max-width:880px; margin:0 auto; padding:0 20px 40px; font-size:13px; color:var(--muted); }
</style>
</head>
<body>
<nav>
  <a href="{{ '/' | relative_url }}">변환기</a>
  <a href="{{ '/docs/' | relative_url }}">소개</a>
  <a href="{{ '/docs/why.html' | relative_url }}">왜 쓰는가</a>
  <a href="{{ '/docs/use-cases.html' | relative_url }}">어디에 좋은가</a>
  <a href="{{ '/docs/rules.html' | relative_url }}">표기 규칙</a>
  <a href="{{ '/docs/faq.html' | relative_url }}">FAQ</a>
  <a href="{{ '/spec/훈민정발-발음정의_v2.html' | relative_url }}">정본 규칙표</a>
  <a href="REPO">GitHub</a>
</nav>
<main>
{{ content }}
</main>
<footer>코드 MIT · 문서 CC BY 4.0 · 글꼴 SIL OFL 1.1 — <a href="REPO">REPO</a></footer>
</body>
</html>
""".replace("REPO", REPO)


def md_for_pages(text, here):
    """문서 링크를 Pages 구조로 — here: 'docs' | 'spec'"""
    # Jekyll 이 date 를 날짜로 해석하다 실패하지 않게 (YYYY.MM.DD 는 문자열)
    text = re.sub(r"^date:", "updated:", text, count=1, flags=re.M)
    text = text.replace("](../_doc_arch/", "](../spec/")
    for f in ("LICENSE", "LICENSE-docs.md"):
        text = text.replace(f"](../{f})", f"]({REPO}/blob/main/{f})")
    text = re.sub(r"\]\(\.\./assets/fonts/([^)]+)\)", rf"]({REPO}/blob/main/assets/fonts/\1)", text)
    text = re.sub(r"\]\(\.\./fonts/([^)]+)\)", rf"]({REPO}/blob/main/fonts/\1)", text)   # 폰트 공개 문서(Issue33)
    if here == "spec":
        # 정본 안의 다른 상대 링크(저장소 파일)는 GitHub 원문으로
        text = re.sub(r"\]\((?!https?://|#|훈민정발-|중간표기)([^)]+)\)", rf"]({REPO}/blob/main/_doc_arch/\1)", text)
    return text


def build(out, release_zip_url=None):
    out = Path(out).resolve()
    build_site.build(out, need_zip=False)
    if release_zip_url:
        p = out / "index.html"
        s = p.read_text(encoding="utf-8")
        s = re.sub(r'href="fonts/(hmjb-fonts-[^"]+\.zip)"', lambda m: f'href="{release_zip_url}/{m.group(1)}"', s)
        p.write_text(s, encoding="utf-8")
    (out / "docs").mkdir(exist_ok=True)
    for p in sorted((ROOT / "docs").glob("*.md")):
        (out / "docs" / p.name).write_text(md_for_pages(p.read_text(encoding="utf-8"), "docs"), encoding="utf-8")
    # /docs/ 첫 화면 — jekyll-readme-index 가 Actions 빌드에서 듣지 않아 index.md 로 한 벌 더 (2026.12.14 실측 404)
    shutil.copyfile(out / "docs" / "README.md", out / "docs" / "index.md")
    (out / "spec").mkdir(exist_ok=True)
    for name in SPEC:
        src = ROOT / "_doc_arch" / name
        (out / "spec" / name).write_text(md_for_pages(src.read_text(encoding="utf-8"), "spec"), encoding="utf-8")
    (out / "_layouts").mkdir(exist_ok=True)
    (out / "_layouts" / "default.html").write_text(LAYOUT, encoding="utf-8")
    (out / "_config.yml").write_text(CONFIG, encoding="utf-8")
    # 변환기 index.html 은 자체 완결 페이지 — Jekyll 레이아웃을 씌우지 않음(front matter 없음 → 그대로 복사)
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    zip_url = f"{REPO}/releases/latest/download"
    o = build(sys.argv[1], release_zip_url=zip_url)
    print(f"{o}: {sum(1 for p in o.rglob('*') if p.is_file())}파일")
