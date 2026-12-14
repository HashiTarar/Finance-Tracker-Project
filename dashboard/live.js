/* Live Finance Manager: same-origin persistent API, no third-party assets. */
(function () {
  'use strict';
  const get = id => document.getElementById(id);
  const modes = { live: false, locked: false, token: '', busy: false, editId: null };
  try { modes.token = sessionStorage.getItem('finance_live_token') || ''; } catch (_) {}
  const root = document.createElement('section');
  root.className = 'panel';
  root.id = 'live-manager';
  root.style.marginBottom = '18px';
  root.innerHTML =
    '<div class="live-head"><div><h2 style="margin:0;font-size:18px">Live Expense Manager</h2>' +
    '<p class="live-note">Add, edit, delete and export transactions. Changes save automatically to your private database.</p></div>' +
    '<div><span id="live-indicator" class="live-indicator" role="status">Checking live database…</span> ' +
    '<button type="button" id="live-unlock" style="display:none">Unlock private database</button></div></div>' +
    '<div id="live-edit-area" class="live-edit-area">' +
    '<form id="live-expense-form" autocomplete="off"><h3 id="live-form-title">Add a transaction</h3>' +
    '<div class="live-form-grid">' +
    '<label>Date<input id="live-date" type="date" required></label>' +
    '<label>Amount (₹)<input id="live-amount" type="number" min=".01" max="10000000" step=".01" required placeholder="250.00"></label>' +
    '<label>Type<select id="live-type"><option>Expense</option><option>Refund</option></select></label>' +
    '<label>Category<select id="live-category" required></select></label>' +
    '<label>Description<input id="live-description" required maxlength="120" placeholder="Groceries"></label>' +
    '<label>Merchant (optional)<input id="live-merchant" maxlength="120" placeholder="Shop / supplier"></label>' +
    '<label>Payment method<select id="live-payment" required></select></label>' +
    '</div><div class="live-actions"><button class="live-primary" type="submit" id="live-save">Add transaction</button>' +
    '<button type="button" id="live-clear">Clear form</button>' +
    '<button type="button" id="live-export-expenses">Export expenses CSV</button>' +
    '<button type="button" id="live-export-budgets">Export budgets CSV</button></div></form>' +
    '<form id="live-budget-form"><h3>Update monthly budget</h3><div class="live-form-grid">' +
    '<label>Month<input type="month" id="live-budget-month" required value="2026-01"></label>' +
    '<label>Category<select id="live-budget-category" required></select></label>' +
    '<label>Budget amount (₹)<input id="live-budget-amount" type="number" min="0" max="10000000" step=".01" required></label>' +
    '</div><div class="live-actions"><button type="submit" class="live-primary">Save budget</button></div></form>' +
    '<h3>Find and manage transactions</h3>' +
    '<label class="live-search-label">Search date, description, category or merchant ' +
    '<input id="live-search" maxlength="120" placeholder="Search your transactions"></label>' +
    '<div class="scroll"><table><thead><tr><th>Date</th><th>Description</th><th>Category</th>' +
    '<th class="n">Amount</th><th>Type</th><th>Actions</th></tr></thead><tbody id="live-recent"></tbody></table></div>' +
    '<p class="live-note">Showing the latest 30 matching entries. Search to find earlier transactions. ' +
    'The SQLite database is separate from the fixed synthetic CSV data and original Power BI report.</p></div>' +
    '<p id="live-message" aria-live="polite" role="status"></p>';
  const stylesheet = document.createElement('style');
  stylesheet.textContent =
    '.live-head{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px}' +
    '.live-note{font-size:12px;color:#92b5c9;line-height:1.6;margin:7px 0 15px}' +
    '.live-indicator{display:inline-block;padding:9px 13px;border-radius:25px;border:1px solid #355675;background:#142b42;font-size:12px;color:#c9dbef}' +
    '.live-indicator.on{background:#154537;border-color:#287a68;color:#92f9d4}' +
    '.live-indicator.locked{background:#403315;color:#ffe09b}' +
    '.live-form-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}' +
    '.live-form-grid label,.live-search-label{display:flex;flex-direction:column;gap:7px;font-size:12px;color:#b8cede}' +
    '.live-form-grid input,.live-form-grid select,.live-search-label input{background:#122b44;color:#eaf6fc;border:1px solid #355878;border-radius:9px;padding:10px;font:inherit;width:100%}' +
    '.live-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}' +
    '.live-primary{background:#146f7c;color:#fff;border-color:#279fb3;font-weight:700}' +
    '#live-manager h3{font-size:14px;color:#d9f2ff;margin:17px 0 12px}' +
    '#live-budget-form{border-top:1px solid #234258;margin-top:22px;padding-top:6px}' +
    '#live-search{max-width:450px;margin-bottom:12px}' +
    '#live-message{font-size:12px;color:#6be0bf;min-height:18px}' +
    '#live-recent button{padding:6px 9px;margin:2px;font-size:11px}' +
    '#live-recent button.delete{border-color:#6e3549;color:#ffa3b2}' +
    '.live-edit-area.disabled{opacity:.52;pointer-events:none}' +
    '@media(max-width:900px){.live-form-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}' +
    '@media(max-width:500px){.live-form-grid{grid-template-columns:1fr}}';
  document.head.appendChild(stylesheet);
  get('notice').insertAdjacentElement('afterend', root);

  const today = () => {
    const d = new Date();
    return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  };
  const message = (txt, error = false) => {
    const el = get('live-message');
    el.textContent = txt;
    el.style.color = error ? '#ff9eb1' : '#6be0bf';
  };
  const tokenHeader = () => modes.token ? { 'X-Finance-Token': modes.token } : {};
  async function api(route, opts = {}) {
    const response = await fetch(route, {
      cache: 'no-store', ...opts, headers: { ...tokenHeader(), ...(opts.headers || {}) }
    });
    const info = await response.json().catch(() => { throw new Error('Server did not return valid JSON'); });
    if (!response.ok) throw new Error(info.error || ('HTTP ' + response.status));
    return info;
  }
  function toggleLive(active, locked = false) {
    modes.live = active;
    modes.locked = locked;
    const el = get('live-indicator');
    el.className = 'live-indicator' + (active ? ' on' : locked ? ' locked' : '');
    el.textContent = active ? '● LIVE · Saved in SQLite' :
      locked ? '● Private database locked · Sample preview' : '● Read-only sample preview';
    get('live-unlock').style.display = locked ? '' : 'none';
    const area = get('live-edit-area');
    area.classList.toggle('disabled', !active);
    area.querySelectorAll('input,select,button').forEach(input => { input.disabled = !active; });
  }
  function refill(id, options) {
    const select = get(id), chosen = select.value;
    select.replaceChildren();
    for (const item of options) select.add(new Option(item, item));
    if (options.includes(chosen)) select.value = chosen;
  }
  function refreshSelectors() {
    const cats = [...new Set(state.budgets.map(x => x.category))].sort();
    const payments = [...new Set([...state.expenses.map(x => x.payment_method),
      'UPI', 'Cash', 'Debit Card', 'Credit Card', 'Net Banking'])].sort();
    refill('live-category', cats);
    refill('live-budget-category', cats);
    refill('live-payment', payments);
    const allMonths = [...new Set([...state.expenses.map(x => x.month),
      ...state.budgets.map(x => x.month)])].sort();
    months = allMonths;
    for (const [id, data, prop, empty] of [
      ['month', allMonths.map(x => ({ value:x })), 'value', 'All months'],
      ['category', cats.map(x => ({ value:x })), 'value', 'All categories'],
      ['payment', payments.map(x => ({ value:x })), 'value', 'All methods']
    ]) {
      const select = get(id), original = select.value;
      select.replaceChildren(new Option(empty, ''));
      for (const value of data) select.add(new Option(value[prop], value[prop]));
      if (data.some(x => x[prop] === original)) select.value = original;
    }
  }
  function showRecords() {
    const q = get('live-search').value.toLowerCase().trim();
    const entries = [...state.expenses].reverse().filter(x => {
      return !q || [x.transaction_date, x.description, x.merchant, x.category, x.payment_method,
        x.transaction_id].some(v => String(v).toLowerCase().includes(q));
    }).slice(0, 30);
    const body = get('live-recent');
    body.innerHTML = entries.map(x =>
      '<tr><td>' + esc(x.transaction_date) + '</td><td>' + esc(x.description) + '</td>' +
      '<td>' + esc(x.category) + '</td><td class="n">' + money(x.amount) + '</td>' +
      '<td>' + esc(x.transaction_type) + '</td><td>' +
      '<button type="button" data-edit="' + x.transaction_id + '">Edit</button>' +
      '<button type="button" class="delete" data-delete="' + x.transaction_id + '">Delete</button>' +
      '</td></tr>').join('');
    if (!entries.length) body.innerHTML = '<tr><td colspan="6">No matching transactions</td></tr>';
  }
  function updateFromSnapshot(data) {
    state.expenses = data.expenses.map(x => ({
      ...x, amount: +x.amount, net: +x.net_amount, month: x.month_start.slice(0, 7)
    }));
    state.budgets = data.budgets.map(x => ({
      ...x, budget_amount: +x.budget_amount, month: x.month_start.slice(0, 7)
    }));
    state.liveVersion = data.version;
    refreshSelectors();
    render();
    showRecords();
    toggleLive(true);
  }
  async function refresh() { updateFromSnapshot(await api('/api/snapshot')); }
  function resetEntry() {
    get('live-expense-form').reset();
    modes.editId = null;
    get('live-form-title').textContent = 'Add a transaction';
    get('live-save').textContent = 'Add transaction';
    get('live-date').value = today();
  }
  async function init() {
    resetEntry();
    toggleLive(false);
    let health;
    try { health = await api('/api/health'); } catch (_) {
      message('Using the static sample dashboard. Run start_dashboard.bat to enable live editing.');
      return;
    }
    if (health.mode !== 'live') return;
    try {
      await refresh();
      message('Live database connected. Edits update automatically in other tabs.');
    } catch (err) {
      toggleLive(false, !!health.requires_token);
      message('Live database: ' + err.message, true);
    }
  }
  get('live-unlock').addEventListener('click', async () => {
    const token = window.prompt('Enter your private FINANCE_API_TOKEN from the hosting settings:');
    if (!token) return;
    modes.token = token;
    try {
      await refresh();
      try { sessionStorage.setItem('finance_live_token', token); } catch (_) {}
      message('Private live database unlocked.');
    } catch (err) {
      modes.token = '';
      try { sessionStorage.removeItem('finance_live_token'); } catch (_) {}
      message('Unlock failed: ' + err.message, true);
    }
  });
  get('live-expense-form').addEventListener('submit', async event => {
    event.preventDefault();
    if (!modes.live || modes.busy) return;
    const payload = {
      transaction_date: get('live-date').value, amount: get('live-amount').value,
      transaction_type: get('live-type').value, category: get('live-category').value,
      description: get('live-description').value, merchant: get('live-merchant').value,
      payment_method: get('live-payment').value
    };
    modes.busy = true;
    try {
      await api(modes.editId ? '/api/expenses/' + modes.editId : '/api/expenses', {
        method: modes.editId ? 'PUT' : 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      await refresh();
      const edited = !!modes.editId;
      resetEntry();
      message(edited ? 'Transaction updated.' : 'Transaction added and saved.');
    } catch (err) { message('Save failed: ' + err.message, true); }
    finally { modes.busy = false; }
  });
  get('live-clear').addEventListener('click', () => { resetEntry(); message('Form cleared.'); });
  get('live-search').addEventListener('input', showRecords);
  get('live-recent').addEventListener('click', async event => {
    const edit = event.target.closest('[data-edit]');
    const del = event.target.closest('[data-delete]');
    const id = Number((edit || del)?.dataset[edit ? 'edit' : 'delete']);
    if (!id || !modes.live || modes.busy) return;
    const row = state.expenses.find(x => x.transaction_id === id);
    if (!row) return;
    if (edit) {
      modes.editId = id;
      get('live-date').value = row.transaction_date;
      get('live-amount').value = row.amount;
      get('live-type').value = row.transaction_type;
      get('live-category').value = row.category;
      get('live-description').value = row.description;
      get('live-merchant').value = row.merchant;
      get('live-payment').value = row.payment_method;
      get('live-form-title').textContent = 'Edit transaction #' + id;
      get('live-save').textContent = 'Save changes';
      root.scrollIntoView({ behavior:'smooth' });
      message('Editing transaction #' + id);
      return;
    }
    if (!window.confirm('Delete transaction #' + id + ' from your private database?')) return;
    modes.busy = true;
    try {
      await api('/api/expenses/' + id, { method: 'DELETE' });
      await refresh();
      message('Transaction deleted.');
    } catch (err) { message('Delete failed: ' + err.message, true); }
    finally { modes.busy = false; }
  });
  get('live-budget-form').addEventListener('submit', async event => {
    event.preventDefault();
    if (!modes.live || modes.busy) return;
    modes.busy = true;
    try {
      await api('/api/budgets', {
        method: 'PUT', headers: { 'Content-Type':'application/json' },
        body: JSON.stringify({
          month_start: get('live-budget-month').value + '-01',
          category: get('live-budget-category').value,
          budget_amount: get('live-budget-amount').value
        })
      });
      await refresh();
      message('Monthly category budget saved.');
    } catch (err) { message('Budget update failed: ' + err.message, true); }
    finally { modes.busy = false; }
  });
  for (const [btn, route, filename] of [
    ['live-export-expenses','/api/export/expenses.csv','finance_live_expenses.csv'],
    ['live-export-budgets','/api/export/budgets.csv','finance_live_budgets.csv']
  ]) {
    get(btn).addEventListener('click', async () => {
      if (!modes.live) return;
      try {
        const response = await fetch(route, { headers: tokenHeader(), cache:'no-store' });
        if (!response.ok) throw new Error('HTTP ' + response.status);
        const url = URL.createObjectURL(await response.blob()), anchor = document.createElement('a');
        anchor.href = url; anchor.download = filename; document.body.append(anchor);
        anchor.click(); anchor.remove();
        setTimeout(() => URL.revokeObjectURL(url), 3000);
        message('Exported ' + filename);
      } catch (err) { message('Export failed: ' + err.message, true); }
    });
  }
  setInterval(async () => {
    if (!modes.live || modes.busy || document.hidden) return;
    try {
      const info = await api('/api/changes');
      if (info.version !== state.liveVersion) {
        await refresh();
        message('Updated automatically from the database.');
      }
    } catch (err) { message('Connection lost; retrying. ' + err.message, true); }
  }, 3500);
  // The legacy dashboard loads its baseline CSV asynchronously. Do not let
  // that initial fetch replace the subsequently loaded authoritative DB rows.
  (async () => {
    for (let i = 0; i < 80 && get('kpis').querySelectorAll('.stat').length !== 5; i++) {
      await new Promise(resolve => setTimeout(resolve, 100));
    }
    await init();
  })().catch(error => message('Live module failed: ' + error.message, true));
})();
