#!/usr/bin/env node
/** Capture one live card face per version → gallery in Downloads. */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {chromium} from 'playwright';

const OUT_DIR = path.join(process.env.USERPROFILE || 'C:\\Users\\User', 'Downloads', 'KI_ARENA_GALERIE_CARTES');
const GALLERY = path.join(process.env.USERPROFILE || 'C:\\Users\\User', 'Downloads', 'KI_ARENA_GALERIE_CARTES_PAR_VERSION.html');

const VERSIONS = [
  {id: 'V25', port: 4525, root: 'C:\\Users\\User\\Downloads\\KI_ARENA_V25_AUDIT\\KI_ARENA_V25_LOCAL', face: 'v20-cards-tmpl33-novine-final'},
  {id: 'V28', port: 4528, root: 'C:\\Users\\User\\Downloads\\KI_ARENA_V28_EXTRACT\\KI_ARENA_V28', face: 'v20-cards-tmpl33-v28-art'},
  {id: 'V30', port: 4530, root: 'C:\\Users\\User\\Downloads\\KI_ARENA_V30_EXTRACT\\KI_ARENA_V30', face: 'v20-cards-tmpl33-v30-art'},
  {id: 'V31', port: 4531, root: 'C:\\Users\\User\\Downloads\\KI_ARENA_V31_EXTRACT\\KI_ARENA_V31', face: 'v20-cards-tmpl33-v30-art'},
  {id: 'V32', port: 4532, root: 'C:\\Users\\User\\Downloads\\KI_ARENA_V32_EXTRACT\\KI_ARENA_V32_OPERATIONNEL', face: 'v20-cards-tmpl33-v30-art'},
  {id: 'V36', port: 4536, root: 'C:\\Users\\User\\Downloads\\KI_ARENA_V36_EXTRACT\\KI_ARENA_V36', face: 'v20-cards-tmpl33-v30-art'},
  {id: 'V38', port: 4538, root: 'C:\\Users\\User\\Downloads\\KI_ARENA_V38_EXTRACT\\KI_ARENA_V38_RECONSTRUCTION', face: 'v20-cards-tmpl33-v30-art'},
  {id: 'V39', port: 4539, root: 'C:\\Users\\User\\Downloads\\KI_ARENA_V39_EXTRACT\\KI_ARENA_V39', face: 'v20-cards-tmpl33-v30-art'},
  {id: 'V40', port: 4540, root: 'C:\\Users\\User\\Downloads\\KI_ARENA_V40_EXTRACT\\KI_ARENA_V40', face: 'v20-cards-tmpl33-v30-art'},
  {id: 'V42', port: 4542, root: 'C:\\Users\\User\\Downloads\\KI_ARENA_V42_EXTRACT\\KI_ARENA_V40', face: 'v20-cards-tmpl33-v30-art'},
  {id: 'V44', port: 4544, root: 'C:\\Users\\User\\Downloads\\KI_ARENA_V44\\KI_ARENA_V44', face: 'v20-cards-tmpl33-v44-art'},
];

const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.svg': 'image/svg+xml', '.woff2': 'font/woff2',
  '.webmanifest': 'application/manifest+json',
};

function startStatic(root, port) {
  return new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      try {
        let url = decodeURIComponent((req.url || '/').split('?')[0]);
        if (url.endsWith('/')) url += 'index.html';
        if (url === '/') url = '/index.html';
        let file = path.resolve(root, '.' + url.replace(/\\/g, '/'));
        if (!file.startsWith(path.resolve(root))) { res.writeHead(403); res.end(); return; }
        if (!fs.existsSync(file) || fs.statSync(file).isDirectory()) file = path.join(root, 'index.html');
        if (!fs.existsSync(file)) { res.writeHead(404); res.end('missing'); return; }
        res.writeHead(200, {'Content-Type': MIME[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-cache'});
        res.end(fs.readFileSync(file));
      } catch (e) { res.writeHead(500); res.end(String(e)); }
    });
    server.listen(port, '127.0.0.1', () => resolve(server));
    server.on('error', reject);
  });
}

async function clickText(page, texts) {
  for (const t of texts) {
    const loc = page.getByRole('button', {name: t}).first();
    if (await loc.count()) {
      try { await loc.click({timeout: 2500}); await page.waitForTimeout(500); return true; } catch {}
    }
    const alt = page.getByText(t, {exact: false}).first();
    if (await alt.count()) {
      try { await alt.click({timeout: 2500}); await page.waitForTimeout(500); return true; } catch {}
    }
  }
  return false;
}

async function prepareCatalog(page) {
  // version chooser modal (V28–V32 etc.)
  await clickText(page, ['Nouvelle · V12 + JoJo', 'Nouvelle', 'V12 + JoJo', 'Continuer']);
  await page.waitForTimeout(400);
  // open collection
  await clickText(page, ['Collection', 'Inventaire']);
  await page.waitForTimeout(700);
  // show full catalog (not only owned)
  const showAll = [
    'Tout afficher',
    'Afficher le catalogue',
    'Catalogue',
  ];
  await clickText(page, showAll);
  // uncheck "Mes cartes" if present
  for (const label of ['Mes cartes gagnées', 'Mes cartes', 'Mes cartes de cette finition']) {
    const box = page.getByLabel(label).first();
    if (await box.count()) {
      try {
        if (await box.isChecked()) await box.uncheck({timeout: 1500});
        await page.waitForTimeout(400);
      } catch {}
    }
  }
  // sometimes a checkbox near text
  const owned = page.locator('label:has-text("Mes cartes") input[type=checkbox], input[type=checkbox]').first();
  if (await owned.count()) {
    try {
      if (await owned.isChecked()) await owned.uncheck({timeout: 1500});
    } catch {}
  }
  await clickText(page, ['Tout afficher']);
  await page.waitForTimeout(900);
}

async function captureCard(page, outFile) {
  const selectors = [
    'article.card:not(.mystery)',
    '.collection-grid article.card',
    '.collection-grid .card',
    '.v21-face',
    '.v19-face.v21-face',
    '.c-face .v21-face',
    '.a-collection-grid .v21-face',
    '[class*="card-grid"] .v21-face',
    '[class*="collection"] .v21-face',
  ];
  for (const sel of selectors) {
    const loc = page.locator(sel).first();
    const n = await loc.count();
    if (!n) continue;
    try {
      await loc.scrollIntoViewIfNeeded({timeout: 4000});
      await page.waitForTimeout(500);
      await loc.screenshot({path: outFile, type: 'png'});
      return {ok: true, selector: sel};
    } catch {}
  }
  await page.screenshot({path: outFile, type: 'png'});
  return {ok: false, selector: 'viewport-fallback'};
}

fs.mkdirSync(OUT_DIR, {recursive: true});
const results = [];
const servers = [];
const browser = await chromium.launch({headless: true, args: ['--no-sandbox']});

try {
  for (const v of VERSIONS) {
    const entry = {id: v.id, face: v.face, root: v.root, port: v.port, ok: false};
    if (!fs.existsSync(path.join(v.root, 'index.html'))) {
      entry.error = 'index.html missing';
      results.push(entry);
      continue;
    }
    try {
      servers.push(await startStatic(v.root, v.port));
    } catch (e) {
      entry.error = 'server: ' + e.message;
      results.push(entry);
      continue;
    }
    const context = await browser.newContext({viewport: {width: 1500, height: 960}});
    const page = await context.newPage();
    page.setDefaultTimeout(25000);
    const imgName = `${v.id}.png`;
    const imgPath = path.join(OUT_DIR, imgName);
    try {
      await page.goto(`http://127.0.0.1:${v.port}/`, {waitUntil: 'domcontentloaded', timeout: 60000});
      await page.waitForTimeout(1000);
      await prepareCatalog(page);
      const cap = await captureCard(page, imgPath);
      entry.ok = cap.ok;
      entry.selector = cap.selector;
      entry.image = imgName;
      await page.screenshot({path: path.join(OUT_DIR, `${v.id}_context.png`)});
      entry.context = `${v.id}_context.png`;
      if (!cap.ok) entry.note = 'fallback viewport (carte non isolée)';
    } catch (e) {
      entry.error = String(e.message || e);
      await page.screenshot({path: path.join(OUT_DIR, `${v.id}_error.png`)}).catch(() => {});
    }
    await context.close();
    results.push(entry);
    console.log(v.id, entry.ok ? 'CARD' : 'FALLBACK/FAIL', entry.selector || entry.error || '');
  }
} finally {
  await browser.close();
  for (const s of servers) try { s.close(); } catch {}
}

const cards = results.map((r) => {
  const img = r.image && fs.existsSync(path.join(OUT_DIR, r.image)) ? `KI_ARENA_GALERIE_CARTES/${r.image}` : '';
  const ctx = r.context && fs.existsSync(path.join(OUT_DIR, r.context)) ? `KI_ARENA_GALERIE_CARTES/${r.context}` : '';
  return `<article class="tile ${r.ok ? 'ok' : 'soft'}">
  <header><h2>${r.id}</h2><code>${r.face || '—'}</code></header>
  ${img ? `<img class="cardshot" src="${img}" alt="Carte ${r.id}">` : `<div class="missing">Indisponible</div>`}
  ${ctx ? `<details><summary>Contexte écran</summary><img src="${ctx}" alt="Contexte ${r.id}"></details>` : ''}
  <footer><small>${r.ok ? 'carte isolée' : (r.note || r.error || 'capture large')}</small></footer>
</article>`;
}).join('\n');

const html = `<!doctype html>
<html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>KI ARENA — Galerie cartes par version</title>
<style>
:root{--bg:#120c0e;--panel:#1c1418;--text:#f3ebe0;--muted:#b9a89c;--line:#6a4a48}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(900px 500px at 10% -10%,#4a151880,transparent),var(--bg);color:var(--text);font:15px/1.45 "Segoe UI",system-ui;padding:28px}
h1{font:700 32px/1.1 Georgia,serif;margin:0 0 8px}p{color:var(--muted);max-width:860px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:22px;margin-top:28px}
.tile{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px;display:flex;flex-direction:column;gap:12px}
.tile.ok{box-shadow:0 0 0 1px #c43b3b55}h2{margin:0;font:700 22px/1 Georgia,serif}
code{font-size:11px;color:#e8c9a8;word-break:break-all}
.cardshot{width:100%;max-width:220px;margin:0 auto;border-radius:10px;box-shadow:0 12px 30px #000a;background:#0a0608;object-fit:contain}
.missing{padding:40px 12px;text-align:center;color:#c99;border:1px dashed #754;border-radius:10px}
details{font-size:12px;color:var(--muted)}details img{width:100%;margin-top:8px;border-radius:8px;border:1px solid var(--line)}
footer small{color:#877;font-size:11px}
.legend{margin-top:14px;padding:12px 14px;border:1px solid var(--line);border-radius:10px;background:#181014;color:var(--muted)}
</style>
<h1>Galerie — 1 exemple de carte par version</h1>
<p>Captures live Collection (catalogue). Face in-game = tmpl33 / cardMarkup21 ; V40+ souvent <code>.card</code>.</p>
<div class="legend">Images : <code>Downloads\\KI_ARENA_GALERIE_CARTES\\</code> · Fichier : <code>Downloads\\KI_ARENA_GALERIE_CARTES_PAR_VERSION.html</code></div>
<div class="grid">${cards}</div>`;

fs.writeFileSync(GALLERY, html, 'utf8');
fs.writeFileSync(path.join(OUT_DIR, 'manifest.json'), JSON.stringify(results, null, 2), 'utf8');
console.log('Gallery:', GALLERY);
console.log('Isolated cards', results.filter((r) => r.ok).length, '/', results.length);
process.exit(0);
