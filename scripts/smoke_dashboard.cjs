// Lightweight dashboard and dataset smoke test; uses built-in Node.js modules.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root,'dashboard/index.html'),'utf8');
const blocks = [...html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)];
assert.equal(blocks.length,1,'One embedded dashboard script expected');
new vm.Script(blocks[0][1],{filename:'dashboard.js'});
for (const part of ['overview','analysis','budgets']) assert(html.includes('id="'+part+'"'));
for (const part of ['../data/clean/expenses_clean.csv','../data/clean/monthly_budgets_clean.csv']) assert(html.includes(part));
const lines = fs.readFileSync(path.join(root,'data/clean/expenses_clean.csv'),'utf8').trim().split(/\r?\n/);
const header=lines[0].split(',');
const index=Object.fromEntries(header.map((x,i)=>[x,i]));
assert.equal(lines.length-1,1000);
let gross=0,refund=0;
for(const row of lines.slice(1)){const p=row.split(',');const amount=Number(p[index.amount]);if(p[index.transaction_type]==='Expense')gross+=amount;else refund+=amount;}
const net=Number((gross-refund).toFixed(2));
const k=JSON.parse(fs.readFileSync(path.join(root,'reports/kpis.json'),'utf8'));
assert.equal(net,k.net_expenses,'KPI sum matches clean transactions');
assert.equal(Number(gross.toFixed(2)),k.gross_expenses);
const bud=fs.readFileSync(path.join(root,'data/clean/monthly_budgets_clean.csv'),'utf8').trim().split(/\r?\n/);
assert.equal(bud.length-1,132);
console.log('Dashboard JavaScript syntax, data references, 3 pages, KPIs and 132 allocations: PASS');
