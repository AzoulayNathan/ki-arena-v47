/**
 * KI ARENA V44 smoke QA — desktop viewports, resilient selectors.
 * Starts (or reuses) local server at http://127.0.0.1:4444
 */
import fs from 'fs';
import path from 'path';
import {spawn} from 'child_process';
import {chromium} from 'playwright';
import {fileURLToPath} from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(__dirname, '..');
const outDir = path.join(root, 'data', 'REPORTS_V44', 'playwright');
const reportPath = path.join(root, 'data', 'REPORTS_V44', 'playwright-report.md');
const jsonPath = path.join(root, 'data', 'REPORTS_V44', 'playwright-report.json');
const PORT = process.env.PORT || process.env.KI_ARENA_QA_PORT || '4444';
const BASE = process.env.KI_ARENA_URL || `http://127.0.0.1:${PORT}`;
const VIEWPORTS = [
  {name: '1920x1080', width: 1920, height: 1080},
  {name: '1440x900', width: 1440, height: 900},
  {name: '1366x768', width: 1366, height: 768},
];

fs.mkdirSync(outDir, {recursive: true});

async function waitForServer(url, ms = 20000) {
  const start = Date.now();
  while (Date.now() - start < ms) {
    try {
      const res = await fetch(url, {redirect: 'manual'});
      if (res.ok || res.status === 304) return true;
    } catch {}
    await new Promise((r) => setTimeout(r, 400));
  }
  return false;
}

async function ensureServer() {
  if (await waitForServer(BASE, 1200)) return {child: null, owned: false};
  const child = spawn(process.execPath, ['scripts/local-server-v19.mjs'], {
    cwd: root,
    env: {...process.env, PORT},
    stdio: ['ignore', 'ignore', 'pipe'],
    windowsHide: true,
  });
  let boot = '';
  child.stderr.on('data', (d) => (boot += d));
  const ok = await waitForServer(BASE, 25000);
  if (!ok) {
    try {
      child.kill();
    } catch {}
    throw new Error('Server failed to start on ' + BASE + '\n' + boot);
  }
  return {child, owned: true};
}

async function clickFirst(page, selectors, label) {
  for (const sel of selectors) {
    const loc = page.locator(sel).first();
    if (await loc.count()) {
      try {
        await loc.click({timeout: 2500});
        return sel;
      } catch {}
    }
  }
  throw new Error('No clickable selector for ' + label + ': ' + selectors.join(' | '));
}

async function walkFlow(page, tag, steps) {
  const shot = async (name) => {
    const file = path.join(outDir, `${tag}-${name}.png`);
    await page.screenshot({path: file, fullPage: true});
    steps.push({step: name, screenshot: path.relative(root, file).replace(/\\/g, '/'), ok: true});
  };

  await page.goto(BASE + '/', {waitUntil: 'domcontentloaded', timeout: 45000});
  await page.waitForFunction(() => globalThis.KI40 || document.querySelector('#app')?.childElementCount > 0, null, {
    timeout: 25000,
  });
  await shot('01-home');

  await clickFirst(page, ['[data-action="page"][data-page="worlds"]', 'button:has-text("Univers")', 'text=Univers'], 'worlds');
  await page.waitForTimeout(250);
  await shot('02-worlds');

  await clickFirst(page, ['[data-action="page"][data-page="modes"]', 'button:has-text("Modes")', 'text=Modes'], 'modes');
  await page.waitForTimeout(250);
  await shot('03-modes');

  let reached = 'modes';
  try {
    await clickFirst(
      page,
      [
        '[data-action="start-mode"][data-mode="solo"]',
        '[data-action="mode-preview"][data-mode="solo"]',
        'button:has-text("Solo")',
        'button:has-text("Aventure")',
      ],
      'solo'
    );
    await page.waitForTimeout(350);
    // If preview selected solo, click start
    const startSolo = page.locator('[data-action="start-mode"][data-mode="solo"]').first();
    if (await startSolo.count()) await startSolo.click({timeout: 2000}).catch(() => {});
    await page.waitForTimeout(300);
    await shot('04-solo-or-setup');
    reached = 'setup';

    const newRun = page.locator('[data-action="new-run"]').first();
    if (await newRun.count()) {
      await newRun.click({timeout: 2500});
      await page.waitForTimeout(450);
      await shot('05-run-start');
      reached = 'run';
    }

    // Complete draft picks until map (up to 12)
    for (let i = 0; i < 12; i++) {
      const mapCheck = page.locator('[data-action="node"], .map-scroll, .map-scene').first();
      if (await mapCheck.count()) break;
      const choose = page.locator('[data-action="draft-choose"]').first();
      const offer = page.locator('[data-action="offer"]').first();
      if (!(await choose.count()) && !(await offer.count())) break;
      if (await offer.count()) await offer.click({timeout: 1200}).catch(() => {});
      if (await choose.count()) {
        await choose.click({timeout: 2500}).catch(() => {});
        reached = 'draft';
        await page.locator('.pick-reveal').waitFor({state: 'detached', timeout: 3200}).catch(() => {});
        await page.waitForTimeout(200);
      } else break;
    }
    if (reached === 'draft' || (await page.locator('[data-action="draft-choose"], .draft-layout').count())) {
      await shot('06-draft');
      if (reached !== 'map') reached = 'draft';
    }

    const mapNode = page.locator('[data-action="node"]').first();
    const mapScene = page.locator('.map-scroll, .map-scene').first();
    if ((await mapNode.count()) || (await mapScene.count())) {
      await shot('07-map');
      reached = 'map';
      if (await mapNode.count()) {
        await mapNode.click({timeout: 2500}).catch(() => {});
        await page.waitForTimeout(400);
        await shot('08-after-node');
      }
    }
  } catch (err) {
    steps.push({step: 'solo-walk', ok: false, error: String(err.message || err), reached});
  }

  return {reached, steps};
}

const results = {base: BASE, viewports: [], errors: [], startedAt: new Date().toISOString()};
let server;

try {
  server = await ensureServer();
  const browser = await chromium.launch({headless: true, args: ['--no-sandbox']});

  for (const vp of VIEWPORTS) {
    if (!(await waitForServer(BASE, 4000))) {
      if (server?.owned && server.child) {
        try {
          server.child.kill();
        } catch {}
      }
      server = await ensureServer();
    }
    const page = await browser.newPage({viewport: {width: vp.width, height: vp.height}});
    const pageErrors = [];
    page.on('pageerror', (e) => pageErrors.push(e.message));
    const steps = [];
    let reached = 'unknown';
    try {
      ({reached} = await walkFlow(page, vp.name, steps));
      results.viewports.push({viewport: vp.name, reached, ok: true, steps, pageErrors});
    } catch (err) {
      results.viewports.push({
        viewport: vp.name,
        reached,
        ok: false,
        error: String(err.message || err),
        steps,
        pageErrors,
      });
      results.errors.push(`${vp.name}: ${err.message || err}`);
      await page.screenshot({path: path.join(outDir, `${vp.name}-ERROR.png`)}).catch(() => {});
    } finally {
      await page.close();
    }
  }

  await browser.close();
} catch (err) {
  results.errors.push(String(err.message || err));
} finally {
  if (server?.owned && server.child) {
    try {
      server.child.kill();
    } catch {}
  }
}

results.finishedAt = new Date().toISOString();
results.ok = results.errors.length === 0 && results.viewports.length === VIEWPORTS.length && results.viewports.every((v) => v.ok);

const md = [
  '# KI ARENA V44 — Playwright smoke report',
  '',
  `- Base: ${BASE}`,
  `- OK: **${results.ok}**`,
  `- Started: ${results.startedAt}`,
  `- Finished: ${results.finishedAt}`,
  '',
  '## Viewports',
  ...results.viewports.flatMap((v) => [
    `### ${v.viewport}`,
    `- reached: \`${v.reached}\``,
    `- ok: ${v.ok}`,
    v.error ? `- error: ${v.error}` : '',
    v.pageErrors?.length ? `- pageErrors: ${v.pageErrors.join(' | ')}` : '',
    `- steps: ${v.steps?.length || 0}`,
    ...(v.steps || []).map(
      (s) => `  - ${s.step}${s.screenshot ? ` → \`${s.screenshot}\`` : ''}${s.ok === false ? ' (failed)' : ''}`
    ),
    '',
  ]),
  results.errors.length ? '## Errors\n' + results.errors.map((e) => `- ${e}`).join('\n') : '',
  '',
].join('\n');

fs.writeFileSync(jsonPath, JSON.stringify(results, null, 2));
fs.writeFileSync(reportPath, md);
console.log(
  JSON.stringify(
    {
      ok: results.ok,
      viewports: results.viewports.map((v) => ({v: v.viewport, reached: v.reached, ok: v.ok})),
      errors: results.errors,
    },
    null,
    2
  )
);
process.exit(results.ok ? 0 : 1);
