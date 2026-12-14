#!/usr/bin/env python3
"""웹 변환기 단어 사전 생성 — web/words.json (Issue20 · 2026.12.14 전체 사전으로 확대)

  python3 tools/build_web.py

* 내용: {영어 단어: [IPA, 외래어 표기]} — 페이지가 IPA 를 js/hmjb.js 로 변환함(훈민정발 값은 저장하지 않음 — 규칙이 바뀌어도 다시 만들 필요 없음)
* 원천: data/영한사전All.csv(33,591행 — 발음기호·외래어 칸) · 없으면 experiments/실험6_1000단어/words_1000.tsv(외래어 없음)
* 같은 단어가 여러 행이면 첫 행 · 변환기가 받지 못하는 IPA 는 빼고 개수를 알림
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DICT = ROOT / "data" / "영한사전All.csv"
TSV = ROOT / "experiments" / "실험6_1000단어" / "words_1000.tsv"
OUT = ROOT / "web" / "words.json"
sys.path.insert(0, str(ROOT / "python" / "src"))
import hmjb  # noqa: E402


def rows():
    if DICT.exists():
        with DICT.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                yield r["단어"], r["발음기호"].strip().strip("/"), r["외래어"]
    else:
        with TSV.open(encoding="utf-8") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                yield r["word"], r["ipa"], ""


def words():
    out, skipped = {}, 0
    for w, ipa, loan in rows():
        if w in out:
            continue
        try:
            hmjb.from_ipa(ipa)
        except hmjb.ConvError:
            skipped += 1
            continue
        out[w] = [ipa, loan]
    return out, skipped


if __name__ == "__main__":
    d, skipped = words()
    OUT.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    src = DICT if DICT.exists() else TSV
    print(f"{OUT.relative_to(ROOT)}: {len(d)}단어 (원천 {src.relative_to(ROOT)} · 변환 불가로 뺀 것 {skipped})")
