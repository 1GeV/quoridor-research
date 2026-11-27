import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {readFileSync, writeFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';

const read = name => JSON.parse(readFileSync(new URL(name + '.json', import.meta.url), 'utf8'));
const traces = [-1, 1].flatMap(dir => Array.from({length: 8}, (_, offset) => ({
  dir, pivot: offset + 1,
})));
const narrowRepair = 'suffix-global-stop-audit-distance-repair';
const broadRepair = narrowRepair + '-any-horizontal';

function verifySegment(verticals, suffix, start, end) {
  const source = 'research-root-delay-16-seven-incidences-' + verticals + suffix;
  const result = read(source);
  assert.equal(result.attackerVerticals, verticals);
  if (result.stock !== undefined) assert.equal(result.stock, 7);
  if (result.traceRange) assert.equal(result.traceRange[0], start);
  if (suffix) assert.deepEqual(result.traceRange, [start, end]);
  if (suffix || end === traces.length) assert.equal(result.traces.length, end - start);
  else assert(result.traces.length >= end - start);
  for (const witness of result.witnesses) {
    const index = traces.findIndex(({dir, pivot}) =>
      witness.dir === dir && (witness.pivot ?? witness.pivots[0]) === pivot);
    assert(index >= 0 && (index < start || index >= end));
  }
  const segment = result.traces.slice(0, end - start);
  const metrics = ['inspected', 'exactCalls', 'visits', 'prunedByGlobalStop',
    'auditedGlobalStopCalls', 'distanceRepairCalls', 'distanceRepairVisits'];
  const totals = Object.fromEntries(metrics.map(metric => [metric, 0]));
  for (const [index, row] of segment.entries()) {
    if (row.pivots) assert.equal(row.pivots.length, 1);
    assert.deepEqual({dir: row.dir, pivot: row.pivot ?? row.pivots[0]}, traces[start + index]);
    const eligible = row.inspected - (row.prunedByGuard ?? 0) - row.prunedByStrip -
      (row.prunedByGlobalStop ?? 0);
    assert(eligible >= 0 && eligible <= row.exactCalls && row.exactCalls <= 2 * eligible);
    for (const metric of metrics) {
      const value = row[metric] ?? 0;
      assert(Number.isSafeInteger(value) && value >= 0);
      totals[metric] += value;
    }
  }
  return {source: source + '.json', traceRange: [start, end], ...totals};
}

const checker = fileURLToPath(new URL('./parallel-root16-two-verticals.mjs', import.meta.url));
const two = JSON.parse(execFileSync(process.execPath,
  ['--max-old-space-size=64', checker, '--replay', '--json'], {encoding: 'utf8'}));
assert.equal(two.filteredTraceLayouts, 24);
assert.equal(two.fullBoardStops, 24);
assert.equal(two.exactCalls, 48);
const threeName = 'research-root-delay-16-seven-3-verticals';
const three = read(threeName);
assert.equal(three.mode, 'full replay');
assert.equal(three.stock, 7);
assert.equal(three.orientation, 3);
assert.deepEqual(three.verticalAnchorRange, [0, 62]);
assert.equal(three.crossingTraces, 16);
assert.equal(three.exactCalls, 900);
assert.equal(three.witness, null);

const high = [
  {verticals: 4, segments: [verifySegment(4, '', 0, 16)]},
  {verticals: 5, segments: [verifySegment(5, '', 0, 16)]},
  {verticals: 6, segments: [verifySegment(6, '', 0, 9), verifySegment(6, '-9-16-' + broadRepair, 9, 16)]},
  {verticals: 7, segments: [verifySegment(7, '-' + narrowRepair, 0, 16)]},
];
const report = {
  attackerWalls: 7, attackerHorizon: 16, coversBothMoveOrders: true,
  policy: 'canonical guard with a legal horizontal distance exit on any guarded defender turn',
  low: {minimumRequiredIncidences: 12, maximumSupplyWithZeroVerticals: 8,
    maximumSupplyWithOneVertical: 10, twoVerticalRecheck: two},
  mid: {verticals: 3, source: threeName + '.json', exactCalls: three.exactCalls},
  high,
  exactCalls: two.exactCalls + three.exactCalls +
    high.flatMap(result => result.segments).reduce((total, result) => total + result.exactCalls, 0),
};
const target = new URL('./research-root-delay-16-seven-complete-check.json', import.meta.url);
writeFileSync(target, JSON.stringify(report, null, 2) + '\n', 'utf8');
console.log(JSON.stringify(report));
