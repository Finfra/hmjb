# hmjb — 훈민정발 변환기 (JavaScript)

영어 발음(IPA)을 훈민정음 조합형 자모로 바꾸는 결정론 변환기. 정본은 음절을 표기한 IPA(중간 표기)이고, 훈민정발은 그것을 한글로 그린 것.

* 의존성 없음 · ESM · 브라우저와 Node(18+) 공용
* Python 기준 구현(`hmjb_conv`)과 고빈도 1,000단어 출력이 전부 같음을 테스트로 확인
* 규칙은 발음정의 v2 표에서 생성한 `rules.json` — 손으로 옮기지 않음

## 설치

```sh
npm i hmjb   # 공개 예정
```

## 사용

```js
import { fromIpa, toMid, encode, decode } from 'hmjb';

fromIpa('ˈfɑːðər');                 // 'ᅗᅡᄕᅥᇐ'
toMid('straɪk');                    // 'straɪk'  (중간 표기 — 음절 구분 IPA)
encode('ˈve-ri');                   // 'ᄫᅦᄙᅵ'
encode('ˈve-ri', { stress: true }); // 'ᄫᅦ〮ᄙᅵ'  (방점 — 정밀표기)
decode('ᄻᅵᄑᆞ');                    // ['ʃ', 'i', 'p']  (되읽기 — 검증용)
```

| 영어  | IPA       | 훈민정발 |
| :---- | :-------- | :------- |
| sheep | `ʃiːp`    | ᄻᅵᄑᆞ   |
| ship  | `ʃɪp`     | ᄻᅵᇁ     |
| think | `θɪŋk`    | ᅛᅵᆼᄏᆞ   |
| strike| `straɪk`  | ᄉᆞᄐᆞᄙᅡ잌 |

* 규칙이 답하지 못하는 입력(표에 없는 기호·탄설음 `ɾ` 같은 음성 기호)은 `ConvError` 를 던짐 — 조용히 틀리지 않음
* 영어 단어 → IPA 는 이 패키지 밖(사전 필요)
* 화면에 옛 자모를 바르게 보이려면 hmjb 글꼴(hmjb Gothic·Myeongjo, SIL OFL 1.1)이 필요함

## 라이선스

MIT
