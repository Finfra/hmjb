#!/usr/bin/env python3
"""자음 분리 검사·수정 (Issue11)

완성형 음절 바로 뒤에 옛 받침(첫가끝 종성)이 붙은 문자열 — ex) 릐(U+B990) + ᇦ — 은 한 글자로
조합되지 않고 «릐 + ᇦ» 로 갈라져 보인다. NFC 정규화가 첫가끝 «ᄅ ᅴ ᇦ» 의 앞 두 자모를 완성형으로
합쳐 버려서 생기며, 편집기·서식기가 문서를 다시 쓸 때 재발한다 (내부 작업 기록).

수정: 받침 없는 완성형(LV)을 첫가끝 초성·중성으로 풀어 뒤 받침과 한 글자가 되게 한다.
받침이 이미 있는 완성형(LVT) 뒤의 옛 받침은 한 음절에 못 들어가므로 고치지 않고 보고만 한다.
인라인 코드(`…`)와 코드 펜스 안은 일부러 쓴 예시일 수 있어 건드리지 않는다.

    python3 tools/jamo_fix.py --check FILE...   # 찾기만 (있으면 exit 1)
    python3 tools/jamo_fix.py FILE...           # 제자리 수정
"""
import re
import sys
from pathlib import Path

SBASE, LBASE, VBASE, TBASE = 0xAC00, 0x1100, 0x1161, 0x11A7
NV, NT = 21, 28
# 옛(현대 밖) 받침 — 현대 받침(U+11A8~11C2)은 NFC 가 완성형으로 합쳐 주므로 대상 아님
OLD_T = "[ᇃ-ᇿퟋ-ퟻ]"
PAT = re.compile(f"([가-힣])(?={OLD_T})")
CODE = re.compile(r"(```.*?```|~~~.*?~~~|`[^`\n]*`)", re.S)


def _split_lv(ch):
    """받침 없는 완성형이면 초성·중성 첫가끝, 받침이 있으면 None"""
    i = ord(ch) - SBASE
    if i % NT:
        return None
    return chr(LBASE + i // (NV * NT)) + chr(VBASE + (i % (NV * NT)) // NT)


def _parts(text):
    """(코드인가, 조각) — 코드 조각은 그대로 둠"""
    pos = 0
    for m in CODE.finditer(text):
        yield False, text[pos:m.start()]
        yield True, m.group(0)
        pos = m.end()
    yield False, text[pos:]


def find(text):
    """[(줄 번호, 토큰, 고칠 수 있나)] — 코드 밖만"""
    out, offset = [], 0
    for is_code, part in _parts(text):
        if not is_code:
            for m in PAT.finditer(part):
                line = text.count("\n", 0, offset + m.start()) + 1
                out.append((line, part[m.start():m.start() + 2], _split_lv(m.group(1)) is not None))
        offset += len(part)
    return out


def fix(text):
    return "".join(part if is_code else PAT.sub(lambda m: _split_lv(m.group(1)) or m.group(1), part)
                   for is_code, part in _parts(text))


def main(argv):
    check = "--check" in argv
    files = [a for a in argv if a != "--check"]
    if not files:
        print(__doc__)
        return 2
    found = 0
    for f in files:
        p = Path(f)
        t = p.read_text(encoding="utf-8")
        hits = find(t)
        for line, tok, ok in hits:
            print(f"{f}:{line}: {tok!r} {'' if ok else '(받침 겹침 — 수동 확인)'}")
        found += len(hits)
        if not check and hits:
            p.write_text(fix(t), encoding="utf-8")
    print(f"자음 분리 {found}건" + ("" if check else " — 수정함(받침 겹침 제외)"))
    return 1 if check and found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
