// Synthetic examples only. Credits already have their economic sign.
const test = require('node:test');
const assert = require('node:assert/strict');

const sum = rows => rows.reduce((total, row) => total + row.amount, 0);
function summarize(rows) {
  const sales = rows.filter(row => !row.credit);
  const count = new Set(sales.map(row => row.id)).size;
  return [sum(rows), count, count ? sum(sales) / count : null];
}

test('Invoice lines, product filter and separate credit notes', () => {
  const invoice = [{id: 1, amount: 60}, {id: 1, amount: 40}];
  const credit = {id: 2, amount: -10, credit: true};
  assert.deepEqual(summarize([...invoice, credit]), [90, 1, 100]);
  assert.deepEqual(summarize([invoice[0]]), [60, 1, 60]);
  assert.deepEqual(summarize([...invoice, {...credit, amount: -100}]), [0, 1, 100]);
  assert.deepEqual(summarize([credit]), [-10, 0, null]);
});

test('Monthly growth needs a positive base and two known totals', () => {
  const growth = (before, after) => before > 0 && after != null
    ? (after - before) / before : null;
  assert.equal(growth(100, 120), 0.2);
  assert.equal(growth(100, 0), -1);
  assert.equal(growth(100, null), null);
  for (const base of [null, 0, -10]) assert.equal(growth(base, 120), null);
});

test('Weighted margin, profit contributions and hypothetical target', () => {
  const margin = (profit, sales) => sales > 0 && profit != null ? profit / sales : null;
  assert.equal(margin(null, 90), null);
  assert.equal(margin(0, 0), null);
  assert.equal(margin(-2, -10), null);
  const before = 16 + 3 + 6;
  const after = 8 + 7 + 6;
  const sales = 20 + 70 + 30;
  assert.equal(margin(before, 40 + 30 + 30), 0.25);
  assert.equal(margin(after, sales), 0.175);
  assert.equal(after - before, -8 + 4 + 0);
  assert.equal(sales * 0.25 - after, 9);
});
