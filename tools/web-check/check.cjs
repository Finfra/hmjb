#!/usr/bin/env node
// Issue20 — 웹 변환기(web/index.html) 브라우저 3종 헤드리스 점검 (사용자 화면 무방해)
//   chromium·firefox·webkit 에서 페이지를 열어 1,000단어를 입력하고, 화면이 낸 훈민정발이
//   experiments/실험6_1000단어/words_1000.tsv 의 hmjb 칸(Python 변환기 출력)과 전부 같은지 본다.
//   + 방점 켬·IPA 입력·없는 단어 오류 표시 · 웹폰트 적용 · 캡처
//
//   HMJB_PW_CHROMIUM=… HMJB_PW_FIREFOX=… HMJB_PW_WEBKIT=… node tools/web-check/check.cjs [출력폴더]
//   (playwright 경로 지정 방식은 tools/font-check/check.js 와 같음)
// 종료 코드: 전부 통과 0 · 하나라도 실패 1 · 실행 오류 2
'use strict';
const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');
const pw = (name) => require(process.env[`HMJB_PW_${name.toUpperCase()}`] || 'playwright')[name];

const ROOT = path.resolve(__dirname, '..', '..');
const OUT = path.resolve(process.argv[2] || path.join(ROOT, '_doc_work', 'web-check'));
const PORT = 49860 + Math.floor(Math.random() * 60);
// 게시된 페이지 점검: HMJB_WEB_URL=https://finfra.github.io/hmjb/ (로컬 서버를 띄우지 않음)
const PAGE = process.env.HMJB_WEB_URL || `http://127.0.0.1:${PORT}${process.env.HMJB_WEB_PAGE || '/web/index.html'}`;   // 배포 묶음 점검: HMJB_WEB_PAGE=/dist/site/index.html

const rows = fs.readFileSync(path.join(ROOT, 'experiments', '실험6_1000단어', 'words_1000.tsv'), 'utf8')
  .trim().split('\n').slice(1).map((l) => l.split('\t'));
const WANT = Object.fromEntries(rows.map((c) => [c[1], c[5]]));   // word -> hmjb

function startServer() {
  const p = spawn(process.execPath, [path.join(ROOT, 'tools', 'test-server', 'server.js')],
    { env: { ...process.env, PORT: String(PORT), HOST: '127.0.0.1', ROOT }, stdio: ['ignore', 'pipe', 'inherit'] });
  return new Promise((ok, ng) => {
    p.stdout.once('data', () => ok(p));
    p.once('exit', (c) => ng(new Error(`server exit ${c}`)));
  });
}

async function setInput(page, mode, text, stress = false) {
  await page.evaluate(([m, t, s]) => {
    document.querySelector(`input[name=mode][value=${m}]`).checked = true;
    document.getElementById('stress').checked = s;
    const el = document.getElementById('in');
    el.value = t;
    el.dispatchEvent(new Event('input'));
  }, [mode, text, stress]);
  return page.evaluate(() => window.__hmjbWeb.results);
}

async function run(name, type) {
  const browser = await type.launch({ headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 900, height: 900 } });
    const errors = [];
    page.on('pageerror', (e) => errors.push(String(e)));
    await page.goto(PAGE);
    await page.waitForFunction(() => window.__hmjbWeb, null, { timeout: 30000 });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(OUT, `${name}.png`) });

    const r = { errors };
    // 1) 1,000단어 — Python 출력과 비교
    const res = await setInput(page, 'word', Object.keys(WANT).join(' '));
    r.words = res.length;
    r.mismatch = res.filter((x) => x.hmjb !== WANT[x.input.toLowerCase()]).map((x) => [x.input, x.hmjb ?? x.error, WANT[x.input]]);
    // 2) 방점 켬 — 다음절 단어에 〮 이 붙음
    const st = await setInput(page, 'word', 'father water', true);
    r.stressOk = st.every((x) => x.hmjb.includes('〮'));
    // 3) IPA 직접 입력 · 4) 없는 단어·음성 기호는 오류 행
    const ipa = await setInput(page, 'ipa', 'ˈvɪʒən straɪk');
    r.ipaOk = ipa[0].hmjb === 'ᄫᅵᅍᅥᆫ' && ipa[1].hmjb === 'ᄉᆞᄐᆞᄙᅡ잌';
    const bad = await setInput(page, 'word', 'qwertyz');
    const bad2 = await setInput(page, 'ipa', 'ˈbʌɾər');
    r.errorRowOk = Boolean(bad[0].error) && Boolean(bad2[0].error);
    // 5) 웹폰트 — 결과 칸이 hmjb Gothic 으로 그려짐
    await setInput(page, 'word', 'father very berry vision sheep ship');
    await page.evaluate(() => document.fonts.ready);
    r.fonts = await page.evaluate(() => [...document.fonts].map((f) => `${f.family.replace(/"/g, '')}=${f.status}`));
    r.fontOk = r.fonts.includes('hmjb Gothic=loaded');
    // 6) 글꼴 내려받기 링크 — 묶음 zip 이 실제로 내려와야 함 (Issue30)
    //    (브라우저 fetch 는 다른 출처(GitHub Release)에서 CORS 로 막힘 — Playwright 요청으로 확인)
    const zipHref = await page.evaluate(() => document.getElementById('fontZip')?.href);
    r.zipOk = Boolean(zipHref) && await page.request.get(zipHref).then(async (res) => res.ok() && (await res.body()).length > 1e6);
    await page.screenshot({ path: path.join(OUT, `${name}_예시.png`) });

    r.pass = r.words === 1000 && r.mismatch.length === 0 && r.stressOk && r.ipaOk && r.errorRowOk && r.fontOk && r.zipOk && !errors.length;
    return r;
  } finally {
    await browser.close();
  }
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const server = process.env.HMJB_WEB_URL ? { kill() {} } : await startServer();
  const all = {};
  try {
    for (const name of ['chromium', 'firefox', 'webkit']) {
      try { all[name] = await run(name, pw(name)); } catch (e) { all[name] = { pass: false, error: String(e) }; }
      const r = all[name];
      console.log(r.error ? `${name}: 오류 ${r.error}` :
        `${name}: ${r.pass ? '통과' : '실패'} · 1,000단어 불일치 ${r.mismatch.length}/${r.words}` +
        ` · 방점 ${r.stressOk ? 'O' : 'X'} · IPA 입력 ${r.ipaOk ? 'O' : 'X'} · 오류 행 ${r.errorRowOk ? 'O' : 'X'}` +
        ` · 폰트 ${r.fontOk ? 'O' : 'X'} · 글꼴 zip ${r.zipOk ? 'O' : 'X'} · 페이지 오류 ${r.errors.length}`);
    }
  } finally {
    server.kill();
  }
  fs.writeFileSync(path.join(OUT, 'result.json'), JSON.stringify(all, null, 1));
  const anyErr = Object.values(all).some((r) => r.error);
  process.exit(anyErr ? 2 : Object.values(all).every((r) => r.pass) ? 0 : 1);
})();
