// 훈민정발 결정론 변환기 — JS 이식본 (Issue20)
//
//   IPA ──toMid──→ 중간 표기 ──encode──→ 조합형 자모열 ──decode──→ 음소열(검증용)
//
// * 기준 구현: python/src/hmjb/conv.py (pip hmjb) — 함수·분기를 1:1 로 옮겼고, 1,000단어 일치를 js/hmjb.test.js 가 매번 확인
// * 규칙: rules.json — 발음정의 v2 표를 Python 이 해석한 결과(tools/conv_dump.py rules). 표를 손으로 옮기지 않음
// * 의존성 없음 · ESM · 브라우저·Node 공용
import RULES from './rules.json' with { type: 'json' };

export const FILLER = 'ᄋ';   // ᄋ 빈 초성
export const ARAEA = 'ᆞ';    // ᆞ 자음군 모음
export const STRESS = '〮';   // 〮 방점 1점 (선택, 기본 끔)
export const LONG = 'ː';     // ː 장음 (선택)
const PRIMARY = 'ˈ', SECONDARY = 'ˌ';

/** 규칙이 답하지 못함 — 조용히 틀리지 않고 멈춤 */
export class ConvError extends Error {
  constructor(msg) { super(msg); this.name = 'ConvError'; }
}

// ------------------------------------------------------------------ 규칙표
function makeTable(r) {
  const t = {
    cons: r.cons, vow: r.vow, diph: r.diph, canon: r.canon, glide: r.glide, glideRep: r.glide_rep,
    long: new Set(r.long), laxOf: r.lax_of, longOfLax: r.long_of_lax,
    rSchwa: new Set(r.r_schwa ?? []),   // Issue38 — 첫 끝소리 r 을 «어ᇐ» 글자로 적는 모음 (air 에어ᇐ)
  };
  t.symbols = [...new Set([...Object.keys(t.cons), ...Object.keys(t.vow), ...Object.keys(t.diph)])]
    .sort((a, b) => b.length - a.length);   // 토큰화용 — 긴 기호 먼저
  return t;
}
export const TABLE = makeTable(RULES);
const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k);

// ------------------------------------------------------------------ IPA → 중간 표기
// 중간표기.md 규칙 1 — 변이 기호 통일 (순서 중요: 묶음 기호 먼저)
const VARIANTS = [
  ['t͡ʃ', 'ʧ'], ['d͡ʒ', 'ʤ'], ['tʃ', 'ʧ'], ['dʒ', 'ʤ'], ['͡', ''],
  ['ɡ', 'g'], ['ɹ', 'r'], ['ɚ', 'ər'], ['ɝ', 'ɜr'], ['ɛ', 'e'], ['eər', 'er'], ['ɫ', 'l'],   // eər — GA square /ɛər/ (Issue36)
  ['n̩', 'ən'], ['l̩', 'əl'], ['m̩', 'əm'],
];
// 음소로 되돌리는 값을 기계가 정할 수 없는 음성 기호 — 사람이 음소로 적어야 함
const PHONETIC = { 'ɾ': '탄설음 — t·d 중 하나로 적어야 함', 'ʔ': '성문 파열음 — t 로 적어야 함' };

export function normalize(ipa) {
  let s = ipa.trim().replace(/^[/[\]]+|[/[\]]+$/g, '').replaceAll('.', '');
  for (const [a, b] of VARIANTS) s = s.replaceAll(a, b);
  return s;
}

/** 중간 표기·IPA 공통 — [종류, 기호] 목록. C 자음 · V 모음 · D 이중모음 · S 강세 · B 음절 구분 */
export function tokenize(s, t = TABLE) {
  const toks = [];
  let i = 0;
  while (i < s.length) {
    const ch = s[i];
    if (ch === PRIMARY || ch === SECONDARY) { toks.push(['S', ch]); i += 1; continue; }
    if (ch === '-') { toks.push(['B', ch]); i += 1; continue; }
    if (has(PHONETIC, ch)) throw new ConvError(`음성 기호 '${ch}': ${PHONETIC[ch]}`);
    const sym = t.symbols.find((x) => s.startsWith(x, i));
    if (sym === undefined) {
      const cp = ch.codePointAt(0).toString(16).toUpperCase().padStart(4, '0');
      throw new ConvError(`표에 없는 기호 '${ch}' (U+${cp}) in '${s}'`);
    }
    toks.push([has(t.cons, sym) ? 'C' : has(t.diph, sym) ? 'D' : 'V', sym]);
    i += sym.length;
  }
  return toks;
}

/** 영어 단어 첫머리에 올 수 있는 자음 묶음 — 중간표기.md 규칙 3 */
export function legalOnset(seq) {
  const n = seq.length;
  if (n === 0) return true;
  if (n === 1) return seq[0] !== 'ŋ';
  if (n === 2) {
    const [a, b] = seq;
    return (a === 's' && 'ptkmnflwj'.includes(b))
      || ('pbtdkgfvθʃh'.includes(a) && b === 'r')
      || ('pbkgf'.includes(a) && b === 'l')
      || (b === 'j' && a !== 'j')
      || ('tdkgsθ'.includes(a) && b === 'w');
  }
  if (n === 3) return seq[0] === 's' && 'ptk'.includes(seq[1]) && legalOnset(seq.slice(1));
  return false;
}

/** IPA 1단어 → 중간 표기 (최대 초성 · 강세는 음절 앞 · 1음절은 강세 생략) */
export function toMid(ipa, t = TABLE) {
  const toks = tokenize(normalize(ipa), t).filter(([k]) => k !== 'B');
  const nuclei = toks.flatMap(([k], i) => ('VD'.includes(k) ? [i] : []));
  if (!nuclei.length) throw new ConvError(`모음 없음: '${ipa}'`);
  const stress = {};
  let pending = null;
  toks.forEach(([k, s], i) => {
    if (k === 'S') pending = s;
    else if ('VD'.includes(k) && pending) { stress[i] = pending; pending = null; }
  });
  const consBetween = (a, b) => toks.slice(a, b).filter(([k]) => k === 'C').map(([, s]) => s);
  const sylls = nuclei.map((ni) => ({ on: [], nuc: toks[ni][1], co: [], st: stress[ni] ?? '' }));
  sylls[0].on = consBetween(0, nuclei[0]);
  sylls.at(-1).co = consBetween(nuclei.at(-1) + 1, toks.length);
  for (let n = 0; n < nuclei.length - 1; n++) {
    const mid = consBetween(nuclei[n] + 1, nuclei[n + 1]);
    let s = 0;
    while (!legalOnset(mid.slice(s))) s += 1;
    sylls[n].co = mid.slice(0, s);
    sylls[n + 1].on = mid.slice(s);
  }
  if (sylls.length === 1) sylls[0].st = '';
  return sylls.map((x) => x.st + x.on.join('') + x.nuc + x.co.join('')).join('-');
}

// ------------------------------------------------------------------ 중간 표기 → 자모열
/** 중간 표기 1단어 → 음절 목록 [{st, on, nuc, kind, co}] */
export function parseMid(mid, t = TABLE) {
  const sylls = normalize(mid).split('-').map((part) => {
    const toks = tokenize(part, t);
    let st = '';
    if (toks.length && toks[0][0] === 'S') st = toks.shift()[1];
    const vi = toks.flatMap(([k], i) => ('VD'.includes(k) ? [i] : []));
    if (vi.length !== 1 || toks.some(([k]) => k === 'S')) {
      throw new ConvError(`음절 '${part}': 모음이 정확히 1개여야 하고 강세는 음절 맨 앞`);
    }
    const v = vi[0];
    return { st, on: toks.slice(0, v).map(([, s]) => s), nuc: toks[v][1], kind: toks[v][0], co: toks.slice(v + 1).map(([, s]) => s) };
  });
  if (sylls.length === 1) sylls[0].st = '';
  return sylls;
}

const MODERN = [[0x1100, 0x1113], [0x1161, 0x1176], [0x11a8, 0x11c3]];   // [시작, 끝) — Python range 와 같음

/** 현대 자모만이면 완성형으로 합치고, 옛 자모가 들면 첫가끝 그대로 (발음정의 v2 «음절 조립» 6) */
function block(s) {
  const modern = [...s].every((c) => MODERN.some(([a, b]) => c.codePointAt(0) >= a && c.codePointAt(0) < b));
  return modern ? s.normalize('NFC') : s;
}

function onset(c, t) {
  const j = t.cons[c].on;
  if (j === null) throw new ConvError(`'${c}' 는 첫소리 자모가 없음`);
  return j;
}

/** 모음(이중모음이면 앞 요소) 중 table 에 있는 가장 긴 접두 기호 */
function head(nuc, table) {
  return Object.keys(table).sort((a, b) => b.length - a.length).find((k) => nuc.startsWith(k)) ?? null;
}

/** 마지막 초성이 w·j 면 [반모음, 합친 중성|null, 남은 초성] — 아니면 null */
function glide(sy, t) {
  if (!sy.on.length || !has(t.glide, sy.on.at(-1))) return null;
  const g = sy.on.at(-1);
  const k = head(sy.nuc, t.glide[g]);
  if (k === null && g === 'j') return null;              // j+i·ɪ — j 를 자음 ᅌ 로 둠
  return [g, k ? t.glide[g][k] : null, sy.on.slice(0, -1)];   // w+u·ʊ — w 를 적지 않음
}

/** 단모음 음절의 첫 끝소리가 r 이고 «r 끝소리 음절» 모음이면 true (Issue38) */
const rSchwa = (sy, t) => sy.kind === 'V' && sy.co.length > 0 && sy.co[0] === 'r' && t.rSchwa.has(sy.nuc);

export function encodeSyllable(sy, { length = false, stress = false } = {}, t = TABLE) {
  let on = sy.on, v1 = null;
  const gl = glide(sy, t);
  if (gl) [, v1, on] = gl;
  const pre = on.slice(0, -1).map((c) => onset(c, t) + ARAEA);
  const cho = on.length ? onset(on.at(-1), t) : FILLER;
  let vblocks;
  if (sy.kind === 'D') {
    const [d1, v2] = t.diph[sy.nuc];
    vblocks = [cho + (v1 ?? d1), FILLER + v2];
  } else {
    vblocks = [cho + (v1 ?? t.vow[sy.nuc])];
  }
  let post = [];
  if (rSchwa(sy, t)) {
    // r 끝소리 음절(Issue38) — ə 군소리 어 + 받침 ᇐ, 나머지 끝소리는 자음+ᆞ (air 에어ᇐ · beard 비어ᇐᄃᆞ)
    post = [FILLER + t.vow['ə'] + t.cons.r.co, ...sy.co.slice(1).map((c) => onset(c, t) + ARAEA)];
  } else if (sy.co.length && sy.kind === 'V' && t.long.has(sy.nuc)) {
    post = sy.co.map((c) => onset(c, t) + ARAEA);   // 긴 모음 끝소리(Issue14) — 받침 없이
  } else if (sy.co.length) {
    const c0 = sy.co[0];
    if (t.cons[c0].co) vblocks[vblocks.length - 1] += t.cons[c0].co;
    else post.push(onset(c0, t) + ARAEA);
    post.push(...sy.co.slice(1).map((c) => onset(c, t) + ARAEA));
  }
  const marks = (stress && sy.st === PRIMARY ? STRESS : '') + (length && sy.nuc.endsWith('ː') ? LONG : '');
  return [...pre.map(block), block(vblocks[0]) + marks, ...[...vblocks.slice(1), ...post].map(block)].join('');
}

/** 중간 표기(공백으로 단어 구분) → 조합형 자모열. opts.stress 방점 · opts.length 장음 (정밀표기에서만) */
export function encode(mid, opts = {}, t = TABLE) {
  return mid.split(/\s+/).filter(Boolean)
    .map((w) => parseMid(w, t).map((s) => encodeSyllable(s, opts, t)).join('')).join(' ');
}

/** IPA 1단어 → 훈민정발 (toMid + encode) */
export function fromIpa(ipa, opts = {}, t = TABLE) {
  return encode(toMid(ipa, t), opts, t);
}

// ------------------------------------------------------------------ 되읽기 (충돌 검증)
const inR = (c, a, b) => { const o = c.codePointAt(0); return o >= a && o <= b; };
const isL = (c) => inR(c, 0x1100, 0x115f) || inR(c, 0xa960, 0xa97f);
const isV = (c) => inR(c, 0x1160, 0x11a7) || inR(c, 0xd7b0, 0xd7c6);
const isT = (c) => inR(c, 0x11a8, 0x11ff) || inR(c, 0xd7cb, 0xd7fb);

/** 자모열 → 음소열 — 이중모음과 hiatus 는 이중모음으로 읽음(알려진 한계) */
export function decode(text, t = TABLE) {
  const revOn = {}, revCo = {}, revV = {}, revD = {}, revG = {};
  for (const [c, j] of Object.entries(t.cons)) {
    if (j.on) revOn[j.on] = c;
    if (j.co) revCo[j.co] = c;
  }
  for (const [v, j] of Object.entries(t.vow)) if (!has(revV, j)) revV[j] = t.canon[v];
  for (const [d, [a, b]] of Object.entries(t.diph)) if (!has(t.laxOf, a)) revD[a + '|' + b] = d;   // ɪə 는 연속으로
  for (const [g, tab] of Object.entries(t.glide)) {
    for (const [v, j] of Object.entries(tab)) {
      const rep = t.glideRep[g][v];
      if (!has(revG, j)) revG[j] = [g, rep, t.vow[rep]];
    }
  }
  const clash = Object.keys(revG).filter((j) => has(revV, j));
  if (clash.length) throw new ConvError(`합친 중성이 모음 자모와 겹침: ${clash.join(',')}`);
  const jOn = t.cons.j.on;

  const s = [...text.replaceAll(' ', '').replaceAll(LONG, '').normalize('NFD')];
  const blocks = [];
  let i = 0;
  while (i < s.length) {
    if (!isL(s[i]) || i + 1 >= s.length || !isV(s[i + 1])) {
      throw new ConvError(`글자 조립 오류 at ${i}: '${s.slice(i, i + 3).join('')}'`);
    }
    const b = { L: s[i], V: s[i + 1], T: null, st: false };
    i += 2;
    if (i < s.length && isT(s[i])) { b.T = s[i]; i += 1; }
    if (i < s.length && s[i] === STRESS) { b.st = true; i += 1; }
    blocks.push(b);
  }

  const out = [];
  let prev = null;
  for (const b of blocks) {
    if (b.V === ARAEA) { out.push(revOn[b.L]); prev = null; continue; }
    // Issue38 — r 끝소리 음절의 어ᇐ 는 이중모음(eə 에어)에 붙이지 않고 ə r 로 읽음 (air 에어ᇐ)
    const rSyl = b.V === t.vow['ə'] && b.T === t.cons.r.co;
    if (b.L === FILLER && prev && prev.T === null && has(revV, b.V) && !rSyl && has(revD, prev.base + '|' + b.V)) {
      out[out.length - 1] = revD[prev.base + '|' + b.V];
      prev = null;   // 이중모음 뒤에 또 붙지 않음
    } else if (has(revG, b.V)) {
      const [g, rep, base] = revG[b.V];
      b.base = base;
      if (b.L !== FILLER && !(g === 'j' && b.L === jOn)) out.push(revOn[b.L]);
      out.push(g);
      if (b.st) out.push(PRIMARY);
      out.push(b.T && has(t.laxOf, b.base) ? t.laxOf[b.base] : rep);
      prev = b;
    } else {
      if (b.L !== FILLER) out.push(revOn[b.L]);
      if (b.st) out.push(PRIMARY);
      out.push(b.T && has(t.laxOf, b.V) ? t.laxOf[b.V] : revV[b.V]);
      b.base = b.V;
      prev = b;
    }
    if (b.T) out.push(revCo[b.T]);
  }
  return out;
}
