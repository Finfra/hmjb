#!/usr/bin/env node
// 테스트 노드 서버 (Issue6) — 실험 렌더 페이지·웹폰트를 http 로 서빙
// 의존성 없음(내장 http). 기본 127.0.0.1:49872 · 루트 = repo 루트
//   PORT·HOST·ROOT 환경변수로 변경
'use strict';

const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.htm': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.md': 'text/plain; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.py': 'text/plain; charset=utf-8',
  '.csv': 'text/csv; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.gif': 'image/gif',
  '.webp': 'image/webp',
  '.ico': 'image/x-icon',
  '.woff2': 'font/woff2',
  '.woff': 'font/woff',
  '.ttf': 'font/ttf',
  '.otf': 'font/otf',
  '.pdf': 'application/pdf',
};

// 서빙 금지 — 점(.) 파일(.env·.git 등) · git 미추적 원천자료 · 의존성
const HIDDEN = new Set(['_doc_base', 'node_modules']);
const isHidden = (name) => name.startsWith('.') || HIDDEN.has(name);

const escapeHtml = (s) =>
  s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

function send(res, status, body, type = 'text/plain; charset=utf-8') {
  res.writeHead(status, { 'Content-Type': type, 'Cache-Control': 'no-store' });
  res.end(body);
}

function listing(res, urlPath, dir) {
  const entries = fs
    .readdirSync(dir, { withFileTypes: true })
    .filter((e) => !isHidden(e.name))
    .sort((a, b) => (b.isDirectory() - a.isDirectory()) || a.name.localeCompare(b.name, 'ko'));
  const items = entries.map((e) => {
    const name = e.name + (e.isDirectory() ? '/' : '');
    return `<li><a href="${encodeURIComponent(e.name)}${e.isDirectory() ? '/' : ''}">${escapeHtml(name)}</a></li>`;
  });
  if (urlPath !== '/') items.unshift('<li><a href="../">../</a></li>');
  const title = escapeHtml(urlPath);
  send(
    res,
    200,
    `<!DOCTYPE html><meta charset="utf-8"><title>${title}</title>` +
      `<style>body{font:14px/1.6 -apple-system,sans-serif;margin:24px}a{text-decoration:none}</style>` +
      `<h1>${title}</h1><ul>${items.join('')}</ul>`,
    'text/html; charset=utf-8',
  );
}

function createServer({ root }) {
  const rootAbs = path.resolve(root);

  return http.createServer((req, res) => {
    if (req.method !== 'GET' && req.method !== 'HEAD') return send(res, 405, 'method not allowed');

    let urlPath;
    try {
      urlPath = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    } catch {
      return send(res, 400, 'bad request');
    }
    if (urlPath === '/healthz') return send(res, 200, 'ok');

    // 경로 이탈 차단 — 정규화 결과가 루트 밖이면 거부
    const abs = path.resolve(rootAbs, '.' + path.posix.normalize('/' + urlPath));
    if (abs !== rootAbs && !abs.startsWith(rootAbs + path.sep)) return send(res, 403, 'forbidden');
    const rel = path.relative(rootAbs, abs);
    if (rel && rel.split(path.sep).some(isHidden)) return send(res, 404, 'not found');

    let st;
    try {
      st = fs.statSync(abs);
    } catch {
      return send(res, 404, 'not found');
    }

    if (st.isDirectory()) {
      if (!urlPath.endsWith('/')) {
        res.writeHead(301, { Location: encodeURI(urlPath + '/') });
        return res.end();
      }
      const index = path.join(abs, 'index.html');
      if (fs.existsSync(index)) return serveFile(req, res, index);
      return listing(res, urlPath, abs);
    }
    return serveFile(req, res, abs);
  });
}

function serveFile(req, res, file) {
  const type = MIME[path.extname(file).toLowerCase()] || 'application/octet-stream';
  // CORS 허용 — hub(:9876) 등 다른 출처 페이지가 동봉 웹폰트를 @font-face 로 불러올 수 있게 함
  res.writeHead(200, { 'Content-Type': type, 'Cache-Control': 'no-store', 'Access-Control-Allow-Origin': '*' });
  if (req.method === 'HEAD') return res.end();
  fs.createReadStream(file).on('error', () => res.destroy()).pipe(res);
}

module.exports = { createServer };

if (require.main === module) {
  const port = Number(process.env.PORT || 49872);
  const host = process.env.HOST || '127.0.0.1';
  const root = process.env.ROOT || path.resolve(__dirname, '..', '..');
  createServer({ root }).listen(port, host, () => {
    console.log(`hmjb test server: http://${host}:${port}/  (root: ${root})`);
  });
}
