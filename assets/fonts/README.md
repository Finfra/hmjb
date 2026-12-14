# hmjb 글꼴 — hmjb Gothic · hmjb Myeongjo

훈민정발(옛 자모 첫가끝 조합)을 화면에 바르게 그리는 고정폭 웹폰트. 라이선스 SIL OFL 1.1(각 폴더 `OFL.txt`) · 제작 이력 `FONTLOG.txt`.

> 폰트 전체(5종 패밀리·설치·견본·글자 범위·원천)는 **[fonts/README.md](../../fonts/README.md)**. 이 폴더는 웹에서 쓰는 Gothic·Myeongjo 의 woff2 와 `hmjb.css` 만 둔다.

## 웹 페이지에 붙이기

```html
<link rel="stylesheet" href="hmjb.css">
<span class="hmjb">ᄫᅵᅍᅥᆫ</span>   <!-- 명조는 class="hmjb-serif" -->
```

* `unicode-range` 로 한글·옛 자모가 있을 때만 내려받음 — [example.html](example.html)
* 설치용 TTF 는 [GitHub Release](https://github.com/Finfra/hmjb/releases/latest) 의 `hmjb-fonts-<버전>.zip` (설치 안내 포함)
