#!/usr/bin/env python3
"""폰트 배포 묶음 — dist/fonts/hmjb-fonts-<버전>.zip (Issue30 · 생성은 fontGen, 이 repo 는 배포 창구)

  python3 tools/build_font_release.py [--src <fontGen dist 폴더>]   # 기본 fontGen 산출물 폴더

* fontGen 산출물(TTF·woff2·OFL·FONTLOG)을 읽기만 함 — fontGen repo 는 고치지 않음
* 이 repo 에 동봉된 woff2(assets/fonts/)와 fontGen woff2 의 sha256 이 다르면 멈춤 — 웹 페이지와 내려받는 글꼴이 갈리지 않게
* 묶음: <패밀리>/{TTF, woff2, OFL.txt, FONTLOG.txt} · hmjb.css(임베드) · README.txt(설치 안내) · SHA256SUMS.txt
"""
import argparse
import hashlib
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAMILIES = ["hmjbGothic", "hmjbMyeongjo"]
OUT = ROOT / "dist" / "fonts"

README = """훈민정발 글꼴 (hmjb Gothic · hmjb Myeongjo) — 버전 {ver}

훈민정발(영어 발음을 훈민정음 옛 자모로 적는 표기)을 화면에 바르게 보이기 위한 고정폭 글꼴.
옛 한글 첫가끝 조합(초성·중성·종성 자모를 한 칸에 겹쳐 그림)을 지원함.

설치 (TTF)
  * macOS   : .ttf 파일을 두 번 눌러 Font Book 에서 Install Font
  * Windows : .ttf 파일을 오른쪽 클릭 → 설치 (또는 모든 사용자용으로 설치)
  * 설치 뒤 문서·채팅·메모 앱에서 글꼴을 hmjb Gothic(또는 hmjb Myeongjo)으로 고르면 훈민정발이 한 글자로 보임
  * Office(Word·PowerPoint)에서의 옛 한글 조합 표시는 앱·판마다 다를 수 있음 (검증 필요)

웹 페이지에 붙이기 (woff2)
  * hmjb.css 와 두 폴더를 같은 위치에 올리고 <link rel="stylesheet" href="hmjb.css">
  * 훈민정발을 담은 요소에 class="hmjb" (명조는 class="hmjb-serif")
  * unicode-range 를 지정해 두어 한글·옛 자모가 있는 페이지에서만 글꼴을 내려받음

라이선스
  * SIL Open Font License 1.1 — 각 폴더의 OFL.txt
  * 원천: hmjb Gothic — Sarasa Mono K 계열 · hmjb Myeongjo — Source Han Serif KR·Sarasa Mono Slab K (자세한 내용은 FONTLOG.txt)

무결성: SHA256SUMS.txt
"""


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def version(fontlog):
    m = re.search(r"Version\s+([0-9.]+)", Path(fontlog).read_text(encoding="utf-8"))
    if not m:
        raise SystemExit(f"{fontlog}: Version 표기 없음")
    return m.group(1)


def build(src):
    files, sums = {}, []
    vers = set()
    for fam in FAMILIES:
        d = src / fam
        woff = d / f"{fam}-Regular.woff2"
        mine = ROOT / "assets" / "fonts" / fam / woff.name
        if sha(woff) != sha(mine):
            raise SystemExit(f"{woff.name}: fontGen 산출물과 이 repo 동봉본이 다름 — 동봉본을 먼저 갱신할 것(assets/fonts/README.md «갱신»)")
        vers.add(version(d / "FONTLOG.txt"))
        for name in [f"{fam}-Regular.ttf", woff.name, "OFL.txt", "FONTLOG.txt"]:
            files[f"{fam}/{name}"] = (d / name).read_bytes()
    if len(vers) != 1:
        raise SystemExit(f"패밀리 버전이 다름: {vers}")
    ver = vers.pop()
    files["hmjb.css"] = (ROOT / "assets" / "fonts" / "hmjb.css").read_bytes()
    files["README.txt"] = README.format(ver=ver).encode("utf-8")
    for name in sorted(files):
        sums.append(f"{hashlib.sha256(files[name]).hexdigest()}  {name}")
    files["SHA256SUMS.txt"] = ("\n".join(sums) + "\n").encode("utf-8")

    OUT.mkdir(parents=True, exist_ok=True)
    zpath = OUT / f"hmjb-fonts-{ver}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(f"hmjb-fonts-{ver}/{name}", date_time=(2026, 1, 1, 0, 0, 0))   # 재현 가능한 묶음
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, files[name])
    (OUT / f"hmjb-fonts-{ver}.zip.sha256").write_text(f"{sha(zpath)}  {zpath.name}\n", encoding="utf-8")
    return zpath, ver


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", type=Path, default=Path.home() / "_git" / "__all" / "fontGen" / "dist")
    a = ap.parse_args()
    z, v = build(a.src)
    print(f"{z.relative_to(ROOT)}: 버전 {v} · {z.stat().st_size / 1e6:.1f}MB · sha256 {sha(z)[:16]}…")
