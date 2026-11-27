import assert from 'node:assert/strict';
import {readdirSync, readFileSync, writeFileSync} from 'node:fs';

const folder = new URL('./', import.meta.url);
const read = name => JSON.parse(readFileSync(new URL(name, folder), 'utf8'));
const three = 'research-root-delay-15-js-0123.json';
const four = 'research-root-delay-15-js-4.json';
const six = 'research-root-delay-15-js-6-crossings-corridor.json';
const runs = [...read(three), ...read(four), ...read(six)];
assert.deepEqual(runs.map(row => row.stock), [0, 1, 2, 3, 4, 6]);
const numberOfSets = stock => {
  if (stock === 0) return 1;
  const suffix = stock === 6 ? '-corridor' : '';
  return read('research-root-delay-15-k' + stock + suffix + '.json').survivors;
};
for (const row of runs) {
  assert.equal(row.startIndex ?? 0, 0);
  assert.equal(row.checkedWallSets, numberOfSets(row.stock));
  assert.equal(row.witnesses.length, 0);
  assert(Number.isSafeInteger(row.expanded) && row.expanded > 0);
}
const numberOfSetsFive = numberOfSets(5);
const batchNames = readdirSync(folder).filter(name =>
  /^research-root-delay-15-js-5-crossings-\d+-100000\.json$/.test(name));
const batches = batchNames.map(name => {
  const [run] = read(name);
  assert.equal(run.stock, 5);
  assert.equal(run.availableWallSets, numberOfSetsFive);
  assert.equal(run.witnesses.length, 0);
  assert(Number.isSafeInteger(run.expanded) && run.expanded > 0);
  return {name, ...run};
}).sort((a, b) => a.startIndex - b.startIndex);
let coveredFive = 0;
let visitsFive = 0;
for (const batch of batches) {
  assert.equal(batch.startIndex, coveredFive);
  assert(batch.checkedWallSets > 0);
  coveredFive += batch.checkedWallSets;
  visitsFive += batch.expanded;
}
assert(coveredFive <= numberOfSetsFive);
const complete = coveredFive === numberOfSetsFive;
const rows = [...runs, {stock: 5, checkedWallSets: coveredFive, expanded: visitsFive, witnesses: []}]
  .sort((a, b) => a.stock - b.stock);
const summary = {
  complete,
  rows,
  verifiedSets: rows.reduce((sum, row) => sum + row.checkedWallSets, 0),
  searchedNodes: rows.reduce((sum, row) => sum + row.expanded, 0),
  uncoveredFiveWallSets: numberOfSetsFive - coveredFive,
  batches: batches.map(row => row.name),
};
if (complete) writeFileSync(new URL('./research-root-delay-15-results.json', folder),
  JSON.stringify(summary, null, 2) + '\n');
console.log(JSON.stringify(summary, null, 2));
