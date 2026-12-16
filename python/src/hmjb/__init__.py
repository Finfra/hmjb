"""훈민정발 — IPA(음절 표기)를 훈민정음 조합형 자모로 바꾸는 결정론 변환기

  import hmjb
  hmjb.from_ipa("ˈfɑːðər")   # 'ᅗᅡᄕᅥᇐ'
  hmjb.to_mid("ˈfɑːðər")     # 'ˈfɑː-ðər' (중간 표기)
  hmjb.encode("ˈfɑː-ðər")    # 중간 표기 → 자모열
  hmjb.decode(text)          # 자모열 → 음소 목록(검증용)

영어 단어를 IPA 로 찾는 일(사전)은 범위 밖이다 — 입력은 IPA(또는 중간 표기)다.
"""
from .conv import (  # noqa: F401
    ConvError,
    Table,
    canon,
    decode,
    encode,
    from_ipa,
    load_table,
    parse_mid,
    to_mid,
)

__version__ = "0.2.0"
__all__ = ["ConvError", "Table", "canon", "decode", "encode", "from_ipa", "load_table",
           "parse_mid", "to_mid", "__version__"]
