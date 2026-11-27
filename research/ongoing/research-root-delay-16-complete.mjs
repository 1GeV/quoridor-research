import assert from 'node:assert/strict';
import {readFileSync, readdirSync, renameSync, writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';

const directory = new URL('./', import.meta.url);
const readText = name => readFileSync(new URL(name, directory), 'utf8');
const read = name => JSON.parse(readText(name + '.json'));
const readLines = name => readText(name + '.jsonl').trim().split(/\r?\n/).map(line => JSON.parse(line));
const expected = [];
for (let i = 1; i <= 8; i++) {
  for (let j = i; j <= 8; j++) {
    for (let k = j; k <= 8; k++) {
      if (i === k) continue;
      for (let mask = 0; mask < 8; mask++) {
        expected.push({pivots: [i, j, k], dirs: [0, 1, 2].map(bit => mask & (1 << bit) ? 1 : -1)});
      }
    }
  }
}
assert.equal(expected.length, 896);
assert.equal(expected.filter(trace => new Set(trace.pivots).size === 2).length, 448);

const files = readdirSync(fileURLToPath(directory));
function verifyMultirank(verticals) {
  const matching = files.filter(name => new RegExp(
    '^parallel-root16-five-v' + verticals + '-multirank-[0-9]+-[0-9]+[.]json$').test(name));
  const seen = new Set();
  const counterexamples = [];
  const result = {verticals, paths: matching, checkedTraces: 0, counterexamples,
    exactCalls: 0, auditCalls: 0, repairCalls: 0};
  for (const name of matching) {
    const source = JSON.parse(readText(name));
    assert.equal(source.stock, 5);
    assert.equal(source.attackerVerticals, verticals);
    assert.equal(source.checkedGuardBoards, 246);
    const [start, end] = source.traceRange;
    assert(Number.isInteger(start) && Number.isInteger(end) && 0 <= start && start < end && end <= 896);
    assert.equal(name, 'parallel-root16-five-v' + verticals + '-multirank-' + start + '-' + end + '.json');
    assert(source.traces.length <= end - start);
    if (source.witnesses.length) {
      counterexamples.push(name);
      continue;
    }
    for (const [index, row] of source.traces.entries()) {
      assert.deepEqual({pivots: row.pivots, dirs: row.dirs}, expected[start + index]);
      const retained = row.inspected - row.prunedByGuard - row.prunedByStrip - row.prunedByGlobalStop;
      assert(retained >= 0 && retained <= row.exactCalls && row.exactCalls <= 2 * retained);
      if (seen.has(start + index)) continue;
      seen.add(start + index);
      result.exactCalls += row.exactCalls;
      result.auditCalls += row.auditedGlobalStopCalls;
      result.repairCalls += row.distanceRepairCalls;
    }
  }
  result.checkedTraces = seen.size;
  return result;
}

const small = [1, 128, 7952, 319520].map((layouts, stock) => {
  const source = read('research-root-delay-16-small-stock-' + stock);
  assert.equal(source.stock, stock);
  assert.equal(source.compatibleSets, layouts);
  assert.equal(source.examinedMoveOrders, 2 * layouts);
  assert.equal(source.witness, null);
  return {stock, layouts, calls: source.examinedMoveOrders};
});
const interiorFiles = ['research-root-delay-16-four-0-24-timed-interior',
  'research-root-delay-16-four-24-125-timed-interior'];
const interior = interiorFiles.map(read);
assert.deepEqual(interior.map(entry => entry.firstWallRange), [[0, 24], [24, 125]]);
assert(interior.every(entry => entry.timed && entry.interior && !entry.countOnly && entry.witness === null));
const four = {compatible: interior.reduce((acc, part) => acc + part.compatible, 0),
  interiorReplayed: interior.reduce((acc, part) => acc + part.replayed, 0),
  exactEdgeRepairs: read('parallel-root16-outer-verified')};
assert.equal(four.compatible, 9336404);
assert.equal(four.interiorReplayed, 166470);
assert.equal(four.exactEdgeRepairs.canonicalWins, 58);
assert(four.exactEdgeRepairs.strict && !four.exactEdgeRepairs.original &&
  four.exactEdgeRepairs.depthLimit === 3 && four.exactEdgeRepairs.witness === null);

const fiveLow = ['one-vertical', '2-verticals', '3-verticals'].map((suffix, index) => {
  const source = read('research-root-delay-16-five-' + suffix);
  assert.equal(source.stock ?? 5, 5);
  assert.equal(source.orientation, index + 1);
  assert.equal(source.mode, 'full replay');
  assert.equal(source.crossingTraces, 776);
  assert.equal(source.examinedVerticalSets, [64, 1960, 38240][index]);
  assert.equal(source.layouts, [10, 24272, 179550][index]);
  assert.equal(source.exactCalls, 2 * source.layouts);
  assert.equal(source.witness, null);
  return {verticals: source.orientation, layouts: source.layouts, calls: source.exactCalls};
});
const fiveOne = readLines('parallel-root16-five-one-lateral');
const fiveSameRank = readLines('parallel-root16-five-same-rank-replay');
assert.deepEqual(fiveOne.map(row => row.verticals), [4, 5]);
assert.deepEqual(fiveSameRank.map(row => row.verticals), [4, 5]);
for (const row of fiveOne) {
  assert(row.steps === 1 && row.traceGuards === 16 && row.traceLayouts > 0 &&
    row.globallyStopped === row.traceLayouts && row.survivors === 0 && row.witness === null);
}
for (const row of fiveSameRank) {
  assert(row.steps === 3 && row.traceGuards === 80 && row.traceLayouts > 0 &&
    row.traceLayouts === row.globallyStopped + row.survivors && row.calls === 2 * row.survivors &&
    row.wins === 0 && row.witness === null);
}
const fiveMultirank = [4, 5].map(verifyMultirank);
const complete = fiveMultirank.every(row => row.checkedTraces === 896 && row.counterexamples.length === 0);
const six = read('research-root-delay-16-six-complete-check');
const seven = read('research-root-delay-16-seven-complete-check');
assert(six.attackerStock === 6 && six.horizon === 16 && six.checkedBothMoveOrders);
assert(seven.attackerWalls === 7 && seven.attackerHorizon === 16 && seven.coversBothMoveOrders);
const report = {complete, horizon: 16,
  coverage: {small, four, five: {low: fiveLow, oneLateral: fiveOne, sameRank: fiveSameRank,
    multirank: fiveMultirank}, sixCalls: six.additionalExactCalls, sevenCalls: seven.exactCalls},
  bothMoveOrders: complete,
  forcedWinEarliestHalfTurn: complete ? {A: 33, B: 34} : null};
const resultFile = complete ? 'research-root-delay-16-complete-check.json' :
  'research-root-delay-16-progress-check.json';
const temporary = new URL(resultFile + '.tmp', directory);
const result = new URL(resultFile, directory);
writeFileSync(temporary, JSON.stringify(report, null, 2) + '\n', 'utf8');
renameSync(temporary, result);
console.log(JSON.stringify({complete, fiveMultirank, forcedWinEarliestHalfTurn: report.forcedWinEarliestHalfTurn}));
