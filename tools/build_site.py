#!/usr/bin/env python3
"""테스트 페이지 배포 묶음 — dist/site/ (Issue29 · finfra.kr/hmjb 게시는 finfra.kr 사이트 저장소 담당)

  python3 tools/build_site.py [출력폴더]      # 기본 dist/site (git 무시)

묶음 구조 (finfra.kr/hmjb/ 아래에 그대로 올리면 됨 — 경로는 전부 상대):
  index.html · app.js · words.json      ← web/
  js/hmjb.js · js/rules.json            ← js/ (변환기)
  fonts/hmjb.css · fonts/example.html · fonts/hmjbGothic/* · fonts/hmjbMyeongjo/*   ← assets/fonts/ (README 제외)
  fonts/hmjb-fonts-<버전>.zip          ← dist/fonts/ (tools/build_font_release.py — 글꼴 내려받기)
  MANIFEST.txt                          ← 파일별 sha256 · 원본 커밋

검증: HMJB_WEB_PAGE=/dist/site/index.html node tools/web-check/check.cjs (3종 브라우저 1,000단어 대조)
"""
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (원본, 묶음 안 경로)
FILES = [
    ("web/index.html", "index.html"), ("web/app.js", "app.js"), ("web/words.json", "words.json"),
    ("js/hmjb.js", "js/hmjb.js"), ("js/rules.json", "js/rules.json"),
    ("assets/fonts/hmjb.css", "fonts/hmjb.css"), ("assets/fonts/example.html", "fonts/example.html"),
]
FONT_DIRS = ["hmjbGothic", "hmjbMyeongjo"]
# 묶음 구조에 맞게 고칠 상대 경로 (파일, 바꿀 것, 바꿀 값)
REWRITE = [
    ("index.html", 'href="../assets/fonts/hmjb.css"', 'href="fonts/hmjb.css"'),
    ("app.js", "from '../js/hmjb.js'", "from './js/hmjb.js'"),
    ("index.html", 'href="../assets/fonts/hmjbGothic/OFL.txt"', 'href="fonts/hmjbGothic/OFL.txt"'),
    ("index.html", 'href="../assets/fonts/example.html"', 'href="fonts/example.html"'),
    ("index.html", 'href="../dist/fonts/', 'href="fonts/'),
]


def build(out, need_zip=True):
    """need_zip=False 면 글꼴 zip 이 없어도 진행(GitHub Pages 는 Release 링크를 씀 — build_pages.py)"""
    if out.exists():
        shutil.rmtree(out)
    pairs = list(FILES)
    for d in FONT_DIRS:
        for f in sorted((ROOT / "assets" / "fonts" / d).iterdir()):
            pairs.append((f"assets/fonts/{d}/{f.name}", f"fonts/{d}/{f.name}"))
    for src, dst in pairs:
        (out / dst).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / src, out / dst)
    # 페이지가 가리키는 글꼴 묶음(Issue30 — tools/build_font_release.py 산출물)
    for z in re.findall(r'href="\.\./dist/fonts/([^"]+\.zip)"', (ROOT / "web" / "index.html").read_text(encoding="utf-8")):
        if not (ROOT / "dist" / "fonts" / z).exists():
            if not need_zip:
                continue
            raise SystemExit(f"dist/fonts/{z} 없음 — python3 tools/build_font_release.py 먼저")
        shutil.copyfile(ROOT / "dist" / "fonts" / z, out / "fonts" / z)
    for name, a, b in REWRITE:
        p = out / name
        s = p.read_text(encoding="utf-8")
        if s.count(a) != 1:
            raise SystemExit(f"{name}: «{a}» 가 정확히 1번 있어야 함 — web/ 구조가 바뀌었으면 REWRITE 를 고칠 것")
        p.write_text(s.replace(a, b), encoding="utf-8")
    head = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    lines = [f"# 훈민정발 테스트 페이지 묶음 — 원본 커밋 {head} (tools/build_site.py)"]
    for p in sorted(x for x in out.rglob("*") if x.is_file()):
        lines.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(out)}")
    (out / "MANIFEST.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(lines) - 1


if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "dist" / "site"
    n = build(out)
    size = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    print(f"{out}: {n}파일 · {size / 1e6:.2f}MB")
