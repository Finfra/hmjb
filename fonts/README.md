# hmjb 글꼴 — 훈민정발을 화면에 바르게 그리는 옛한글 고정폭 글꼴

훈민정발(영어 발음을 훈민정음 옛 자모로 적는 표기)을 한 글자로 보이게 하는 글꼴 모음. 옛한글 첫가끝 조합(초성·중성·종성 자모를 한 칸에 겹쳐 그림)을 지원하고, 라틴 1칸·한글 2칸 **고정폭**이라 표 정렬이 유지된다. 모든 글리프는 SIL OFL 1.1 원천에서만 가져왔다.

> 글꼴 버전 0.100 · 라이선스 SIL OFL 1.1 · 설치용 TTF 와 웹용 woff2 는 **[GitHub Release](https://github.com/Finfra/hmjb/releases/latest)** 의 `hmjb-fonts-<버전>.zip` 한 파일로 내려받는다 (이 저장소에는 TTF 가 없다).

## 폰트

| 패밀리 | 쓰임 | 벌 | 웹폰트(woff2) | 글자 | 글리프 | 원천 |
| :-- | :-- | :-- | :-- | --: | --: | :-- |
| **hmjb Gothic** | 고딕 · 옛한글 고정폭 | Regular · Bold · Italic | [Regular](../assets/fonts/hmjbGothic/hmjbGothic-Regular.woff2) · [Bold](../assets/fonts/hmjbGothic/hmjbGothic-Bold.woff2) · [Italic](../assets/fonts/hmjbGothic/hmjbGothic-Italic.woff2) | 14,706 | 18,983 | Sarasa Mono K |
| **hmjb Myeongjo** | 명조 · 옛한글 고정폭 | Regular · Bold · Italic | [Regular](../assets/fonts/hmjbMyeongjo/hmjbMyeongjo-Regular.woff2) · [Bold](../assets/fonts/hmjbMyeongjo/hmjbMyeongjo-Bold.woff2) · [Italic](../assets/fonts/hmjbMyeongjo/hmjbMyeongjo-Italic.woff2) | 14,698 | 16,534 | Source Han Serif KR · Sarasa Mono Slab K |
| **hmjb Calli** | 붓글씨 · 설치용(시제품) | Regular | — (설치형 전용) | 2,549 | 5,582 | Nanum Brush Script |
| **hmjb Hangul Mono** | 현대 한글 11,172자 고정폭 | Regular | Release 묶음 안 | 11,318 | 11,556 | 원 설계(코드로 그림) |
| **hmjb Latin Mono** | ASCII 고정폭 | Regular | Release 묶음 안 | 95 | 96 | 원 설계(코드로 그림) |

* 글자 = 글꼴이 가진 코드포인트 수, 글리프 = 글리프 개수(조합용 변형 포함). 글꼴이 만든 경로·원천은 [PROVENANCE.md](PROVENANCE.md)
* hmjb Gothic·Myeongjo 가 훈민정발 표기용 본체다 — 옛 자모 첫가끝 조합 전부와 훈민정발 실제 표기 음절 307/308 이 한 글자로 조합된다(남은 1개는 원천 공통 한계)
* hmjb Myeongjo 의 Italic 한글·옛한글은 합성 기울임(원천 Source Han Serif 에 Italic 이 없음) — 라틴만 진짜 이탤릭. hmjb Gothic Italic 은 Sarasa Mono K Italic 원본
* hmjb Calli 는 붓글씨체 시제품 — 영한사전 글자만 담았고 웹폰트는 없다. hmjb Hangul Mono·Latin Mono 는 원천 글꼴 없이 획 골격을 코드로 설계했다

## 견본

GitHub 화면은 웹폰트를 못 붙여 옛 자모가 깨져 보인다. 렌더된 견본은 **[sample.html](sample.html)**(저장소를 내려받아 열기) 또는 [웹 변환기](https://finfra.github.io/hmjb/)에서 본다.

| 영어 | IPA | 훈민정발 |
| :-- | :-- | :-- |
| vision | /ˈvɪʒən/ | ᄫᅵᅍᅥᆫ |
| father | /ˈfɑːðər/ | ᅗᅡᄕᅥᇐ |
| sheep | /ʃiːp/ | ᄻᅵᄑᆞ |
| thin | /θɪn/ | ᅛᅵᆫ |
| strike | /straɪk/ | ᄉᆞᄐᆞᄙᅡ잌 |

## 설치

1. [Release](https://github.com/Finfra/hmjb/releases/latest) 에서 `hmjb-fonts-<버전>.zip` 을 내려받아 푼다 (`SHA256SUMS.txt` 로 무결성 확인)
2. 설치할 패밀리 폴더의 `.ttf` 를 설치한다
    * macOS: 파일을 두 번 눌러 Font Book 에서 Install Font (또는 `~/Library/Fonts` 에 복사)
    * Windows: 파일을 오른쪽 클릭 → 설치 (모든 사용자용은 «모든 사용자용으로 설치»)
    * Linux: `~/.local/share/fonts/` 에 복사 후 `fc-cache -f`
3. 문서·메모·채팅 앱에서 글꼴을 `hmjb Gothic`(또는 `hmjb Myeongjo`)으로 고르면 훈민정발이 한 글자로 보인다. 새로 설치한 글꼴은 앱을 다시 띄워야 목록에 나온다
* Office(Word·PowerPoint)의 옛 한글 조합 표시는 앱·판마다 다를 수 있음 (검증 필요)

## 웹에 붙이기

웹 페이지에는 설치 없이 woff2 를 임베드한다. Release 묶음 안의 `hmjb.css` 와 패밀리 폴더를 같은 위치에 올리고 한 줄을 건다 (저장소의 [assets/fonts/hmjb.css](../assets/fonts/hmjb.css) 와 같은 파일).

```html
<link rel="stylesheet" href="hmjb.css">
<span class="hmjb">ᄫᅵᅍᅥᆫ</span>        <!-- 고딕 -->
<span class="hmjb-serif">ᄫᅵᅍᅥᆫ</span>  <!-- 명조 -->
```

* 공개된 임베드 주소 — `https://finfra.github.io/hmjb/fonts/hmjb.css` (GitHub Pages — `Access-Control-Allow-Origin: *` 라 다른 사이트에서 바로 불러도 된다, 2026.12.14 확인)
* `unicode-range` 로 한글·옛 자모·방점이 있을 때만 내려받는다 — 영어만 있는 페이지는 0바이트
* 굵기·기울임: `font-weight: 700` → Bold, `font-style: italic` → Italic 이 실제 벌로 그려진다(합성 아님). `<b><i>` 겹침은 전용 벌이 없어 Italic 에 합성 굵기가 얹힌다
* `local()` 은 쓰지 않는다 — 설치본과 판이 갈리면 화면이 달라진다
* hmjb.css 는 Gothic·Myeongjo 만 담는다(웹용). 나머지 패밀리의 woff2 는 Release 묶음 안에 있다

## 글자 범위

| 구간 | hmjb Gothic | hmjb Myeongjo | hmjb Calli | hmjb Hangul Mono | hmjb Latin Mono |
| :-- | --: | --: | --: | --: | --: |
| 기본 라틴 (ASCII) U+0020–007E | 95 | 95 | 95 | 95 | 95 |
| 첫가끝 자모 (초·중·종성) U+1100–11FF | 256 | 256 | 254 | 0 | 0 |
| 호환 자모 U+3131–318E | 94 | 94 | 93 | 51 | 0 |
| 방점 (성조 표지) U+302E–302F | 2 | 2 | 2 | 0 | 0 |
| 자모 확장 A (옛 초성) U+A960–A97F | 29 | 29 | 29 | 0 | 0 |
| 현대 한글 음절 U+AC00–D7A3 | 11,172 | 11,172 | 1,999 | 11,172 | 0 |
| 자모 확장 B (옛 중성·종성) U+D7B0–D7FF | 72 | 72 | 72 | 0 | 0 |
| **전체 코드포인트** | **14,706** | **14,698** | **2,549** | **11,318** | **95** |

* 첫가끝 자모는 초성(U+1100–115F)·중성(U+1160–11A7)·종성(U+11A8–11FF)이 모두 들어 있어 옛 한글 조합 1,608,528 가지가 전부 한 글자(2칸)로 합성된다 — Gothic·Myeongjo
* PUA(나눔 옛한글 방식)는 쓰지 않는다 — 훈민정발은 유니코드 첫가끝만 쓴다
* 현대 음절을 함께 넣는 이유: 한 단어 안의 현대 음절과 첫가끝 묶음이 같은 글꼴로 그려지게 하려는 것

## 라이선스

* 모든 패밀리 **SIL Open Font License 1.1** — 각 폴더의 `OFL.txt`(전문)·`FONTLOG.txt`(제작 이력)를 글꼴과 함께 배포한다. 이 저장소의 [fonts/](.) 에 폴더별 사본이 있다
* 원천의 예약 글꼴 이름(Reserved Font Name)은 패밀리명에 쓰지 않았다 — 원천이 있는 세 패밀리 모두 이름을 `hmjb …` 로 새로 붙였다

| 패밀리 | 원천 | 원천 라이선스 | 예약 이름(RFN) |
| :-- | :-- | :-- | :-- |
| hmjb Gothic | [Sarasa Mono K Regular 1.0.44](https://github.com/be5invis/Sarasa-Gothic/releases/tag/v1.0.44) | SIL Open Font License 1.1 | Source |
| hmjb Myeongjo | [Source Han Serif KR Regular 2.003R](https://github.com/adobe-fonts/source-han-serif/releases/tag/2.003R) | SIL Open Font License 1.1 | Source |
| hmjb Myeongjo | [Sarasa Mono Slab K Regular 1.0.44](https://github.com/be5invis/Sarasa-Gothic/releases/tag/v1.0.44) | SIL Open Font License 1.1 | Source |
| hmjb Calli | [Nanum Brush Script Regular 1.100](https://github.com/google/fonts/tree/main/ofl/nanumbrushscript) | SIL Open Font License 1.1 (google/fonts ofl/nanumbrushscript/OFL.txt) | Nanum, Naver Nanum, NanumGothic, Naver NanumGothic, NanumMyeongjo, Naver NanumMyeongjo, NanumBrush, Naver NanumBrush, NanumPen, Naver NanumPen |
| hmjb Hangul Mono | 원 설계 | OFL 1.1 (이 프로젝트) | — |
| hmjb Latin Mono | 원 설계 | OFL 1.1 (이 프로젝트) | — |

* hmjb Calli 의 원천 Nanum Brush Script 는 [google/fonts `ofl/nanumbrushscript`](https://github.com/google/fonts/tree/main/ofl/nanumbrushscript) 의 OFL 1.1 판이다 — [OFL.txt](https://github.com/google/fonts/blob/main/ofl/nanumbrushscript/OFL.txt) 에 저작권 «NHN Corporation» 과 예약 이름이 적혀 있고 [METADATA.pb](https://github.com/google/fonts/blob/main/ofl/nanumbrushscript/METADATA.pb) 가 `license: "OFL"`·디자이너 Sandoll Communication 으로 확인한다(2026.12.14 대조 — 내려받은 TTF 의 sha256 이 제작 기록과 일치). 예약 이름(`Nanum…`)은 Calli 의 패밀리명·파일명에 쓰지 않았다
* 이 저장소의 코드는 MIT, 문서는 CC BY 4.0 — 글꼴과 별개다 ([LICENSE](../LICENSE) · [LICENSE-docs.md](../LICENSE-docs.md))

## 갱신·재배포

* 글꼴 파일은 제작 도구가 만들어 이 저장소의 `assets/fonts/` 에 두고, 이 폴더의 문서와 Release 묶음은 거기서 기계적으로 만든다. 묶음은 같은 입력이면 같은 sha256 이 나온다(재현 가능)
* 글꼴을 고쳐 다시 배포할 때는 OFL 에 따라 원 저작권 줄을 유지하고 패밀리명에 원천의 예약 이름을 쓰지 않는다
