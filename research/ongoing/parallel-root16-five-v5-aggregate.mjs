import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

// Generate pawn words independently by choosing three lateral step indices
// among the ten moves before the final upward crossing.
const expected = new Set();
for (let i = 0; i < 10; i++) {
  for (let j = i + 1; j < 10; j++) {
    for (let k = j + 1; k < 10; k++) {
      const ranks = [i + 1, j, k - 1];
      if (new Set(ranks).size < 2) continue;
      for (const a of [-1, 1]) for (const b of [-1, 1]) for (const c of [-1, 1]) {
        expected.add(JSON.stringify([ranks, [a,b,c]]));
      }
    }
  }
}
assert.equal(expected.size, 896);
const totals = {};
const rankCounts = [0,0,0,0];
for (const [start,end] of [[0,32], [32,896]]) {
  const name = './parallel-root16-five-v5-multirank-' + start + '-' + end + '.json';
  const batch = JSON.parse(readFileSync(new URL(name, import.meta.url)));
  assert.deepEqual(batch.traceRange, [start,end]);
  assert.equal(batch.traces.length, end-start);
  assert.equal(batch.witnesses.length, 0);
  assert.equal(batch.attackerVerticals, 5);
  assert.equal(batch.stock, 5);
  for (const t of batch.traces) {
    assert(expected.delete(JSON.stringify([t.pivots,t.dirs])));
    rankCounts[new Set(t.pivots).size]++;
    const survivors = t.inspected-t.prunedByGuard-t.prunedByStrip-t.prunedByGlobalStop;
    assert(t.exactCalls >= survivors && t.exactCalls <= 2*survivors);
    for (const [key,value] of Object.entries({...t,survivors})) {
      if (typeof value === 'number') totals[key] = (totals[key] ?? 0) + value;
    }
  }
}
assert.equal(expected.size, 0);
assert.deepEqual(rankCounts.slice(2), [448,448]);
console.log(JSON.stringify({rankCounts:rankCounts.slice(2), totals}, null, 2));
