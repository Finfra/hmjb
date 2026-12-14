// 테스트 노드 서버 검증 (Issue6) — node --test
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { createServer } = require('./server.js');

let root, server, base;

before(async () => {
  // 임시 루트에 실 repo 와 같은 모양의 파일을 깐다
  root = fs.mkdtempSync(path.join(os.tmpdir(), 'hmjb-ts-'));
  fs.mkdirSync(path.join(root, 'experiments', '실험3'), { recursive: true });
  fs.writeFileSync(path.join(root, 'experiments', '실험3', 'render.html'), '<p>훈민정발</p>');
  fs.writeFileSync(path.join(root, 'experiments', '실험3', 'font.woff2'), Buffer.from([0x77, 0x4f, 0x46, 0x32]));
  fs.writeFileSync(path.join(root, '.env'), 'SECRET=1');
  fs.mkdirSync(path.join(root, '_doc_base'));
  fs.writeFileSync(path.join(root, '_doc_base', 'raw.md'), 'raw');
  server = createServer({ root });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  base = `http://127.0.0.1:${server.address().port}`;
});

after(() => {
  server.close();
  fs.rmSync(root, { recursive: true, force: true });
});

test('healthz 는 200 ok', async () => {
  const res = await fetch(`${base}/healthz`);
  assert.equal(res.status, 200);
  assert.equal(await res.text(), 'ok');
});

test('한글 경로의 html 을 utf-8 text/html 로 서빙', async () => {
  const res = await fetch(`${base}/experiments/${encodeURIComponent('실험3')}/render.html`);
  assert.equal(res.status, 200);
  assert.match(res.headers.get('content-type'), /^text\/html; charset=utf-8/);
  assert.equal(await res.text(), '<p>훈민정발</p>');
});

test('woff2 는 font/woff2', async () => {
  const res = await fetch(`${base}/experiments/${encodeURIComponent('실험3')}/font.woff2`);
  assert.equal(res.status, 200);
  assert.equal(res.headers.get('content-type'), 'font/woff2');
});

test('파일 응답은 CORS 허용 — 다른 출처(hub :9876) 페이지가 웹폰트를 불러올 수 있음', async () => {
  const res = await fetch(`${base}/experiments/${encodeURIComponent('실험3')}/font.woff2`);
  assert.equal(res.headers.get('access-control-allow-origin'), '*');
});

test('디렉토리는 목록을 보여주고 점 파일·_doc_base 는 숨김', async () => {
  const res = await fetch(`${base}/`);
  assert.equal(res.status, 200);
  const body = await res.text();
  assert.match(body, /experiments\//);
  assert.doesNotMatch(body, /\.env/);
  assert.doesNotMatch(body, /_doc_base/);
});

test('슬래시 없는 디렉토리는 슬래시 붙여 리다이렉트', async () => {
  const res = await fetch(`${base}/experiments`, { redirect: 'manual' });
  assert.equal(res.status, 301);
  assert.equal(res.headers.get('location'), '/experiments/');
});

test('점 파일은 404', async () => {
  const res = await fetch(`${base}/.env`);
  assert.equal(res.status, 404);
});

test('_doc_base 는 404', async () => {
  const res = await fetch(`${base}/_doc_base/raw.md`);
  assert.equal(res.status, 404);
});

test('경로 이탈(..)은 루트 밖으로 못 나감', async () => {
  // fetch 는 ../ 를 정규화하므로 인코딩해서 보낸다
  const res = await fetch(`${base}/experiments/%2e%2e/%2e%2e/etc/passwd`);
  assert.ok(res.status === 403 || res.status === 404, `status=${res.status}`);
});

test('없는 파일은 404', async () => {
  const res = await fetch(`${base}/nope.html`);
  assert.equal(res.status, 404);
});
