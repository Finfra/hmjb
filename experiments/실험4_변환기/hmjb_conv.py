#!/usr/bin/env python3
"""훈민정발 결정론 변환기 — 저장소 안 호환 껍데기 (실험 4 · Issue3 → Issue28_1)

변환 로직의 단일 소스는 python/src/hmjb/conv.py (pip 패키지 hmjb). 이 파일은 그것을 불러 쓰되
규칙표(TABLE)만 규칙 정본 _doc_arch/훈민정발-발음정의_v2.md 에서 직접 파싱해 기본 표로 지정한다 —
실험 스크립트·tools/·js 대조 테스트가 `import hmjb_conv as hc` 로 쓰던 이름은 모두 그대로다.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
TABLE_MD = ROOT / "_doc_arch" / "훈민정발-발음정의_v2.md"

sys.path.insert(0, str(ROOT / "python" / "src"))
from hmjb import conv as _conv  # noqa: E402

_conv.set_table(_conv.load_table(TABLE_MD))   # 패키지 기본(rules.json) 대신 md 에서 직접 — 정본 변경이 즉시 반영됨

# 공개·비공개(_rows 등) 이름을 모두 이 모듈로 옮김 — 함수는 conv 모듈 전역을 쓰므로 TABLE 도 같은 객체
globals().update({k: v for k, v in vars(_conv).items() if not k.startswith("__")})
globals()["TABLE_MD"] = TABLE_MD
globals()["ROOT"] = ROOT
