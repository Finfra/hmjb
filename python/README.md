# hmjb — 훈민정발 변환기

영어 발음(IPA)을 훈민정음 조합형 자모로 바꾸는 결정론 변환기. 표준 라이브러리만 쓰며 Python 3.9 이상에서 동작한다.

* 입력은 **IPA**(또는 음절을 `-` 로 나눈 **중간 표기**) — 같은 입력은 항상 같은 출력
* 영어 **단어**를 IPA 로 찾는 일(발음 사전)은 이 패키지의 범위 밖이다 — 사전에서 IPA 를 얻어 넣는다
* 규칙 정본: [발음정의 v2](https://github.com/Finfra/hmjb/blob/main/_doc_arch/훈민정발-발음정의_v2.md) · 동봉한 `rules.json` 은 그 표를 그대로 옮긴 것
* 웹 변환기·문서: https://finfra.github.io/hmjb/ · 저장소: https://github.com/Finfra/hmjb · 화면에 옛 자모를 한 글자로 보려면 [hmjb 글꼴](https://github.com/Finfra/hmjb/releases/latest) 이 필요하다

## 설치

```sh
pip install hmjb          # PyPI — https://pypi.org/project/hmjb/
pip install ./python      # 저장소에서 로컬 설치
```

## 명령줄

```sh
$ hmjb ˈfɑːðər
ᅗᅡᄕᅥᇐ
$ hmjb --show-mid ˈfɑːðər
ˈfɑː-ðər	ᅗᅡᄕᅥᇐ
$ hmjb --mid ˈfɑː-ðər          # 중간 표기를 바로 입력
$ hmjb --stress ˈfɑːðər        # 주강세에 방점(〮)
$ echo "straɪk" | hmjb         # 인자가 없으면 표준입력을 한 줄씩
```

옵션: `--mid` 입력이 중간 표기 · `--stress` 방점 · `--length` 장음 부호 · `--show-mid` 중간 표기 병기. 규칙이 답하지 못하는 입력은 메시지와 함께 종료 코드 1.

## 파이썬 API

```python
import hmjb

hmjb.from_ipa("straɪk")             # IPA → 훈민정발
hmjb.to_mid("ˈfɑːðər")              # 'ˈfɑː-ðər' (최대 초성으로 음절 나눔)
hmjb.encode("ˈfɑː-ðər", stress=True)  # 중간 표기 → 자모열
hmjb.decode(hmjb.from_ipa("straɪk"))  # 자모열 → 음소 목록(검증용)

try:
    hmjb.from_ipa("ʔæt")
except hmjb.ConvError as e:         # 규칙이 답하지 못하면 조용히 틀리지 않고 멈춤
    print(e)
```

출력은 **조합형 자모**(U+1100 계열)다 — 옛 자모가 든 글자는 NFC 로 정규화하면 깨지므로 그대로 저장·전달한다. 화면에는 훈민정발 웹폰트가 필요하다.

## 규칙표 갱신 (저장소 작업자용)

```sh
python3 python/build_rules.py          # 규칙표 md → rules.json 재생성
python3 -m unittest discover -s python/tests
```

## 라이선스

MIT
