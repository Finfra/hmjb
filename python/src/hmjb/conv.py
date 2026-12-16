#!/usr/bin/env python3
"""훈민정발 결정론 변환기 (실험 4 · Issue3 → 패키지 Issue28_1)

  IPA ──to_mid──→ 중간 표기 ──encode──→ 조합형 자모열 ──decode──→ 음소열(검증용)

* 규칙 정본: _doc_arch/중간표기.md (to_mid) · _doc_arch/훈민정발-발음정의_v2.md (encode — 표)
* 이 파일이 변환 로직의 단일 소스다 — 실험 4 의 hmjb_conv.py 는 이 파일을 불러 쓰는 얇은 껍데기
* 규칙표: load_table(md 경로) 는 발음정의 v2 md 를 직접 파싱(저장소 안), load_table() 은 동봉한
  rules.json 을 읽음(패키지 기본). 두 표가 같은지는 python/tests/test_package.py 가 검사
* 표준 라이브러리만 사용
"""
import json
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

RULES_JSON = Path(__file__).with_name("rules.json")
RULES_SOURCE = "_doc_arch/훈민정발-발음정의_v2.md"

FILLER = "ᄋ"   # ᄋ 빈 초성
ARAEA = "ᆞ"    # ᆞ 자음군 모음 (결정 #3)
STRESS = "〮"   # 〮 방점 1점 (결정 #8 — 선택, 기본 끔 · Issue12)
LONG = "ː"     # ː 장음 (결정 #10, 선택)
PRIMARY, SECONDARY = "ˈ", "ˌ"


class ConvError(ValueError):
    """규칙이 답하지 못함 — 조용히 틀리지 않고 멈춤"""


# ------------------------------------------------------------------ 규칙표
@dataclass
class Table:
    cons: dict = field(default_factory=dict)   # ipa -> {"on": 초성|None, "co": 종성|None}
    vow: dict = field(default_factory=dict)    # ipa(별칭 포함) -> 중성
    diph: dict = field(default_factory=dict)   # ipa -> (중성, 뒤 음절 중성)
    canon: dict = field(default_factory=dict)  # 모음 별칭 -> 대표 기호
    glide: dict = field(default_factory=dict)  # "w"|"j" -> {모음 -> 합친 중성} (Issue12)
    glide_rep: dict = field(default_factory=dict)  # "w"|"j" -> {모음 -> 되읽을 대표 모음}
    long: set = field(default_factory=set)     # 끝소리를 자음+ᆞ 음절로 적는 긴 모음 (Issue14)
    lax_of: dict = field(default_factory=dict)       # 긴·짧은 짝이 나눠 쓰는 중성 -> 짧은 모음 대표 기호
    long_of_lax: dict = field(default_factory=dict)  # 짧은 모음 대표 기호 -> 긴 모음 대표 기호
    r_schwa: set = field(default_factory=set)        # 첫 끝소리 r 을 «어ᇐ» 글자로 적는 모음 (Issue38 — air 에어ᇐ)

    @property
    def symbols(self):
        """토큰화용 — 긴 기호 먼저"""
        return sorted(set(self.cons) | set(self.vow) | set(self.diph), key=len, reverse=True)


def _cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _code(cell):
    m = re.search(r"U\+([0-9A-F]{4,5})", cell)
    return chr(int(m.group(1), 16)) if m else None


def _rows(md, heading):
    """`# heading` 절의 표 본문 행 (구분선 제외)"""
    m = re.search(rf"^# {re.escape(heading)}\s*$(.*?)(?=^# )", md, re.S | re.M)
    if not m:
        raise ConvError(f"규칙표에 «{heading}» 절이 없음")
    rows = [l for l in m.group(1).splitlines() if l.startswith("|")]
    return [_cells(r) for r in rows[2:]]


def _subrows(md, heading, sub):
    """`# heading` 절 안 `## sub` 하위 절의 표 본문 행"""
    m = re.search(rf"^# {re.escape(heading)}\s*$(.*?)(?=^# )", md, re.S | re.M)
    if not m:
        raise ConvError(f"규칙표에 «{heading}» 절이 없음")
    s = re.search(rf"^## {re.escape(sub)}\s*$(.*?)(?=^## |\Z)", m.group(1), re.S | re.M)
    if not s:
        raise ConvError(f"규칙표 «{heading}» 에 «{sub}» 하위 절이 없음")
    rows = [l for l in s.group(1).splitlines() if l.startswith("|")]
    return [_cells(r) for r in rows[2:]]


def rules_dict(t):
    """Table → JSON 직렬화용 dict — rules.json 의 내용 (tools/conv_dump.py rules 와 같은 형식)"""
    return {
        "source": RULES_SOURCE,
        "cons": t.cons,
        "vow": t.vow,
        "diph": {k: list(v) for k, v in t.diph.items()},
        "canon": t.canon,
        "glide": t.glide,
        "glide_rep": t.glide_rep,
        "long": sorted(t.long),  # 집합 — 순서 무관
        "lax_of": t.lax_of,
        "long_of_lax": t.long_of_lax,
        "r_schwa": sorted(t.r_schwa),  # 집합 — 순서 무관 (Issue38)
    }


def table_from_rules(d):
    """rules_dict 결과(rules.json) → Table"""
    return Table(
        cons={k: dict(v) for k, v in d["cons"].items()},
        vow=dict(d["vow"]),
        diph={k: tuple(v) for k, v in d["diph"].items()},
        canon=dict(d["canon"]),
        glide={g: dict(m) for g, m in d["glide"].items()},
        glide_rep={g: dict(m) for g, m in d["glide_rep"].items()},
        long=set(d["long"]),
        lax_of=dict(d["lax_of"]),
        long_of_lax=dict(d["long_of_lax"]),
        r_schwa=set(d.get("r_schwa", [])),
    )


def load_table(path=None):
    """path 가 있으면 발음정의 v2 md 를 파싱, 없으면 동봉한 rules.json (패키지 기본)"""
    if path is None:
        return table_from_rules(json.loads(RULES_JSON.read_text(encoding="utf-8")))
    return _parse_md(path)


def _parse_md(path):
    md = Path(path).read_text(encoding="utf-8")
    t = Table()
    for c in _rows(md, "자음"):
        (sym,) = re.findall(r"`([^`]+)`", c[0])
        t.cons[sym] = {"on": _code(c[1]), "co": _code(c[2])}
    for c in _rows(md, "모음"):
        syms = re.findall(r"`([^`]+)`", c[0])
        for s in syms:
            t.vow[s] = _code(c[1])
            t.canon[s] = syms[0]
    for c in _rows(md, "이중모음"):
        (sym,) = re.findall(r"`([^`]+)`", c[0])
        t.diph[sym] = (_code(c[1]), _code(c[2]))
        t.canon[sym] = sym
    for c in _rows(md, "긴 모음 끝소리"):
        longs, laxes = re.findall(r"`([^`]+)`", c[0]), re.findall(r"`([^`]+)`", c[1])
        t.long |= set(longs)
        t.lax_of[_code(c[2])] = t.canon[laxes[0]]
        t.long_of_lax[t.canon[laxes[0]]] = t.canon[longs[0]]
    for c in _rows(md, "r 끝소리 음절"):
        t.r_schwa |= set(re.findall(r"`([^`]+)`", c[0]))
    for g in ("w", "j"):
        t.glide[g], t.glide_rep[g] = {}, {}
        for c in _subrows(md, "반모음 합성 중성", f"{g} 합성"):
            syms = re.findall(r"`([^`]+)`", c[0])
            for s in syms:
                t.glide[g][s] = _code(c[1])
                t.glide_rep[g][s] = t.canon[syms[0]]
    return t


TABLE = load_table()


def set_table(t):
    """기본 규칙표 교체 — 저장소 안 껍데기(hmjb_conv)가 md 에서 파싱한 표로 바꿀 때 씀"""
    global TABLE
    TABLE = t


def _tbl(t):
    return TABLE if t is None else t


# ------------------------------------------------------------------ IPA → 중간 표기
# 중간표기.md 규칙 1 — 변이 기호 통일 (순서 중요: 묶음 기호 먼저)
VARIANTS = [
    ("t͡ʃ", "ʧ"), ("d͡ʒ", "ʤ"), ("tʃ", "ʧ"), ("dʒ", "ʤ"), ("͡", ""),
    ("ɡ", "g"), ("ɹ", "r"), ("ɚ", "ər"), ("ɝ", "ɜr"), ("ɛ", "e"), ("eər", "er"), ("ɫ", "l"),   # eər — GA square /ɛər/ (Issue36)
    ("n̩", "ən"), ("l̩", "əl"), ("m̩", "əm"),
]
# 음소로 되돌리는 값을 기계가 정할 수 없는 음성 기호 — 사람이 음소로 적어야 함
PHONETIC = {"ɾ": "탄설음 — t·d 중 하나로 적어야 함", "ʔ": "성문 파열음 — t 로 적어야 함"}


def normalize(ipa):
    s = ipa.strip().strip("/[]").replace(".", "")
    for a, b in VARIANTS:
        s = s.replace(a, b)
    return s


def tokenize(s, t=None):
    """중간 표기·IPA 공통 — (종류, 기호) 목록. 종류 C 자음 · V 모음 · D 이중모음 · S 강세 · B 음절 구분"""
    t = _tbl(t)
    toks, i = [], 0
    syms = t.symbols
    while i < len(s):
        ch = s[i]
        if ch in (PRIMARY, SECONDARY):
            toks.append(("S", ch)); i += 1; continue
        if ch == "-":
            toks.append(("B", ch)); i += 1; continue
        if ch in PHONETIC:
            raise ConvError(f"음성 기호 {ch!r}: {PHONETIC[ch]}")
        for sym in syms:
            if s.startswith(sym, i):
                kind = "C" if sym in t.cons else "D" if sym in t.diph else "V"
                toks.append((kind, sym)); i += len(sym); break
        else:
            raise ConvError(f"표에 없는 기호 {ch!r} (U+{ord(ch):04X}) in {s!r}")
    return toks


def legal_onset(seq):
    """영어 단어 첫머리에 올 수 있는 자음 묶음 — 중간표기.md 규칙 3 (실험 1 과 같음)"""
    n = len(seq)
    if n == 0:
        return True
    if n == 1:
        return seq[0] != "ŋ"
    if n == 2:
        a, b = seq
        return ((a == "s" and b in "ptkmnflwj")
                or (a in "pbtdkgfvθʃh" and b == "r")
                or (a in "pbkgf" and b == "l")
                or (b == "j" and a != "j")
                or (a in "tdkgsθ" and b == "w"))
    if n == 3:
        return seq[0] == "s" and seq[1] in "ptk" and legal_onset(seq[1:])
    return False


def to_mid(ipa, t=None):
    """IPA 1단어 → 중간 표기 (최대 초성 · 강세는 음절 앞 · 1음절은 강세 생략)"""
    t = _tbl(t)
    toks = [x for x in tokenize(normalize(ipa), t) if x[0] != "B"]
    nuclei = [i for i, (k, _) in enumerate(toks) if k in "VD"]
    if not nuclei:
        raise ConvError(f"모음 없음: {ipa!r}")
    # 강세 — 표시 뒤에 오는 첫 모음의 것
    stress, pending = {}, None
    for i, (k, s) in enumerate(toks):
        if k == "S":
            pending = s
        elif k in "VD" and pending:
            stress[i], pending = pending, None
    cons_between = lambda a, b: [s for k, s in toks[a:b] if k == "C"]
    sylls = []
    for n, ni in enumerate(nuclei):
        sylls.append({"on": [], "nuc": toks[ni][1], "co": [], "st": stress.get(ni, "")})
    sylls[0]["on"] = cons_between(0, nuclei[0])
    sylls[-1]["co"] = cons_between(nuclei[-1] + 1, len(toks))
    for n in range(len(nuclei) - 1):
        mid = cons_between(nuclei[n] + 1, nuclei[n + 1])
        s = 0
        while not legal_onset(mid[s:]):
            s += 1
        sylls[n]["co"], sylls[n + 1]["on"] = mid[:s], mid[s:]
    if len(sylls) == 1:
        sylls[0]["st"] = ""
    return "-".join(x["st"] + "".join(x["on"]) + x["nuc"] + "".join(x["co"]) for x in sylls)


# ------------------------------------------------------------------ 중간 표기 → 자모열
def parse_mid(mid, t=None):
    """중간 표기 1단어 → 음절 목록 [{st, on, nuc, kind, co}]"""
    t = _tbl(t)
    sylls = []
    for part in normalize(mid).split("-"):
        toks = tokenize(part, t)
        st = ""
        if toks and toks[0][0] == "S":
            st = toks.pop(0)[1]
        vi = [i for i, (k, _) in enumerate(toks) if k in "VD"]
        if len(vi) != 1 or any(k == "S" for k, _ in toks):
            raise ConvError(f"음절 {part!r}: 모음이 정확히 1개여야 하고 강세는 음절 맨 앞")
        v = vi[0]
        sylls.append({"st": st, "on": [s for _, s in toks[:v]], "nuc": toks[v][1],
                      "kind": toks[v][0], "co": [s for _, s in toks[v + 1:]]})
    if len(sylls) == 1:
        sylls[0]["st"] = ""
    return sylls


MODERN = (range(0x1100, 0x1113), range(0x1161, 0x1176), range(0x11A8, 0x11C3))


def _block(s):
    """현대 자모만이면 완성형으로 합치고, 옛 자모가 들면 첫가끝 그대로 (발음정의 v2 «음절 조립» 6)"""
    if all(any(ord(c) in r for r in MODERN) for c in s):
        return unicodedata.normalize("NFC", s)
    return s


def _onset(c, t):
    j = t.cons[c]["on"]
    if j is None:
        raise ConvError(f"{c!r} 는 첫소리 자모가 없음")
    return j


def _head(nuc, table):
    """모음(이중모음이면 앞 요소) 중 table 에 있는 가장 긴 접두 기호"""
    for k in sorted(table, key=len, reverse=True):
        if nuc.startswith(k):
            return k
    return None


def _glide(sy, t):
    """마지막 초성이 w·j 면 (반모음, 합친 중성|None, 남은 초성) — 아니면 None (Issue12)"""
    if not sy["on"] or sy["on"][-1] not in t.glide:
        return None
    g = sy["on"][-1]
    k = _head(sy["nuc"], t.glide[g])
    if k is None and g == "j":
        return None                      # j+i·ɪ — j 를 자음 ᅌ 로 둠
    return g, (t.glide[g][k] if k else None), sy["on"][:-1]   # w+u·ʊ — w 를 적지 않음


def _r_schwa(sy, t):
    """단모음 음절의 첫 끝소리가 r 이고 «r 끝소리 음절» 모음이면 True (Issue38)"""
    return sy["kind"] == "V" and bool(sy["co"]) and sy["co"][0] == "r" and sy["nuc"] in t.r_schwa


def encode_syllable(sy, length=False, stress=False, t=None):
    t = _tbl(t)
    on, v1 = sy["on"], None
    gl = _glide(sy, t)
    if gl:
        g, v1, on = gl
    pre = [_onset(c, t) + ARAEA for c in on[:-1]]
    # 합성 중성이 w·j 를 담으므로 앞 자음이 없으면 빈 초성 ᄋ — j+i·ɪ 는 합성되지 않아 on 에 남은 j 가 ᅌ (Issue17)
    cho = _onset(on[-1], t) if on else FILLER
    if sy["kind"] == "D":
        d1, v2 = t.diph[sy["nuc"]]
        vblocks = [cho + (v1 or d1), FILLER + v2]
    else:
        vblocks = [cho + (v1 or t.vow[sy["nuc"]])]
    post = []
    if _r_schwa(sy, t):
        # r 끝소리 음절(Issue38) — ə 군소리 어 + 받침 ᇐ, 나머지 끝소리는 자음+ᆞ (air 에어ᇐ · beard 비어ᇐᄃᆞ)
        post = [FILLER + t.vow["ə"] + t.cons["r"]["co"]] + [_onset(c, t) + ARAEA for c in sy["co"][1:]]
    elif sy["co"] and sy["kind"] == "V" and sy["nuc"] in t.long:
        post = [_onset(c, t) + ARAEA for c in sy["co"]]   # 긴 모음 끝소리(Issue14) — 받침 없이
    elif sy["co"]:
        c0 = sy["co"][0]
        if t.cons[c0]["co"]:
            vblocks[-1] += t.cons[c0]["co"]
        else:
            post.append(_onset(c0, t) + ARAEA)
        post += [_onset(c, t) + ARAEA for c in sy["co"][1:]]
    marks = (STRESS if stress and sy["st"] == PRIMARY else "") + (LONG if length and sy["nuc"].endswith("ː") else "")
    out = [_block(b) for b in pre] + [_block(vblocks[0]) + marks] + [_block(b) for b in vblocks[1:] + post]
    return "".join(out)


def encode(mid, stress=False, length=False, t=None):
    """중간 표기(공백으로 단어 구분) → 조합형 자모열. 방점·장음은 정밀표기에서 켤 때만 (Issue12)"""
    t = _tbl(t)
    return " ".join("".join(encode_syllable(s, length, stress, t) for s in parse_mid(w, t)) for w in mid.split())


# ------------------------------------------------------------------ 되읽기 (충돌 검증)
def canon(mid, stress=False, t=None):
    """중간 표기 → 비교용 음소열 (모음 별칭 통일 · 길이 제외 · stress 면 주강세를 모음 바로 앞에)
    반모음 합성(Issue12)은 같은 글자가 되는 모음을 대표 모음으로 · w+u 는 w 를 뺌"""
    t = _tbl(t)
    out = []
    for sy in parse_mid(mid, t):
        on, nuc = sy["on"], t.canon[sy["nuc"]]
        # 받침으로 닫혔는가 — r 끝소리 음절(Issue38)은 모음 글자에 받침이 없어 긴 모음 쪽으로 읽힘
        rs = _r_schwa(sy, t)
        closed = bool(sy["co"]) and t.cons[sy["co"][0]]["co"] is not None and not rs
        if nuc in t.long_of_lax and not closed:
            nuc = t.long_of_lax[nuc]   # 받침이 없으면 짧은 모음을 가를 수 없음 (Issue14 «알려진 한계»)
        gl = _glide(sy, t)
        if gl:
            g, v1, rest = gl
            on = rest + ([g] if v1 else [])
            if v1 and sy["kind"] != "D":
                nuc = t.glide_rep[g][_head(sy["nuc"], t.glide[g])]
                lax = t.canon[sy["nuc"]]
                if closed and t.long_of_lax.get(lax) == nuc:
                    nuc = lax   # Issue15 — 합친 중성도 받침이 있으면 짧은 모음 (wick 윜)
        out += on
        if stress and sy["st"] == PRIMARY:
            out.append(PRIMARY)
        if sy["kind"] == "D" and t.diph[nuc][0] in t.lax_of:
            # Issue14 — ɪə 는 i-ə 연속과 같은 글자라 연속으로 읽음 («알려진 한계» hiatus)
            d1, v2 = t.diph[nuc]
            out += [t.long_of_lax[t.lax_of[d1]], next(t.canon[v] for v, j in t.vow.items() if j == v2)]
        else:
            out.append(nuc)
        if rs:
            out.append(t.canon["ə"])   # Issue38 — 어ᇐ 의 ə 군소리 (seer/sear 처럼 V-ər 과 같은 음소열)
        out += sy["co"]
    return out


def _is_L(c):
    o = ord(c)
    return 0x1100 <= o <= 0x115F or 0xA960 <= o <= 0xA97F


def _is_V(c):
    o = ord(c)
    return 0x1160 <= o <= 0x11A7 or 0xD7B0 <= o <= 0xD7C6


def _is_T(c):
    o = ord(c)
    return 0x11A8 <= o <= 0x11FF or 0xD7CB <= o <= 0xD7FB


def decode(text, t=None):
    """자모열 → 음소열 — 이중모음과 hiatus 는 이중모음으로 읽음(알려진 한계)"""
    t = _tbl(t)
    rev_on = {j["on"]: c for c, j in t.cons.items() if j["on"]}
    rev_co = {j["co"]: c for c, j in t.cons.items() if j["co"]}
    rev_v = {}
    for v, j in t.vow.items():
        rev_v.setdefault(j, t.canon[v])
    rev_d = {pair: d for d, pair in t.diph.items() if pair[0] not in t.lax_of}   # ɪə 는 연속으로 (Issue14)
    rev_g = {}   # 합친 중성 -> (반모음, 대표 모음, 기본 중성)
    for g, tab in t.glide.items():
        for v, j in tab.items():
            rep = t.glide_rep[g][v]
            rev_g.setdefault(j, (g, rep, t.vow[rep]))
    if set(rev_g) & set(rev_v):
        raise ConvError(f"합친 중성이 모음 자모와 겹침: {set(rev_g) & set(rev_v)}")
    j_on = t.cons["j"]["on"]

    s = unicodedata.normalize("NFD", text.replace(" ", "").replace(LONG, ""))
    blocks, i = [], 0
    while i < len(s):
        if not _is_L(s[i]) or i + 1 >= len(s) or not _is_V(s[i + 1]):
            raise ConvError(f"글자 조립 오류 at {i}: {s[i:i + 3]!r}")
        b = {"L": s[i], "V": s[i + 1], "T": None, "st": False}
        i += 2
        if i < len(s) and _is_T(s[i]):
            b["T"] = s[i]; i += 1
        if i < len(s) and s[i] == STRESS:
            b["st"] = True; i += 1
        blocks.append(b)

    out, prev = [], None
    for b in blocks:
        if b["V"] == ARAEA:
            out.append(rev_on[b["L"]])
            prev = None
            continue
        # Issue38 — r 끝소리 음절의 어ᇐ 는 이중모음(eə 에어)에 붙이지 않고 ə r 로 읽음 (air 에어ᇐ)
        r_syl = b["V"] == t.vow["ə"] and b["T"] == t.cons["r"]["co"]
        if (b["L"] == FILLER and prev and prev["T"] is None and b["V"] in rev_v and not r_syl
                and (prev["base"], b["V"]) in rev_d):
            out[-1] = rev_d[(prev["base"], b["V"])]
            prev = None   # 이중모음 뒤에 또 붙지 않음
        elif b["V"] in rev_g:
            g, rep, b["base"] = rev_g[b["V"]]
            # 초성 ᄋ(Issue17 이후)·ᅌ(이전 출력) 모두 j 를 따로 적지 않음 — 합친 중성이 j 를 담음
            if b["L"] != FILLER and not (g == "j" and b["L"] == j_on):
                out.append(rev_on[b["L"]])
            out.append(g)
            if b["st"]:
                out.append(PRIMARY)
            # Issue15 — 합친 중성도 긴·짧은 짝이면 받침이 있을 때 짧은 모음
            out.append(t.lax_of[b["base"]] if b["T"] and b["base"] in t.lax_of else rep)
            prev = b
        else:
            if b["L"] != FILLER:
                out.append(rev_on[b["L"]])
            if b["st"]:
                out.append(PRIMARY)
            # Issue14 — 긴·짧은 짝 중성은 받침이 있으면 짧은 모음
            out.append(t.lax_of[b["V"]] if b["T"] and b["V"] in t.lax_of else rev_v[b["V"]])
            b["base"] = b["V"]
            prev = b
        if b["T"]:
            out.append(rev_co[b["T"]])
    return out


# ------------------------------------------------------------------ 공개 편의 함수 (패키지 API)
def from_ipa(ipa, stress=False, length=False, t=None):
    """IPA(1단어 또는 공백으로 구분한 여러 단어) → 훈민정발 조합형 자모열 — to_mid + encode"""
    return encode(" ".join(to_mid(w, t) for w in ipa.split()), stress=stress, length=length, t=t)
