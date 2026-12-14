"""명령줄 — hmjb [옵션] [IPA ...]  (인자가 없으면 표준입력을 한 줄씩 읽음)"""
import argparse
import sys

from . import __version__
from .conv import ConvError, encode, to_mid


def build_parser():
    p = argparse.ArgumentParser(
        prog="hmjb",
        description="훈민정발 변환기 — IPA(또는 중간 표기)를 훈민정음 조합형 자모로 바꿈",
    )
    p.add_argument("words", nargs="*", help="IPA 단어 (공백으로 구분한 여러 개 가능). 없으면 표준입력")
    p.add_argument("--mid", action="store_true", help="입력이 이미 중간 표기 (음절은 - 로 구분)")
    p.add_argument("--stress", action="store_true", help="주강세에 방점(〮) 표기")
    p.add_argument("--length", action="store_true", help="긴 모음에 장음 부호(ː) 표기")
    p.add_argument("--show-mid", action="store_true", help="결과 앞에 중간 표기를 함께 출력 (탭으로 구분)")
    p.add_argument("--version", action="version", version=f"hmjb {__version__}")
    return p


def convert_line(line, args):
    """한 줄(공백으로 구분한 여러 단어) → 출력 줄"""
    words = line.split()
    mids = words if args.mid else [to_mid(w) for w in words]
    out = encode(" ".join(mids), stress=args.stress, length=args.length)
    return f"{' '.join(mids)}\t{out}" if args.show_mid else out


def main(argv=None):
    args = build_parser().parse_args(argv)
    lines = [" ".join(args.words)] if args.words else (ln for ln in sys.stdin)
    status = 0
    for line in lines:
        if not line.strip():
            continue
        try:
            print(convert_line(line, args))
        except ConvError as e:
            print(f"hmjb: {line.strip()}: {e}", file=sys.stderr)
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
