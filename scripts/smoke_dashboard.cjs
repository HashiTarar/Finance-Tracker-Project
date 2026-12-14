// Lightweight dashboard and dataset smoke test; uses built-in Node.js modules.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root,'dashboard/index.html'),'utf8');
const blocks = [...html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)].filter(x=>x[1].trim());
assert.equal(blocks.length,1,'One embedded dashboard script expected');
assert.match(html, /<script src="\/dashboard\/live\.js" defer><\/script>/, 'Live editor script must load');
new vm.Script(fs.readFileSync(path.join(root,'dashboard/live.js'),'utf8'),{filename:'dashboard/live.js'});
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


// Execute pure rendering helpers rather than testing syntax alone.
const script=blocks[0][1].replace(/\bmain\(\);\s*$/, '');
const ctx=vm.createContext({Intl, console});
vm.runInContext(script,ctx);
assert.equal(vm.runInContext('budgetStatus(1,0)[0]',ctx),'Over Budget');
assert.equal(vm.runInContext('budgetStatus(90,100)[0]',ctx),'Approaching Limit');
assert.equal(vm.runInContext('budgetStatus(101,100)[0]',ctx),'Over Budget');
assert.equal(vm.runInContext('budgetStatus(1,null)[0]',ctx),'No Budget Assigned');
const line=vm.runInContext("lineChart(new Map([['2026-01',-90],['2026-02',100]]))",ctx);
assert.match(line,/<svg/);
assert.ok(!line.includes('NaN') && !line.includes('height="-'),'Line chart must support negative month values');
const bars=vm.runInContext("barChart([['Refund-heavy',-90],['Regular',100]])",ctx);
assert.ok(bars.includes('#ff738e') && !bars.includes('width="-'),'Bar chart must visibly support negative net values');
const comparison=vm.runInContext("comparisonChart(new Map([['2026-01',-80]]),new Map([['2026-01',100]]))",ctx);
assert.ok(!comparison.includes('height="-'),'Budget comparison must support negative net months');
const sampleCSV = ['id,description','1,"merchant, cafe"','2,"new ""quote"""'].join(String.fromCharCode(10));
const decodedCSV = vm.runInContext('parseCSV(' + JSON.stringify(sampleCSV) + ')',ctx);
assert.equal(decodedCSV[1].description,'new "quote"');
console.log('Dashboard pure-function edge cases: PASS');
