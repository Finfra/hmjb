#!/usr/bin/env python3
"""실험 4 변환기 검증 (Issue1·2·3) — python3 -m unittest test_hmjb_conv"""
import unittest

import hmjb_conv as hc

T = hc.load_table()

# 영어 음소 전체 — 내부 원천자료 와 중간 표기 규칙 1절의 기호
ENGLISH_CONS = "p b t d k g f v θ ð s z ʃ ʒ ʧ ʤ h m n ŋ l r j w".split()
ENGLISH_VOW = "i iː ɪ e ɛ æ ɜ ɜː ə ʌ ɑ ɑː ɒ ɒː ɔ ɔː u uː ʊ".split()
ENGLISH_DIPH = "eɪ aɪ ɔɪ aʊ oʊ əʊ ɪə eə".split()  # ʊə 는 ʊ 를 ㅜ 로 합쳐 u-ə 두 음절과 같아져 뺌 (Issue7)


class TableTest(unittest.TestCase):
    """Issue2 검증 — 전부 배정 · 서로 겹치지 않음"""

    def test_모든_음소에_자모가_있다(self):
        for c in ENGLISH_CONS:
            self.assertIn(c, T.cons, c)
        for v in ENGLISH_VOW:
            self.assertIn(v, T.vow, v)
        for d in ENGLISH_DIPH:
            self.assertIn(d, T.diph, d)

    def test_자음_자모가_겹치지_않는다(self):
        for role in ("on", "co"):
            seen = {}
            for c, jm in T.cons.items():
                j = jm[role]
                if j is None:
                    continue
                self.assertNotIn(j, seen, f"{c} 와 {seen.get(j)} 가 {role} {j!r} 공유")
                seen[j] = c

    def test_모음_자모는_별칭끼리만_겹친다(self):
        # Issue14 — 예외는 «긴 모음 끝소리» 의 긴·짧은 짝(ㅣ i/ɪ · ㅜ u/ʊ)뿐. 끝소리 처리로 가름
        by_jamo = {}
        for v, j in T.vow.items():
            by_jamo.setdefault(j, set()).add(T.canon[v])
        for j, canons in by_jamo.items():
            if j in T.lax_of:
                self.assertEqual(canons, {T.long_of_lax[T.lax_of[j]], T.lax_of[j]}, j)
                continue
            self.assertEqual(len(canons), 1, f"{j!r} 를 {canons} 가 공유")

    def test_옛_합성_모음은_ힻ_만(self):
        # Issue7·8·14 — 현대 중성(U+1161~U+1175, ㅢ 제외) + ɜ ힻ 만. ᆂ·ᆍ·ퟄ·ᆕ·ힼ·ힹ·ힺ 는 쓰지 않음
        allowed = ({chr(c) for c in range(0x1161, 0x1176)} - {"\u1174"}) | {"\uD7BB"}
        for v, j in T.vow.items():
            self.assertIn(j, allowed, f"{v} → {j!r} U+{ord(j):04X}")
        self.assertEqual(T.vow["ʌ"], "\u1165")
        self.assertEqual(T.vow["ɪ"], "\u1175")
        self.assertEqual(T.vow["ɜ"], "\uD7BB")
        for d, pair in T.diph.items():
            for j in pair:
                self.assertIn(ord(j), range(0x1161, 0x1176), f"{d} → {j!r}")

    def test_합친_모음_묶음(self):
        # Issue7 — ɒ ㅗ · ɑ ㅏ 로 합침 / Issue14 — ʌ 는 ə 와 같은 ㅓ(강세 고려 안 함), ɜ 는 따로
        for v, same in [("ɒ", "ɔ"), ("ɑ", "a"), ("ʌ", "ə")]:
            self.assertEqual(T.canon[v], T.canon[same], v)
        self.assertNotEqual(T.canon["ɜ"], T.canon["ə"])
        # Issue14 — i/ɪ · u/ʊ 는 같은 자모지만 끝소리 처리로 가르므로 대표 기호는 따로
        self.assertNotEqual(T.canon["ɪ"], T.canon["i"])
        self.assertNotEqual(T.canon["ʊ"], T.canon["u"])

    def test_긴_모음_끝소리_표(self):
        self.assertEqual(T.long, {"i", "iː", "u", "uː"})
        self.assertEqual(T.lax_of, {"\u1175": "ɪ", "\u116e": "ʊ"})

    def test_r_끝소리_어_표(self):
        # Issue38 — 이 모음 뒤 첫 끝소리 r 은 «어ᇐ» 글자로 (Issue35·37 의 ᄙᆞ 음절 대체) · ɑ 무리는 빠져 받침
        self.assertEqual(T.r_schwa, set("e ɛ ɪ i iː ʊ u uː ɔ ɔː o ɒ ɒː".split()))

    def test_반모음_합성_중성은_현대_자모만(self):
        allowed = {chr(c) for c in range(0x1161, 0x1176)}
        for g in ("w", "j"):
            for v, j in T.glide[g].items():
                self.assertIn(j, allowed, f"{g}+{v} → U+{ord(j):04X}")
        self.assertEqual(T.glide["w"]["ɔ"], "\u116f")   # Issue15 — water 워터ᇐ (옛 ᅿ 폐기)
        self.assertEqual(T.glide["j"]["e"], "\u1168")   # yes 옛 (Issue17 — asis ᅌᅨᆺ 의 ᅌ 만 ᄋ 으로)

    def test_이중모음은_서로_다르다(self):
        pairs = list(T.diph.values())
        self.assertEqual(len(pairs), len(set(pairs)))

    def test_보조_자모는_음소_자모와_겹치지_않는다(self):
        used = {j for jm in T.cons.values() for j in jm.values() if j} | set(T.vow.values())
        self.assertNotIn(hc.ARAEA, used)
        self.assertNotIn(hc.FILLER, used)


class ToMidTest(unittest.TestCase):
    """Issue1 검증 — 중간표기.md 예시를 규칙대로 적음"""

    CASES = [
        ("ˈfɑðər", "ˈfɑ-ðər"),
        ("ˈmɔrnɪŋ", "ˈmɔr-nɪŋ"),
        ("ˌæftərˈnun", "ˌæf-tər-ˈnun"),
        ("ˈbʌtər", "ˈbʌ-tər"),
        ("kəmˈpjutər", "kəm-ˈpju-tər"),
        ("straɪk", "straɪk"),
        ("ˈɛkstrə", "ˈek-strə"),
        ("kriˈeɪt", "kri-ˈeɪt"),
    ]

    def test_예시(self):
        for ipa, mid in self.CASES:
            self.assertEqual(hc.to_mid(ipa), mid, ipa)

    def test_변이_기호를_통일한다(self):
        self.assertEqual(hc.to_mid("/ˈbʌɾɚ/".replace("ɾ", "t")), "ˈbʌ-tər")
        self.assertEqual(hc.to_mid("ɡɝl"), "gɜrl")
        self.assertEqual(hc.to_mid("ʧɹɪp"), "ʧrɪp")
        self.assertEqual(hc.to_mid("tʃɪp"), "ʧɪp")
        # Issue36 — GA square 를 /ɛər/ 로 적어도 er 로 통일 (air — Issue38 뒤 에어ᇐ) · RP 의 r 없는 eə 는 이중모음 그대로
        self.assertEqual(hc.to_mid("ɛər"), "er")
        self.assertEqual(hc.to_mid("ˈɛərˌkræft"), "ˈer-ˌkræft")
        self.assertEqual(hc.to_mid("ˈɛəriə"), "ˈe-ri-ə")
        self.assertEqual(hc.to_mid("eɚ"), "er")
        self.assertEqual(hc.to_mid("ˈbeəfeɪst"), "ˈbeə-feɪst")
        self.assertEqual(hc.encode(hc.to_mid("ɛər")), hc.encode("er"))

    def test_1음절은_강세를_적지_않는다(self):
        self.assertEqual(hc.to_mid("ˈkæt"), "kæt")

    def test_성절_자음은_ə_로_되돌린다(self):
        self.assertEqual(hc.to_mid("ˈbʌtn̩"), "ˈbʌ-tən")

    def test_음성_기호는_오류(self):
        with self.assertRaises(hc.ConvError):
            hc.to_mid("ˈbʌɾər")


class EncodeTest(unittest.TestCase):
    """Issue3 — 중간 표기 → 자모열"""

    # Issue12 — 기본 출력은 방점 없음 · w·j 는 뒤 모음과 합친 중성 (NFD 부분은 이스케이프로 적음)
    CASES = [
        ("ˈfɑ-ðər", "\u1157\u1161\u1115\u1165\u11d0"),
        ("kæt", "캩"),
        ("straɪk", "\u1109\u119e\u1110\u119e\u1119\u1161잌"),
        ("teksts", "텤\u1109\u119e\u1110\u119e\u1109\u119e"),
        ("ˈvɪ-ʒən", "\u112b\u1175\u114d\u1165\u11ab"),
        ("gə-ˈrɑʒ", "거\u1119\u1161\u114d\u119e"),
        ("ə-ˈbaʊt", "어바웉"),
        ("wɪn", "윈"),
        ("jes", "옛"),   # Issue17 — 합성 중성이 j 를 담으므로 초성 ᄋ
        ("kri-ˈeɪt", "\u110f\u119e\u1119\u1175에잍"),
        ("pʊt", "풑"),
        ("kʌp", "컾"),
        ("bɜrd", "\u1107\ud7bb\u11d0\u1103\u119e"),
        ("ˈæk-ʧu-əl", "앸추얼"),
        ("ˈwɔː-tər", "워\u1110\u1165\u11d0"),
        ("kwɪk", "큌"),
        ("weɪ", "웨이"),
        ("kəm-ˈpju-tər", "컴퓨\u1110\u1165\u11d0"),
        ("wʊd", "욷"),
        ("jʌŋ", "영"),
        ("jɪr", "\u114c\u1175\u110b\u1165\u11d0"),   # j+i·ɪ 만 ᅌ 유지 (ear 와 가름) · Issue38 ɪr 어ᇐ
        # Issue14 — 긴 모음(i·u) 뒤 끝소리는 자음+ᆞ 음절, 짧은 모음(ɪ·ʊ) 뒤는 받침
        ("ʃip", "\u113b\u1175\u1111\u119e"),
        ("ʃɪp", "\u113b\u1175\u11c1"),
        ("it", "이\u1110\u119e"),
        ("ɪt", "잍"),
        ("list", "리\u1109\u119e\u1110\u119e"),
        ("lɪst", "릿\u1110\u119e"),
        ("pul", "푸\u1105\u119e"),
        ("pʊl", "풀"),
        ("wik", "위\u110f\u119e"),
        ("jus", "유\u1109\u119e"),
        ("ˈsi-ti", "시티"),
        # Issue15 — w·j 합성 뒤에도 긴 모음 끝소리 (wick 윜 / week 위ᄏᆞ)
        ("wɪk", "윜"),
        ("wɪð", "\u110b\u1171\u11c6"),
        ("jʊr", "유\u110b\u1165\u11d0"),   # Issue38 — ʊr 도 어ᇐ (jur 와 같아짐)
        ("jur", "유\u110b\u1165\u11d0"),
        # Issue17 — 어중에서도 앞 자음 없는 j 합성은 ᄋ (lawyer 로여ᇐ)
        ("ˈlɔ-jər", "로\u110b\u1167\u11d0"),
        ("ju", "유"),
        # Issue38 — GA /er/(square) 의 r 끝소리는 ə 군소리 어 + 받침 ᇐ (air 에어ᇐ) · e 의 다른 끝소리는 그대로 받침
        ("er", "에\u110b\u1165\u11d0"),
        ("ker", "케\u110b\u1165\u11d0"),
        ("wer", "웨\u110b\u1165\u11d0"),
        ("erd", "에\u110b\u1165\u11d0\u1103\u119e"),
        ("ˈer-i-ə", "에\u110b\u1165\u11d0이어"),
        ("bed", "벧"),
        ("ˈve-ri", "\u112b\u1166\u1119\u1175"),
        # Issue38 — ɪr·ʊr·ɔr 도 어ᇐ · 긴 모음 ir·ur 도 같음 · ɑr 은 받침 ᇐ · ɜr·ər·이중모음 뒤 r 은 받침 그대로
        ("nɪr", "니\u110b\u1165\u11d0"),
        ("nir", "니\u110b\u1165\u11d0"),
        ("tʊr", "투\u110b\u1165\u11d0"),
        ("mɔr", "모\u110b\u1165\u11d0"),
        ("bɪrd", "비\u110b\u1165\u11d0\u1103\u119e"),
        ("kɑr", "\u110f\u1161\u11d0"),
        ("kɑrd", "\u110f\u1161\u11d0\u1103\u119e"),
        ("ˈmɔr-nɪŋ", "모\u110b\u1165\u11d0닝"),
        ("wɔr", "워\u110b\u1165\u11d0"),
        ("ˈfɑ-ðər", "\u1157\u1161\u1115\u1165\u11d0"),
        ("faɪr", "\u1157\u1161\u110b\u1175\u11d0"),
    ]

    def test_예시(self):
        for mid, out in self.CASES:
            self.assertEqual(hc.encode(mid), out, mid)

    def test_방점_장음_선택(self):
        # Issue12 — 방점·장음은 정밀표기에서 켤 때만
        F = "\u1157\u1161"
        self.assertEqual(hc.encode("ˈfɑː-ðər"), F + "\u1115\u1165\u11d0")
        self.assertEqual(hc.encode("ˈfɑː-ðər", stress=True), F + "\u302e\u1115\u1165\u11d0")
        self.assertEqual(hc.encode("ˈfɑː-ðər", length=True, stress=True), F + "\u302e\u02d0\u1115\u1165\u11d0")

    def test_표에_없는_기호는_오류(self):
        with self.assertRaises(hc.ConvError):
            hc.encode("ʔæt")

    def test_첫소리_ŋ_은_오류(self):
        with self.assertRaises(hc.ConvError):
            hc.encode("ŋæ")


class DocExampleTest(unittest.TestCase):
    """Issue9 — 발음정의 v2 «예제 단어» 표가 변환기 출력과 같음 (규칙이 바뀌면 표도 고쳐야 통과)"""

    def test_예제_단어_표(self):
        md = hc.TABLE_MD.read_text(encoding="utf-8")
        rows = hc._rows(md, "예제 단어")
        self.assertGreaterEqual(len(rows), 17)
        for c in rows:
            ipa, mid = c[1].strip("`"), c[2].strip("`")
            self.assertEqual(hc.to_mid(ipa), mid, c[0])
            self.assertEqual(hc.encode(mid), c[3], c[0])


class RoundTripTest(unittest.TestCase):
    """충돌 검증 — 출력을 되읽으면 음소열·주강세가 복원됨"""

    def test_왕복(self):
        for mid, _ in EncodeTest.CASES:
            self.assertEqual(hc.decode(hc.encode(mid)), hc.canon(mid), mid)
            self.assertEqual(hc.decode(hc.encode(mid, stress=True)), hc.canon(mid, stress=True), mid)

    def test_반모음_합성(self):
        # Issue12 — w·j 는 합친 중성에서 되읽힘. w+u 는 w 를 적지 않음(알려진 한계)
        self.assertEqual(hc.decode(hc.encode("kwɪk")), ["k", "w", "ɪ", "k"])   # Issue15
        self.assertEqual(hc.decode(hc.encode("jes")), ["j", "e", "s"])
        self.assertEqual(hc.decode(hc.encode("weɪ")), ["w", "eɪ"])
        self.assertEqual(hc.decode(hc.encode("wʊd")), ["ʊ", "d"])

    def test_j_초성(self):
        # Issue17 — 합성 중성이 생기면 초성 ᄋ, j+i·ɪ 만 ᅌ (year ≠ ear)
        self.assertNotIn("\u114c", hc.encode("jes") + hc.encode("ju") + hc.encode("ˈlɔ-jər"))
        self.assertEqual(hc.encode("jɪr")[0], "\u114c")
        self.assertNotEqual(hc.encode("jɪr"), hc.encode("ɪr"))
        self.assertEqual(hc.decode("옛"), ["j", "e", "s"])
        self.assertEqual(hc.decode("유"), ["j", "u"])

    def test_긴_모음_끝소리(self):
        # Issue14 — 받침이 있으면 짧은 모음, 없으면 긴 모음으로 되읽음
        self.assertEqual(hc.decode(hc.encode("it")), ["i", "t"])
        self.assertEqual(hc.decode(hc.encode("ɪt")), ["ɪ", "t"])
        self.assertEqual(hc.decode(hc.encode("pul")), ["p", "u", "l"])
        self.assertEqual(hc.decode(hc.encode("pʊl")), ["p", "ʊ", "l"])
        self.assertNotEqual(hc.encode("bit"), hc.encode("bɪt"))
        # Issue15 — w·j 합성 중성에도 같은 규칙
        self.assertEqual(hc.decode(hc.encode("wɪk")), ["w", "ɪ", "k"])
        self.assertEqual(hc.decode(hc.encode("wik")), ["w", "i", "k"])
        self.assertEqual(hc.decode(hc.encode("jʊr")), ["j", "u", "ə", "r"])   # Issue38 — ʊr 은 받침 없는 유 + 어ᇐ
        self.assertEqual(hc.decode(hc.encode("jur")), ["j", "u", "ə", "r"])

    def test_er_끝소리(self):
        # Issue38 — 어ᇐ 는 ə r 로 되읽히고 canon 도 r 앞에 ə 를 넣음 · 에어ᇐ 는 ɜr(ힻᇐ)·ɪr 와 겹치지 않음
        self.assertEqual(hc.decode(hc.encode("er")), ["e", "ə", "r"])
        self.assertEqual(hc.decode(hc.encode("wer")), ["w", "e", "ə", "r"])
        self.assertEqual(hc.decode(hc.encode("erd")), ["e", "ə", "r", "d"])
        for mid in ("er", "wer", "erd", "nɪr", "mɔr", "wɔr", "jɪr", "bɪrd"):
            self.assertEqual(hc.canon(mid), hc.decode(hc.encode(mid)), mid)
        self.assertNotEqual(hc.encode("er"), hc.encode("ɜr"))
        self.assertNotEqual(hc.encode("er"), hc.encode("eə"))   # RP 의 r 없는 square 에어 와 가름

    def test_r_끝소리_합류(self):
        # Issue37·38 — ɪr·ʊr 은 받침이 없어 긴 모음 ir·ur 과 같은 글자 (GA 에서 r 앞 긴·짧은 대립 없음)
        self.assertEqual(hc.encode("hɪr"), hc.encode("hir"))
        self.assertEqual(hc.canon("hɪr"), hc.canon("hir"))
        self.assertEqual(hc.encode("tʊr"), hc.encode("tur"))
        self.assertEqual(hc.decode(hc.encode("mɔr")), ["m", "ɔ", "ə", "r"])
        self.assertEqual(hc.decode(hc.encode("kɑrd")), ["k", "ɑ", "r", "d"])   # ɑr 은 받침
        # Issue38 — V+ər 두 음절과 V+r 은 같은 글자·같은 음소열 (seer/sear · gnawer/nor — GA 에서 거의 같은 발음)
        self.assertEqual(hc.encode("ˈsi-ər"), hc.encode("sɪr"))
        self.assertEqual(hc.canon("ˈsi-ər"), hc.canon("sɪr"))
        self.assertEqual(hc.canon("ˈnɔ-ər"), hc.canon("nɔr"))
        # ɪ 의 다른 끝소리는 받침 그대로 (ship 싶)
        self.assertNotEqual(hc.encode("ʃɪp"), hc.encode("ʃip"))

    def test_w_합성_ɔ_는_ə_와_같은_ᅯ(self):
        # Issue15 — 옛 ᅿ 폐기 · Issue38 — war 워어ᇐ / were 워ᇐ 로 글자도 되읽기도 갈림
        self.assertEqual(hc.encode("wɔn"), hc.encode("wən"))
        self.assertNotEqual(hc.encode("wɔr"), hc.encode("wɜr"))
        self.assertNotEqual(hc.canon("wɔr"), hc.canon("wɜr"))

    def test_알려진_한계_열린_음절(self):
        # Issue14 — 끝소리가 없으면 i/ɪ 를 못 가름 (city 시티)
        self.assertEqual(hc.encode("ˈsɪ-ti"), hc.encode("ˈsi-ti"))
        self.assertEqual(hc.canon("ˈsɪ-ti"), hc.canon("ˈsi-ti"))

    def test_알려진_한계_hiatus(self):
        # 이중모음과 같은 모음 연속은 같은 글자 — 발음정의 v2 «알려진 한계»
        self.assertEqual(hc.encode("de-i"), hc.encode("deɪ"))
        self.assertEqual(hc.encode("de-ɪ"), hc.encode("deɪ"))   # Issue14 — ɪ 도 ㅣ 라 같아짐
        self.assertEqual(hc.encode("di-ə"), hc.encode("dɪə"))
        # ɪə 는 i-ə 연속으로 되읽음 — GA 에는 ɪə 가 없고 i-ə(idea·area)가 흔함
        self.assertEqual(hc.decode(hc.encode("aɪ-ˈdi-ə")), hc.canon("aɪ-ˈdi-ə"))
        self.assertEqual(hc.canon("dɪə"), ["d", "i", "ə"])


if __name__ == "__main__":
    unittest.main()
