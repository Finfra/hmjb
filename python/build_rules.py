#!/usr/bin/env python3
"""규칙 정본(발음정의 v2 md) → python/src/hmjb/rules.json 재생성

  python3 python/build_rules.py          # 다시 씀
  python3 python/build_rules.py --check  # 동봉본이 md 와 같은지만 검사 (다르면 종료 코드 1)

규칙표(md)를 고치면 이 스크립트로 rules.json 을 갱신하고, js/rules.json 은 tools/conv_dump.py rules 로 따로 갱신한다.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE / "src"))
from hmjb import conv  # noqa: E402

TABLE_MD = ROOT / "_doc_arch" / "훈민정발-발음정의_v2.md"
OUT = HERE / "src" / "hmjb" / "rules.json"


def render():
    text = json.dumps(conv.rules_dict(conv.load_table(TABLE_MD)), ensure_ascii=False, indent=1)
    return text + "\n"


def main(argv):
    text = render()
    if argv[1:] == ["--check"]:
        same = OUT.read_text(encoding="utf-8") == text
        print("rules.json 은 규칙표와 같음" if same else "rules.json 이 규칙표와 다름 — build_rules.py 로 재생성")
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8")
    print(f"썼음: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
