import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import {walls} from './02-small-studies.mjs';

const read = name => JSON.parse(readFileSync(new URL(name, import.meta.url), 'utf8'));
const file = new URL('./research-root-delay-16-six-complete-check.json', import.meta.url);
const turns15 = read('./research-root-delay-15-js-6-crossings-corridor.json');
assert.equal(turns15.length, 1);
assert.equal(turns15[0].checkedWallSets, 361868);
assert.equal(turns15[0].availableWallSets, 361868);
assert.equal(turns15[0].witnesses.length, 0);

const traces = [];
for (const dir of [-1, 1]) {
  for (let first = 1; first <= 8; first++) {
    for (let second = first; second <= 8; second++) traces.push({dir, pivots: [first, second]});
  }
}
assert.equal(traces.length, 72);

function crosses(wall, from, to) {
  const low = Math.min(from, to);
  const row = Math.floor(low / 9);
  const file = low % 9;
  if (Math.abs(from - to) === 9) {
    return wall.horizontal && wall.row === row && wall.col <= file && file <= wall.col + 1;
  }
  return !wall.horizontal && wall.col === file && wall.row <= row && row <= wall.row + 1;
}

function verifyLowCounts() {
  let minRequired = Infinity;
  let maxHorizontal = 0;
  let maxVertical = 0;
  let maxGuard = 0;
  let guardTraces = 0;
  for (const trace of traces) {
    const demands = [];
    const path = [4];
    let file = 4;
    for (let rank = 1; rank <= 8; rank++) {
      let moved = false;
      for (const lateral of trace.pivots) {
        if (lateral !== rank) continue;
        file += trace.dir;
        path.push(9 * (rank - 1) + file);
        moved = true;
      }
      if (!moved && rank > 1) {
        demands.push({rank, left: file - 2, after: path.length - 1});
        demands.push({rank, left: file, after: path.length - 1});
      }
      path.push(rank * 9 + file);
    }
    assert.equal(path.length, 11);
    assert(demands.every(item => 0 <= item.left && item.left <= 6));
    minRequired = Math.min(minRequired, demands.length);
    const edges = path.slice(1).map((to, i) => [path[i], to]);
    for (const w of walls) {
      const count = demands.filter(({rank, left, after}) => {
        if (edges.slice(after).some(([a, b]) => crosses(w, a, b))) return false;
        const gap = w.row + 1;
        return w.horizontal
          ? gap === rank && w.col <= left + 2 && w.col + 1 >= left
          : Math.abs(gap - rank) <= 1 && left <= w.col && w.col < left + 2;
      }).length;
      if (w.horizontal) maxHorizontal = Math.max(maxHorizontal, count);
      else maxVertical = Math.max(maxVertical, count);
      if (['Hd8', 'He8'].includes(w.label) &&
          !edges.some(([a, b]) => crosses(w, a, b))) {
        maxGuard = Math.max(maxGuard, count);
        guardTraces++;
      }
    }
  }
  const upper = v => (6 - v) * maxHorizontal + v * maxVertical + maxGuard;
  assert(upper(0) < minRequired && upper(1) < minRequired);
  return {traces: traces.length, guardTraces, minRequired, maxHorizontal, maxVertical, maxGuard,
    zeroVerticalSupply: upper(0), oneVerticalSupply: upper(1)};
}

function replayResults(v, names) {
  let visited = 0, exactCalls = 0, visits = 0;
  for (const name of names) {
    const result = read('./research-root-delay-16-six-incidences-' + name + '.json');
    assert.equal(result.stock, 6);
    assert.equal(result.attackerVerticals, v);
    assert.equal(result.checkedGuardBoards, 246);
    assert.deepEqual(result.witnesses, []);
    assert.deepEqual(result.traceRange, [visited, visited + result.traces.length]);
    for (const {dir, pivots, exactCalls: calls, visits: states} of result.traces) {
      assert.deepEqual({dir, pivots}, traces[visited++]);
      assert(Number.isSafeInteger(calls) && calls >= 0 && Number.isSafeInteger(states) && states >= 0);
      exactCalls += calls;
      visits += states;
    }
  }
  assert.equal(visited, traces.length);
  return {verticals: v, traces: visited, exactCalls, visits};
}

const mid = [2, 3, 4].map(v => {
  const source = v === 2 ? './research-root-delay-16-six-two-vertical.json'
    : './research-root-delay-16-six-' + v + '-verticals.json';
  const result = read(source);
  assert.equal(result.mode, 'full replay');
  assert.equal(result.witness, null);
  if (v === 2) assert.equal(result.traces, 42);
  else {
    assert.equal(result.stock, 6);
    assert.equal(result.orientation, v);
    assert.deepEqual(result.verticalAnchorRange, [0, 65 - v]);
  }
  return {verticals: v, exactCalls: result.exactCalls, visits: result.searchVisits};
});
const high = [replayResults(5, ['5-0-6', '5-6-72']), replayResults(6, ['6'])];
const result = {attackerStock: 6, checkedBothMoveOrders: true, horizon: 16,
  turn15OneLateralLayoutCount: turns15[0].checkedWallSets, low: verifyLowCounts(),
  orientations: [...mid, ...high], additionalExactCalls: [...mid, ...high].reduce((a, r) => a + r.exactCalls, 0),
  additionalSearchVisits: [...mid, ...high].reduce((a, r) => a + r.visits, 0)};
writeFileSync(file, JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify(result, null, 2));
