#!/usr/bin/env node
// Issue21 — 임베드 폰트 브라우저 3종 헤드리스 실측 (사용자 화면 무방해)
//   chromium·firefox·webkit 에서 render_1000.html 을 열어 조합 실패·폰트 적용(document.fonts·computed font-family)을
//   재고, 캡처를 남긴다. 테스트 서버(tools/test-server)를 빈 포트로 직접 띄운다.
//
//   NODE_PATH=<playwright 가 든 node_modules> node tools/font-check/check.js [출력폴더]
//   (repo 에 playwright 의존성을 두지 않음 — 기존 설치본을 NODE_PATH 또는 HMJB_PW_* 로 가리킨다)
//
// 통과 조건(브라우저·패밀리마다): 폭 실패 0 · 잉크 넘침 0 · 대조군 놓침 0 · FontFace 가 loaded
//   + 라틴만 있는 페이지(latin_only.html)에서는 웹폰트를 내려받지 않음(unicode-range)
// 캡처: <브라우저>.png(1,000단어 첫 화면) · _대조군N.png · _예시.png(assets/fonts/example.html)
// 종료 코드: 전부 통과 0 · 하나라도 실패 1 · 실행 오류 2
'use strict';
const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');
// 브라우저별로 다른 playwright 설치본을 쓸 수 있음 — 설치된 브라우저 판(revision)과 맞는 것을 고르려고
//   HMJB_PW_CHROMIUM·HMJB_PW_FIREFOX·HMJB_PW_WEBKIT = playwright 패키지 경로 (없으면 require('playwright'))
const pw = name => require(process.env[`HMJB_PW_${name.toUpperCase()}`] || 'playwright')[name];

const ROOT = path.resolve(__dirname, '..', '..');
const OUT = path.resolve(process.argv[2] || path.join(ROOT, '_doc_work', 'font-check'));
const PORT = 49800 + Math.floor(Math.random() * 60);
const PAGE = `http://127.0.0.1:${PORT}/tools/font-check/render_1000.html`;

function startServer() {
  const p = spawn(process.execPath, [path.join(ROOT, 'tools', 'test-server', 'server.js')],
    { env: { ...process.env, PORT: String(PORT), HOST: '127.0.0.1', ROOT }, stdio: ['ignore', 'pipe', 'inherit'] });
  return new Promise((ok, ng) => {
    p.stdout.once('data', () => ok(p));
    p.once('exit', c => ng(new Error(`server exit ${c}`)));
  });
}

async function run(name, type) {
  const browser = await type.launch({ headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 900, height: 1400 } });
    await page.goto(PAGE);
    await page.waitForFunction(() => window.__hmjb, null, { timeout: 60000 });
    const r = await page.evaluate(() => window.__hmjb);
    await page.screenshot({ path: path.join(OUT, `${name}.png`) });
    const ctl = await page.$$('tr.ctl');
    for (let i = 0; i < ctl.length; i++) await ctl[i].screenshot({ path: path.join(OUT, `${name}_대조군${i + 1}.png`) });
    // unicode-range — 라틴만 있는 페이지는 웹폰트를 내려받지 않아야 함
    const p2 = await browser.newPage();
    await p2.goto(`http://127.0.0.1:${PORT}/tools/font-check/latin_only.html`);
    await p2.waitForFunction(() => window.__hmjb, null, { timeout: 30000 });
    r.latinOnly = (await p2.evaluate(() => window.__hmjb)).fonts;
    r.latinOnlyNoDownload = r.latinOnly.every(f => f.status === 'unloaded');
    // 임베드 예시 페이지 캡처 (육안 확인용)
    const p3 = await browser.newPage({ viewport: { width: 820, height: 760 } });
    await p3.goto(`http://127.0.0.1:${PORT}/assets/fonts/example.html`);
    await p3.evaluate(() => document.fonts.ready);
    await p3.screenshot({ path: path.join(OUT, `${name}_예시.png`) });
    const loaded = r.fonts.filter(f => f.status === 'loaded').map(f => f.family.replace(/"/g, ''));
    const ok = (k, fam) => r.fail[k].length === 0 && r.ink[k].length === 0 && loaded.includes(fam)
      && !r.ctlMissed.some(([kk]) => kk === k);
    r.passBy = { gothic: ok('gothic', 'hmjb Gothic'), myeongjo: ok('myeongjo', 'hmjb Myeongjo') };
    r.pass = r.passBy.gothic && r.passBy.myeongjo && r.latinOnlyNoDownload;
    return r;
  } finally {
    await browser.close();
  }
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const server = await startServer();
  const all = {};
  try {
    for (const name of ['chromium', 'firefox', 'webkit']) {
      try { all[name] = await run(name, pw(name)); } catch (e) { all[name] = { pass: false, error: String(e) }; }
      const r = all[name];
      console.log(r.error ? `${name}: 오류 ${r.error}` :
        `${name}: Gothic ${r.passBy.gothic ? '통과' : '실패'} · Myeongjo ${r.passBy.myeongjo ? '통과' : '실패'}` +
        ` · 측정 ${r.total} · 폭 실패 G ${r.fail.gothic.length} M ${r.fail.myeongjo.length}` +
        ` · 잉크 넘침 G ${r.ink.gothic.length} M ${r.ink.myeongjo.length} · 대조군 놓침 ${r.ctlMissed.length}` +
        ` · 라틴 전용 페이지 미다운로드 ${r.latinOnlyNoDownload ? 'O' : 'X'}` +
        ` · fonts ${r.fonts.map(f => `${f.family}=${f.status}`).join(',')} · family ${JSON.stringify(r.family)}`);
    }
  } finally {
    server.kill();
  }
  fs.writeFileSync(path.join(OUT, 'result.json'), JSON.stringify(all, null, 2));
  console.log(`출력: ${OUT}`);
  process.exit(Object.values(all).every(r => r.pass) ? 0 : 1);
})().catch(e => { console.error(e); process.exit(2); });
