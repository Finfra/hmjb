#!/usr/bin/env python3
"""자음 분리 검사·수정 도구 검증 (Issue11) — python3 -m unittest tools/test_jamo_fix.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jamo_fix as jf  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


class FixTest(unittest.TestCase):
    def test_완성형_뒤_옛_받침을_첫가끝으로(self):
        # 릐(U+B990) + ᇦ → ᄅ ᅴ ᇦ
        self.assertEqual(jf.fix("릐ᇦ"), "릐ᇦ")
        # 터(U+D130) + ᇐ → ᄐ ᅥ ᇐ
        self.assertEqual(jf.fix("터ᇐ"), "터ᇐ")

    def test_확장_받침도(self):
        # 이 + ퟲ(U+D7F2, 확장 B 받침)
        self.assertEqual(jf.fix("이ퟲ"), "이ퟲ")

    def test_정상_표기는_그대로(self):
        for s in ["릐ᇦ", "캩", "데이", "거〮", "모ᇐ"[:1]]:
            self.assertEqual(jf.fix(s), s)

    def test_받침이_이미_있는_음절은_고칠_수_없어_보고(self):
        # 닁(LVT) + ᇦ — 받침 두 개는 한 음절에 못 들어감
        s = "닁ᇦ"
        self.assertEqual(jf.fix(s), s)
        self.assertEqual(len(jf.find(s)), 1)
        self.assertFalse(jf.find(s)[0][2])

    def test_코드_안은_건드리지_않음(self):
        s = "예 `애ᇴ` 와\n```\n애ᇴ\n```\n애ᇴ"
        self.assertEqual(jf.fix(s), "예 `애ᇴ` 와\n```\n애ᇴ\n```\n애ᇴ")


class DocTest(unittest.TestCase):
    """규칙 문서에 자음 분리가 없음 — 편집기가 NFC 로 바꾸면 여기서 잡힘"""

    def test_문서에_자음_분리가_없다(self):
        bad = []
        for p in sorted((ROOT / "_doc_arch").rglob("*.md")):
            for line, tok, _ in jf.find(p.read_text(encoding="utf-8")):
                bad.append(f"{p.relative_to(ROOT)}:{line} {tok!r}")
        self.assertEqual(bad, [], "\n".join(bad[:20]))


if __name__ == "__main__":
    unittest.main()
