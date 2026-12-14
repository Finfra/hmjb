#!/usr/bin/env node
// Issue34 — <b>·<i> 가 합성 굵기·기울임이 아니라 실제 Bold·Italic 벌로 그려지는지 브라우저 3종 점검
//   ① hmjb.css 로 <b>·<i> 를 그리면 FontFace(weight 700 / style italic) 가 loaded 가 된다
//   ② 같은 글자를 Regular @font-face 하나만 둔 페이지(=브라우저 합성)와 비교해 화면이 다르다
//   HMJB_PW_CHROMIUM=… HMJB_PW_FIREFOX=… HMJB_PW_WEBKIT=… node tools/font-check/style-check.cjs [출력폴더]
// 종료 코드: 전부 통과 0 · 실패 1 · 실행 오류 2
'use strict';
const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');
const pw = (name) => require(process.env[`HMJB_PW_${name.toUpperCase()}`] || 'playwright')[name];
const ROOT = path.resolve(__dirname, '..', '..');
const OUT = path.resolve(process.argv[2] || path.join(ROOT, '_doc_work', 'style-check'));
const PORT = 49920 + Math.floor(Math.random() * 60);
const TEXT = 'ᄫᅵᅍᅥᆫ캩훈민정발';   // 공백은 unicode-range 밖이라 넣지 않음(비교 페이지와 글꼴이 갈림)
const FAMS = [['hmjb', 'hmjb Gothic', 'hmjbGothic'], ['hmjb-serif', 'hmjb Myeongjo', 'hmjbMyeongjo']];

function startServer() {
  const p = spawn(process.execPath, [path.join(ROOT, 'tools', 'test-server', 'server.js')],
    { env: { ...process.env, PORT: String(PORT), HOST: '127.0.0.1', ROOT }, stdio: ['ignore', 'pipe', 'inherit'] });
  return new Promise((ok, ng) => { p.stdout.once('data', () => ok(p)); p.once('exit', (c) => ng(new Error(`server exit ${c}`))); });
}

const rows = (cls) => ['', 'font-weight:700', 'font-style:italic'].map((st, i) =>
  `<div id="r${i}" class="${cls}" style="font-size:32px;${st}">${TEXT}</div>`).join('');
const REGULAR_ONLY = FAMS.map(([, fam, dir]) => `@font-face{font-family:"${fam}";src:url("/assets/fonts/${dir}/${dir}-Regular.woff2") format("woff2");unicode-range:U+1100-11FF,U+302E-302F,U+3131-318E,U+A960-A97F,U+AC00-D7A3,U+D7B0-D7FF;}`).join('');   // hmjb.css 와 같은 unicode-range — 없으면 Firefox 가 화소 단위로 달리 그림

// 세 벌을 모두 내려받을 때까지 기다림 — swap 중간 화면을 찍으면 Regular 비교가 흔들림
async function settle(page, fam) {
  await page.evaluate(async ([f, t]) => {
    await Promise.all(['', 'bold ', 'italic '].map((v) => document.fonts.load(`${v}32px "${f}"`, t)));
    await document.fonts.ready;
  }, [fam, TEXT]);
  await page.waitForTimeout(200);
}

async function shot(page, i) { return (await page.locator(`#r${i}`).screenshot()).toString('base64'); }

async function run(name, type, cls, fam) {
  const browser = await type.launch({ headless: true });
  const res = { name: `${name}/${fam}`, errors: [] };
  try {
    const page = await browser.newPage({ viewport: { width: 900, height: 400 } });
    page.on('pageerror', (e) => res.errors.push(String(e)));
    // 실제 벌 — hmjb.css
    await page.goto(`http://127.0.0.1:${PORT}/assets/fonts/example.html`);
    await page.setContent(`<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="http://127.0.0.1:${PORT}/assets/fonts/hmjb.css">${rows(cls)}`, { waitUntil: 'load' });
    await settle(page, fam);
    res.loaded = await page.evaluate((f) => [...document.fonts].filter((x) => x.family.replace(/"/g, '') === f && x.status === 'loaded').map((x) => `${x.weight}/${x.style}`).sort(), fam);
    const real = [await shot(page, 0), await shot(page, 1), await shot(page, 2)];
    // 합성 — Regular 한 벌만
    await page.setContent(`<!doctype html><meta charset="utf-8"><style>${REGULAR_ONLY.replace(/url\("/g, `url("http://127.0.0.1:${PORT}`)}.hmjb{font-family:"hmjb Gothic",monospace}.hmjb-serif{font-family:"hmjb Myeongjo",serif}</style>${rows(cls)}`, { waitUntil: 'load' });
    await settle(page, fam);
    const synth = [await shot(page, 0), await shot(page, 1), await shot(page, 2)];
    res.regularSame = real[0] === synth[0];
    res.boldReal = real[1] !== synth[1] && real[1] !== real[0];
    res.italicReal = real[2] !== synth[2] && real[2] !== real[0];
    fs.writeFileSync(path.join(OUT, `${name}_${fam.replace(' ', '')}.html`), `<meta charset="utf-8"><link rel="stylesheet" href="/assets/fonts/hmjb.css">${rows(cls)}`);
    res.ok = res.regularSame && res.boldReal && res.italicReal && res.loaded.includes('700/normal') && res.loaded.includes('400/italic') && res.errors.length === 0;
  } finally { await browser.close(); }
  return res;
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const srv = await startServer();
  let fail = false;
  try {
    for (const name of ['chromium', 'firefox', 'webkit']) {
      for (const [cls, fam] of FAMS.map(([c, f]) => [c, f])) {
        try {
          const r = await run(name, pw(name), cls, fam);
          console.log(`${r.name}: ${r.ok ? '통과' : '실패'} · loaded ${r.loaded} · Regular 동일 ${r.regularSame ? 'O' : 'X'} · Bold 실제벌 ${r.boldReal ? 'O' : 'X'} · Italic 실제벌 ${r.italicReal ? 'O' : 'X'} · 페이지 오류 ${r.errors.length}`);
          if (!r.ok) fail = true;
        } catch (e) { console.log(`${name}/${fam}: 오류 ${String(e).split('\n')[0]}`); process.exitCode = 2; }
      }
    }
  } finally { srv.kill(); }
  if (fail && !process.exitCode) process.exitCode = 1;
})();
