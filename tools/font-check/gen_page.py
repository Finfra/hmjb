#!/usr/bin/env python3
"""Issue21 — 브라우저 조합 실측 페이지 생성

실험 6 의 1,000단어(words_1000.tsv)를 임베드 스니펫(assets/fonts/hmjb.css)으로 그리는
render_1000.html 을 만든다. 단어마다 기대 폭(em)을 data 속성으로 넣고, 페이지 스크립트가
실제 폭을 재서 «조합 실패»(기대 폭과 다름)를 센다. hb-shape 판정(실험 4·6)의 브라우저판.

  기대 폭 = 글자 수 × 1em + 방점 수 × 0.5em   (hmjb Gothic·Myeongjo: UPM 1000, 한글 1000, 방점 500)
  글자 수 = 현대 음절 + 첫가끝 초성 개수 (run_exp4.blocks_of 와 같은 정의)

대조군(일부러 깨진 자모열)은 반드시 «실패» 로 잡혀야 한다 — 재는 장치가 살아 있다는 증거.
폭만으로는 «폭은 맞는데 자모가 칸 밖에 그려지는» 위치 오류를 못 잡으므로(2026.12.13 hmjb Myeongjo 실측),
canvas measureText 의 잉크 경계가 칸(advance)을 0.1em 넘게 벗어나는지도 센다(잉크 넘침).

  python3 tools/font-check/gen_page.py
"""
import csv
import html
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "experiments" / "실험4_변환기"))
import hmjb_conv as hc  # noqa: E402

TSV = ROOT / "experiments" / "실험6_1000단어" / "words_1000.tsv"
OUT = HERE / "render_1000.html"

# 대조군 — 조합되지 않아 기대 폭과 달라야 하는 자모열
CONTROLS = [
    ("V+T (초성 없음)", "ᅡᆫ"),    # ᅡᆫ
    ("T 단독 (초성·중성 없음)", "ᆫ"),  # ᆫ
]
# 주의: 폭으로 잡는 판정이라 «한 칸 안에서 겹쳐 그려진» 오류(ex) L+V+V 의 두 번째 중성이 폭 0 으로 겹침)는
#       잡지 못한다 — hb-shape 판정(실험 4·6)과 같은 한계. 그런 모양 오류는 캡처를 사람이 본다


def blocks_of(text):
    return sum(1 for c in text if 0xAC00 <= ord(c) <= 0xD7A3 or hc._is_L(c))


def em_of(text):
    return blocks_of(text) + 0.5 * text.count(hc.STRESS)


def main():
    with TSV.open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["status"] == "가능"]
    trs = []
    for r in rows:
        h = html.escape(r["hmjb"])
        e = em_of(r["hmjb"])
        trs.append(f'<tr><td>{r["rank"]}</td><td>{html.escape(r["word"])}</td>'
                   f'<td><span class="hmjb m" data-em="{e}">{h}</span></td>'
                   f'<td><span class="hmjb-serif m" data-em="{e}">{h}</span></td></tr>')
    for name, s in CONTROLS:
        e = em_of(s)
        trs.append(f'<tr class=ctl><td>대조</td><td>{html.escape(name)}</td>'
                   f'<td><span class="hmjb m" data-em="{e}" data-control=1>{s}</span></td>'
                   f'<td><span class="hmjb-serif m" data-em="{e}" data-control=1>{s}</span></td></tr>')
    OUT.write_text(f"""<!DOCTYPE html>
<html lang="ko"><meta charset="utf-8"><title>훈민정발 임베드 폰트 — 브라우저 조합 실측 (1,000단어)</title>
<link rel="stylesheet" href="../../assets/fonts/hmjb.css">
<style>
body {{ font: 14px/1.4 -apple-system, sans-serif; margin: 16px; }}
td {{ padding: 1px 10px; border-bottom: 1px solid #eee; }}
.m {{ font-size: 32px; white-space: pre; }}
.ctl {{ background: #fee; }}
#sum {{ font-weight: bold; }}
</style>
<h1>임베드 폰트 브라우저 조합 실측 — 1,000단어</h1>
<p>생성: tools/font-check/gen_page.py · 스니펫 assets/fonts/hmjb.css · 단어 실험 6 words_1000.tsv</p>
<p id="sum">측정 중…</p>
<table><tr><th>순위</th><th>단어</th><th>hmjb Gothic</th><th>hmjb Myeongjo</th></tr>
{chr(10).join(trs)}
</table>
<script>
(async () => {{
  await document.fonts.ready;
  await Promise.all([
    document.fonts.load('32px "hmjb Gothic"', '\\u112b\\u1175'),
    document.fonts.load('32px "hmjb Myeongjo"', '\\u112b\\u1175'),
  ]);
  const res = {{ fail: {{ gothic: [], myeongjo: [] }}, ink: {{ gothic: [], myeongjo: [] }}, ctlMissed: [], total: 0 }};
  const ctx = document.createElement('canvas').getContext('2d');
  for (const el of document.querySelectorAll('.m')) {{
    const cs = getComputedStyle(el);
    const fs = parseFloat(cs.fontSize);
    const got = el.getBoundingClientRect().width / fs;
    const exp = parseFloat(el.dataset.em);
    const bad = Math.abs(got - exp) > 0.02;
    const key = el.classList.contains('hmjb') ? 'gothic' : 'myeongjo';
    if (el.dataset.control) {{ if (!bad) res.ctlMissed.push([key, el.textContent]); continue; }}
    res.total++;
    if (bad) {{ res.fail[key].push([el.textContent, +got.toFixed(3), exp]); el.style.background = '#fcc'; }}
    // 잉크 판정 — 폭(advance)은 맞아도 자모가 칸 밖으로 그려지면(조합 위치 오류) 실패
    ctx.font = `${{fs}}px ${{cs.fontFamily}}`;
    const m = ctx.measureText(el.textContent);
    const over = Math.max(m.actualBoundingBoxRight - m.width, m.actualBoundingBoxLeft) / fs;
    if (over > 0.1) {{ res.ink[key].push([el.textContent, +over.toFixed(3)]); el.style.outline = '2px solid #e00'; }}
  }}
  res.fonts = [...document.fonts].map(f => ({{ family: f.family, status: f.status }}));
  res.check = {{
    gothic: document.fonts.check('32px "hmjb Gothic"', '\\u112b\\u1175'),
    myeongjo: document.fonts.check('32px "hmjb Myeongjo"', '\\u112b\\u1175'),
  }};
  res.family = {{
    gothic: getComputedStyle(document.querySelector('.hmjb')).fontFamily,
    myeongjo: getComputedStyle(document.querySelector('.hmjb-serif')).fontFamily,
  }};
  res.ua = navigator.userAgent;
  window.__hmjb = res;
  document.getElementById('sum').textContent =
    `측정 ${{res.total}} · 폭 실패 Gothic ${{res.fail.gothic.length}} · Myeongjo ${{res.fail.myeongjo.length}}` +
    ` · 잉크 넘침 Gothic ${{res.ink.gothic.length}} · Myeongjo ${{res.ink.myeongjo.length}} · 대조군 놓침 ${{res.ctlMissed.length}}`;
}})();
</script>
</html>
""", encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)} — {len(rows)}단어 + 대조군 {len(CONTROLS)}")


if __name__ == "__main__":
    main()
