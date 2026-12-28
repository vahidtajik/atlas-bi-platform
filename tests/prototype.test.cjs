const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const html = fs.readFileSync(path.join(__dirname, '../prototypes/Atlas-BI-01.html'), 'utf8');
function page() {
  const elements = Object.fromEntries([...html.matchAll(/id="([^"]+)"/g)].map(([,id]) =>
    [id, {setAttribute(name,value){this[name]=value;}}]));
  elements.cat.value = '-1';
  vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],
    {document:{getElementById:id=>elements[id]}}, {timeout:2000});
  return elements;
}
const metrics = e => [...e.cards.innerHTML.matchAll(/class="num">([^<]+)/g)].map(m=>m[1]);
test('Overall values and gross profit chart', () => {
  const e=page();
  assert.deepEqual(metrics(e),['۱۲۰','۲۱','۱۷٫۵٪','۲۵٪']);
  assert.match(e.chart.innerHTML,/>۷۰</);
  e.p.onclick();
  assert.match(e.chart.innerHTML,/>۱۶</);
  assert.equal(e.p['aria-pressed'],true);
  e.s.onclick();
  assert.match(e.chart.innerHTML,/>۷۰</);
});
test('Category filters and reset', () => {
  const e=page();
  for (const [k,v] of [['0',['۳۰','۶','۲۰٪']],['1',['۲۰','۸','۴۰٪']],['2',['۷۰','۷','۱۰٪']],['-1',['۱۲۰','۲۱','۱۷٫۵٪']]]) {
    e.cat.value=k;
    e.cat.onchange();
    assert.deepEqual(metrics(e).slice(0,3),v);
  }
});
