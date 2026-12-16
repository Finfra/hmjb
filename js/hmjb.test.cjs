// JS 변환기 ↔ Python 변환기 일치 검사 (Issue20) — node --test
// 기준은 언제나 Python(experiments/실험4_변환기/hmjb_conv.py): 테스트 때마다 tools/conv_dump.py 로 다시 뽑는다
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const ROOT = path.resolve(__dirname, '..');
const DUMP = path.join(ROOT, 'tools', 'conv_dump.py');
const py = (args, input) => JSON.parse(execFileSync('python3', [DUMP, ...args], { input, encoding: 'utf8', maxBuffer: 64 << 20 }));

let mod;
const load = async () => (mod ??= await import(path.join(__dirname, 'hmjb.js')));

test('rules.json 이 발음정의 v2 표와 같음 (표를 고치면 npm run rules 로 다시 생성)', () => {
  const want = py(['rules']);
  const have = JSON.parse(fs.readFileSync(path.join(__dirname, 'rules.json'), 'utf8'));
  assert.deepEqual(have, want);
});

test('1,000단어 + 예제·오류 입력 — to_mid·encode·방점·decode 가 Python 과 전부 같음', async () => {
  const { toMid, encode, decode, ConvError } = await load();
  const tsv = fs.readFileSync(path.join(ROOT, 'experiments', '실험6_1000단어', 'words_1000.tsv'), 'utf8');
  const items = tsv.trim().split('\n').slice(1).map((l) => ({ ipa: l.split('\t')[3] }));
  items.push(
    { ipa: 'ˈfɑːðər' }, { ipa: 'ˌæftərˈnuːn' }, { ipa: 'jes' }, { ipa: 'jɪr' }, { ipa: 'wʊd' },
    { ipa: 'ˈwɔːtər' }, { ipa: 'ˈvɪʒən' }, { ipa: 'straɪk' }, { ipa: 't͡ʃɛk' }, { ipa: 'ˈbʌɾər' },
    { ipa: 'ˈsɪŋər' }, { ipa: 'ˈɪŋglɪʃ' }, { ipa: 'ɛər' }, { ipa: 'kɑrd' }, { ipa: 'bɪrd' }, { ipa: 'ˈsiər' }, { ipa: 'wɔr' }, { mid: 'ˈer-i-ə' }, { ipa: 'ʔ' }, { ipa: 'xyz' }, { ipa: 'pst' }, { mid: 'ˈæk-ʧu-əl' }, { mid: 'ŋa' }, { mid: 'ab-c' },
  );
  const want = py(['cases'], JSON.stringify(items));
  const diffs = [];
  for (const w of want) {
    let got;
    try {
      const mid = 'ipa' in w ? toMid(w.ipa) : w.mid;
      const hm = encode(mid);
      got = { ...w, mid, hmjb: hm, hmjb_st: encode(mid, { stress: true }), decode: decode(hm) };
      delete got.error;
    } catch (e) {
      if (!(e instanceof ConvError)) throw e;
      got = { ...('ipa' in w ? { ipa: w.ipa } : { mid: w.mid }), error: e.message };
    }
    // 오류는 «났는가» 만 맞춤 — 문구는 언어별 repr 차이가 있음
    const norm = (x) => ('error' in x ? { in: x.ipa ?? x.mid, error: true } : x);
    try { assert.deepEqual(norm(got), norm(w)); } catch { diffs.push({ want: w, got }); }
  }
  assert.equal(diffs.length, 0, JSON.stringify(diffs.slice(0, 5), null, 1));
  assert.ok(want.length >= 1016);
});
