#!/usr/bin/env python3
"""Python 변환기 결과를 JSON 으로 내보냄 — JS 이식본(js/hmjb.js) 일치 검사의 기준 (Issue20)

  python3 tools/conv_dump.py rules            # 규칙표 → js/rules.json 내용(stdout)
  python3 tools/conv_dump.py cases < in.json  # [{"ipa": …} | {"mid": …}] → 변환 결과 목록

결과 항목: mid · hmjb · hmjb_st(방점 켬) · decode · error(ConvError 문구가 있으면 나머지는 없음)
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments" / "실험4_변환기"))
import hmjb_conv as h  # noqa: E402


def rules(t=h.TABLE):
    """규칙표 → JSON — JS 가 발음정의 v2 md 를 다시 파싱하지 않도록 Python 해석 결과를 그대로 넘김"""
    return {
        "source": "_doc_arch/훈민정발-발음정의_v2.md",
        "cons": t.cons,
        "vow": t.vow,
        "diph": {k: list(v) for k, v in t.diph.items()},
        "canon": t.canon,
        "glide": t.glide,
        "glide_rep": t.glide_rep,
        "long": sorted(t.long),  # 집합 — 순서 무관
        "lax_of": t.lax_of,
        "long_of_lax": t.long_of_lax,
        "r_schwa": sorted(t.r_schwa),   # Issue38 — r 끝소리 음절(어ᇐ) 모음 · 집합
    }


def case(item):
    try:
        mid = h.to_mid(item["ipa"]) if "ipa" in item else item["mid"]
        return {**item, "mid": mid, "hmjb": h.encode(mid), "hmjb_st": h.encode(mid, stress=True),
                "decode": h.decode(h.encode(mid))}
    except h.ConvError as e:
        return {**item, "error": str(e)}


def main(argv):
    if argv[1:] == ["rules"]:
        json.dump(rules(), sys.stdout, ensure_ascii=False, indent=1)
        sys.stdout.write("\n")
    elif argv[1:] == ["cases"]:
        json.dump([case(x) for x in json.load(sys.stdin)], sys.stdout, ensure_ascii=False)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv)
