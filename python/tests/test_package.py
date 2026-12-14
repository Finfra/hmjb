"""pip 패키지 hmjb 검증 (Issue28_1) — python3 -m unittest discover -s python/tests

* 동봉한 rules.json 이 규칙 정본(발음정의 v2 md)에서 파싱한 표와 같음 — 패키지가 정본에서 갈라지지 않음
* 1,000단어 ipa → hmjb 가 패키지 API 로 그대로 재현됨
* 명령줄 smoke
"""
import csv
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
ROOT = PKG.parent
sys.path.insert(0, str(PKG / "src"))

import hmjb  # noqa: E402
from hmjb import conv  # noqa: E402

TABLE_MD = ROOT / "_doc_arch" / "훈민정발-발음정의_v2.md"
WORDS = ROOT / "experiments" / "실험6_1000단어" / "words_1000.tsv"


def J(*cps):
    """코드포인트 → 문자열 — 조합형 자모를 소스에 글자로 두지 않음(정규화 사고 방지)"""
    return "".join(map(chr, cps))


FATHER = J(0x1157, 0x1161, 0x1115, 0x1165, 0x11D0)   # father
STRIKE = J(0x1109, 0x119E, 0x1110, 0x119E, 0x1119, 0x1161, 0xC78C)   # straɪk — 끝 글자는 완성형 U+C78C


class RulesSyncTest(unittest.TestCase):
    def test_동봉_rules_json_이_md_파싱_결과와_같음(self):
        self.assertEqual(conv.load_table(), conv.load_table(TABLE_MD))

    def test_rules_json_바이트가_생성기_출력과_같음(self):
        sys.path.insert(0, str(PKG))
        import build_rules
        self.assertEqual((PKG / "src" / "hmjb" / "rules.json").read_text(encoding="utf-8"), build_rules.render())


class ApiTest(unittest.TestCase):
    def test_from_ipa(self):
        self.assertEqual(hmjb.from_ipa("ˈfɑːðər"), FATHER)
        self.assertEqual(hmjb.from_ipa("straɪk"), STRIKE)
        self.assertEqual(hmjb.encode(hmjb.to_mid("ˈfɑːðər")), FATHER)

    def test_stress_length_옵션(self):
        st = J(0x1157, 0x1161, 0x302E, 0x1115, 0x1165, 0x11D0)
        ln = J(0x1157, 0x1161, 0x02D0, 0x1115, 0x1165, 0x11D0)
        self.assertEqual(hmjb.encode("ˈfɑː-ðər", stress=True), st)
        self.assertEqual(hmjb.from_ipa("ˈfɑːðər", stress=True), st)
        self.assertEqual(hmjb.from_ipa("ˈfɑːðər", length=True), ln)

    def test_decode_왕복(self):
        self.assertEqual(hmjb.decode(hmjb.from_ipa("ˈfɑːðər")), conv.canon(hmjb.to_mid("ˈfɑːðər")))

    def test_ConvError(self):
        with self.assertRaises(hmjb.ConvError):
            hmjb.from_ipa("ʔæt")

    def test_공백_여러_단어(self):
        self.assertEqual(hmjb.from_ipa("ˈfɑːðər ˈfɑːðər"), FATHER + " " + FATHER)


class Words1000Test(unittest.TestCase):
    def test_1000단어_패키지_출력이_표와_같음(self):
        with open(WORDS, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f, delimiter="\t"))
        self.assertGreaterEqual(len(rows), 1000)
        done = 0
        for r in rows:
            if r["status"] != "가능":
                continue
            self.assertEqual(hmjb.from_ipa(r["ipa"]), r["hmjb"], r["word"])
            done += 1
        self.assertGreater(done, 900)


class CliTest(unittest.TestCase):
    def run_cli(self, *args, stdin=None):
        return subprocess.run([sys.executable, "-m", "hmjb", *args], input=stdin, capture_output=True,
                              text=True, encoding="utf-8", env={"PYTHONPATH": str(PKG / "src"), "PATH": ""})

    def test_인자(self):
        r = self.run_cli("ˈfɑːðər")
        self.assertEqual((r.returncode, r.stdout), (0, FATHER + "\n"), r.stderr)

    def test_mid_와_show_mid(self):
        r = self.run_cli("--mid", "--show-mid", "ˈfɑː-ðər")
        self.assertEqual(r.stdout, "ˈfɑː-ðər\t" + FATHER + "\n", r.stderr)

    def test_표준입력(self):
        r = self.run_cli(stdin="ˈfɑːðər\n\nˈfɑːðər\n")
        self.assertEqual(r.stdout, FATHER + "\n" + FATHER + "\n", r.stderr)

    def test_오류는_종료코드_1(self):
        r = self.run_cli("ʔæt")
        self.assertEqual(r.returncode, 1)
        self.assertIn("hmjb:", r.stderr)


if __name__ == "__main__":
    unittest.main()
