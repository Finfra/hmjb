// 훈민정발 웹 변환기 화면 (Issue20) — 변환은 전부 js/hmjb.js (Python 변환기와 1,000단어 일치 검증됨)
import { toMid, encode, ConvError } from '../js/hmjb.js';

const $ = (id) => document.getElementById(id);
const WORDS = await fetch(new URL('words.json', import.meta.url)).then((r) => r.json());   // {단어: [IPA, 외래어 표기]}
const N_WORDS = Object.keys(WORDS).length;

/** 입력 한 항목 → {input, ipa, mid, hmjb} 또는 {input, error} */
export function convert(item, mode, stress) {
  try {
    let ipa = '', loan = '', mid;
    if (mode === 'mid') mid = item;
    else if (mode === 'ipa') { ipa = item; mid = toMid(ipa); }
    else {
      const hit = WORDS[item] ?? WORDS[item.toLowerCase()];
      if (hit === undefined) return { input: item, error: `사전(${N_WORDS.toLocaleString()}단어)에 없음 — IPA 로 넣어 주세요` };
      [ipa, loan] = hit;
      mid = toMid(ipa);
    }
    return { input: item, ipa, loan, mid, hmjb: encode(mid, { stress }) };
  } catch (e) {
    if (e instanceof ConvError) return { input: item, error: e.message };
    throw e;
  }
}

function split(text, mode) {
  // 단어는 영문자·아포스트로피만 남김 · IPA·중간 표기는 공백 구분
  const parts = mode === 'word' ? text.split(/[^A-Za-z']+/) : text.split(/\s+/);
  return parts.filter(Boolean);
}

async function copy(text, btn) {
  await navigator.clipboard.writeText(text);
  const old = btn.textContent;
  btn.textContent = '복사됨';
  setTimeout(() => (btn.textContent = old), 900);
}

function cell(tr, text, cls) {
  const td = tr.insertCell();
  td.textContent = text;
  if (cls) td.className = cls;
  return td;
}

function render() {
  const mode = document.querySelector('input[name=mode]:checked').value;
  const font = $('font').value;
  const res = split($('in').value, mode).map((x) => convert(x, mode, $('stress').checked));
  const body = $('rows');
  body.replaceChildren();
  for (const r of res) {
    const tr = body.insertRow();
    cell(tr, r.input);
    if (r.error) {
      const td = cell(tr, r.error, 'err');
      td.colSpan = 5;
      continue;
    }
    cell(tr, r.ipa, 'ipa');
    cell(tr, r.mid, 'mid');
    cell(tr, r.loan || '', 'loan');
    cell(tr, r.hmjb, `out ${font}`);
    const btn = document.createElement('button');
    btn.textContent = '복사';
    btn.onclick = () => copy(r.hmjb, btn);
    tr.insertCell().append(btn);
  }
  const ok = res.filter((r) => !r.error);
  $('all').className = font;
  $('all').textContent = ok.map((r) => r.hmjb).join(' ');
  $('stat').textContent = res.length ? `${ok.length}/${res.length} 변환` : '';
  window.__hmjbWeb = { mode, results: res };   // 헤드리스 점검용
}

for (const el of [$('in'), $('stress'), $('font'), ...document.querySelectorAll('input[name=mode]')]) {
  el.addEventListener('input', render);
}
$('copyAll').onclick = () => copy($('all').textContent, $('copyAll'));
render();
