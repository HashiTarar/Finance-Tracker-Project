/** Browser integration test: actual SQLite API + working UI, no mock fetches. */
const { chromium } = require('playwright');
const { spawn } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const assert = require('node:assert/strict');

const root = path.resolve(__dirname, '..');
const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'finance-live-browser-'));
const port = 8789;
const base = 'http://127.0.0.1:' + port;
const server = spawn('python', ['scripts/start_dashboard.py', '--port', String(port), '--no-browser'], {
  cwd: root,
  env: { ...process.env, FINANCE_DB_PATH: path.join(temp, 'test.sqlite3'), FINANCE_API_TOKEN: '' },
  stdio: ['ignore', 'pipe', 'pipe']
});
let logs = '';
server.stdout.on('data', x => logs += x);
server.stderr.on('data', x => logs += x);
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));

async function main() {
  let browser;
  try {
    let ready = false;
    for (let i = 0; i < 80; i++) {
      try {
        const response = await fetch(base + '/api/health');
        if (response.ok) { ready = true; break; }
      } catch (_) {}
      if (server.exitCode !== null) throw new Error('Server exited: ' + logs);
      await delay(200);
    }
    if (!ready) throw new Error('Server did not start: ' + logs);
    browser = await chromium.launch({ headless:true, args:['--no-sandbox'] });
    const context = await browser.newContext();
    const first = await context.newPage();
    const second = await context.newPage();
    const url = base + '/dashboard/index.html';
    await Promise.all([first.goto(url, {waitUntil:'networkidle'}), second.goto(url, {waitUntil:'networkidle'})]);
    await first.waitForFunction(() => document.getElementById('live-indicator')?.textContent.includes('LIVE'), {timeout:30000});
    await second.waitForFunction(() => document.getElementById('live-indicator')?.textContent.includes('LIVE'), {timeout:30000});
    assert.equal((await (await fetch(base + '/api/snapshot')).json()).expenses.length, 1000);
    await first.locator('#live-date').fill('2026-12-14');
    await first.locator('#live-amount').fill('123.45');
    await first.locator('#live-category').selectOption('Groceries');
    await first.locator('#live-description').fill('LIVE BROWSER TEST EXPENSE');
    await first.locator('#live-merchant').fill('Test Merchant');
    await first.locator('#live-payment').selectOption('UPI');
    await first.locator('#live-save').click();
    await first.waitForFunction(() => document.getElementById('live-message')?.textContent.includes('added'), {timeout:15000});
    const added = (await (await fetch(base + '/api/snapshot')).json()).expenses;
    assert.equal(added.length,1001);
    assert.equal(added[added.length-1].amount,123.45);
    // The second tab must update its charts and transaction list automatically.
    await second.waitForFunction(() => document.getElementById('live-recent')?.textContent.includes('LIVE BROWSER TEST EXPENSE'), {timeout:12000});
    assert.ok((await second.locator('#insights').textContent()).includes('1001'));
    await first.locator('#live-search').fill('LIVE BROWSER TEST EXPENSE');
    await first.locator('#live-recent [data-edit]').first().click();
    await first.locator('#live-amount').fill('234.56');
    await first.locator('#live-save').click();
    await first.waitForFunction(() => document.getElementById('live-message')?.textContent.includes('updated'), {timeout:10000});
    const edited = (await (await fetch(base + '/api/snapshot')).json()).expenses;
    assert.equal(edited.at(-1).amount,234.56);
    await first.locator('#live-budget-month').fill('2026-12');
    await first.locator('#live-budget-category').selectOption('Groceries');
    await first.locator('#live-budget-amount').fill('5000.00');
    await first.locator('#live-budget-form button[type="submit"]').click();
    await first.waitForFunction(() => document.getElementById('live-message')?.textContent.includes('budget saved'), {timeout:10000});
    const budgets = (await (await fetch(base + '/api/snapshot')).json()).budgets;
    assert.ok(budgets.some(b => b.month_start==='2026-12-01' && b.category==='Groceries' && b.budget_amount===5000));
    first.once('dialog', dialog=>dialog.accept());
    await first.locator('#live-recent [data-delete]').first().click();
    await first.waitForFunction(() => document.getElementById('live-message')?.textContent.includes('deleted'), {timeout:10000});
    assert.equal((await (await fetch(base + '/api/snapshot')).json()).expenses.length,1000);
    assert.equal((await fetch(base+'/.env')).status,404);
    assert.equal((await fetch(base+'/api/health')).status,200);
    await first.screenshot({path:path.join(temp,'live_dashboard_verified.png'),fullPage:true});
    await context.close();
    console.log('PASS: browser live add -> sync tab -> edit -> budget -> delete -> 1000 records restored, assets protected');
  } finally {
    if (browser) await browser.close();
    server.kill('SIGTERM');
    if (fs.existsSync(temp)) fs.rmSync(temp, {recursive:true,force:true});
  }
}
main().catch(err=>{ console.error('LIVE BROWSER TEST FAILED:',err.stack||err,logs); process.exitCode=1; });
