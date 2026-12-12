/** Capture genuine running browser dashboard screenshots and short preview video. */
const { chromium } = require('playwright');
const { spawn } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const out = path.join(root, 'screenshots');
fs.mkdirSync(out, { recursive: true });
const server = spawn('python', ['-m', 'http.server', '8765', '--bind', '127.0.0.1'], {
  cwd: root,
  stdio: ['ignore', 'pipe', 'pipe'],
});
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
async function run() {
  let browser;
  try {
    let ready = false;
    for (let i = 0; i < 30; i++) {
      try {
        const response = await fetch('http://127.0.0.1:8765/dashboard/index.html');
        if (response.ok) { ready = true; break; }
      } catch (_) { }
      await delay(300);
    }
    if (!ready) throw new Error('HTTP server did not start');

    browser = await chromium.launch({ headless: true, args: ['--no-sandbox'] });
    const context = await browser.newContext({
      viewport: { width: 1366, height: 768 },
      recordVideo: { dir: out, size: { width: 1366, height: 768 } },
    });
    const page = await context.newPage();
    await page.goto('http://127.0.0.1:8765/dashboard/index.html', { waitUntil: 'networkidle' });
    await page.waitForFunction(() => document.querySelectorAll('#kpis .stat').length === 5, { timeout: 20000 });
    await page.screenshot({ path: path.join(out, 'financial_overview.png'), fullPage: true });
    await delay(5000);

    await page.click('button[data-page="analysis"]');
    await delay(700);
    await page.screenshot({ path: path.join(out, 'expense_analysis.png'), fullPage: true });
    await delay(5000);
    await page.selectOption('#month', '2026-05');
    await delay(1000);
    await page.screenshot({ path: path.join(out, 'expense_analysis_filtered.png'), fullPage: true });
    await delay(5000);

    await page.click('button[data-page="budgets"]');
    await delay(700);
    await page.screenshot({ path: path.join(out, 'budget_monitoring.png'), fullPage: true });
    await delay(5000);

    const video = page.video();
    await context.close();
    const recorded = await video.path();
    const dest = path.join(out, 'dashboard_demo.webm');
    fs.renameSync(recorded, dest);
    console.log('Captured three dashboard pages, filtered view and browser recording:', dest);
  } finally {
    if (browser) await browser.close();
    server.kill('SIGTERM');
  }
}
run().catch(e => { console.error(e); process.exitCode = 1; server.kill('SIGTERM'); });
