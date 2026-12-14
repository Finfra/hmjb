---
title: 임베드 폰트 브라우저 실측 (Issue21)
description: assets/fonts/hmjb.css 로 붙인 웹폰트가 Chromium·Firefox·WebKit 에서 1,000단어를 조합하는지 헤드리스로 재는 도구
date: 2026.12.13
tags: [훈민정발, 폰트, 웹폰트, 검증]
---

# 1. 구성

| 파일                                 | 역할                                                                                                    |
| :----------------------------------- | :------------------------------------------------------------------------------------------------------ |
| [gen_page.py](gen_page.py)           | 실험 6 `words_1000.tsv` → [render_1000.html](render_1000.html) 생성 (단어마다 기대 폭 em 을 data 속성)  |
| [render_1000.html](render_1000.html) | 스니펫 `assets/fonts/hmjb.css` 로 Gothic·Myeongjo 두 벌을 그리고 폭·잉크를 재서 `window.__hmjb` 에 담음 |
| [latin_only.html](latin_only.html)   | 라틴만 있는 페이지 — `unicode-range` 로 웹폰트를 내려받지 않는지 확인                                   |
| [check.js](check.js)                 | 테스트 서버를 빈 포트로 띄우고 헤드리스 3종을 돌려 판정·캡처(`_doc_work/font-check/`)                   |

# 2. 판정

* **폭** — 기대 폭 = 글자 수 × 1em + 방점 × 0.5em(hmjb 폰트 UPM 1000·한글 1000·방점 500). 다르면 조합 실패(자모가 따로 그려짐). hb-shape 판정(실험 4·6)의 브라우저판
* **잉크** — canvas `measureText` 의 잉크 경계가 칸(advance)을 0.1em 넘게 벗어나면 실패. 폭은 맞는데 자모가 칸 밖에 그려지는 위치 오류를 잡으려고 더함
* **대조군** — 일부러 깨진 자모열(V+T·T 단독)은 반드시 폭 실패로 잡혀야 한다(재는 장치 확인)
* **폰트 적용** — `document.fonts` 의 두 FontFace 가 `loaded` · computed `font-family`
* 한계: 한 칸 안에서 겹쳐 그려진 오류(ex) L+V+V)는 폭·잉크 모두 못 잡는다 — 캡처를 사람이 본다

# 3. 실행

repo 에 playwright 의존성을 두지 않는다. 설치된 브라우저 판(revision)과 맞는 playwright 를 브라우저별로 가리킨다.

```bash
HMJB_PW_CHROMIUM=<playwright 설치 경로> \
HMJB_PW_FIREFOX=<playwright 설치 경로> \
HMJB_PW_WEBKIT=<playwright 설치 경로> \
node tools/font-check/check.js        # 종료 코드 0 = 전부 통과
```

# 4. 결과 (2026.12.13)

| 브라우저 | Gothic               | Myeongjo                                     | 라틴 전용 미다운로드 |
| :------- | :------------------- | :------------------------------------------- | :------------------- |
| Chromium | 통과 (폭 0 · 잉크 0) | 통과 (폭 0 · 잉크 0) — 첫 실행 잉크 넘침 267 | O                    |
| Firefox  | 통과                 | 통과 — 첫 실행 267                           | O                    |
| WebKit   | 통과                 | 통과 — 첫 실행 267                           | O                    |

* (첫 실행) Myeongjo 는 첫가끝 묶음의 자모가 옆으로 흩어짐 — hb-view 에서도 같아 폰트 결함. 원인 fontGen CFF→glyf 변환의 lsb 0 → fontGen 수정본 deploy 뒤 재실행: **3종 모두 Myeongjo 폭 0·잉크 넘침 0** (Issue25)
