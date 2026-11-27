// Fixed-corridor test for six or seven walls at turn 16, or eight at turn 17.
import assert from 'node:assert/strict';
import {renameSync, writeFileSync} from 'node:fs';
import {compatible, gridOf, pathMask, walls} from './02-small-studies.mjs';
import {hasTwoWallDistanceExit, hasWallDistanceExit, tryAttack} from './research-root-delay-14-exact.mjs';
import {stopsStraightCrossing} from './research-root-timed-stops.mjs';

const v = Number(process.argv[2]);
const checkFixedSuffix = process.argv.includes('--fixed-trace-suffix');
const auditGlobalStop = process.argv.includes('--audit-global-stop');
const checkGlobalStop = auditGlobalStop || process.argv.includes('--global-stop');
const twoWallRepair = process.argv.includes('--distance-repair=two-walls');
const broadDistanceRepair = twoWallRepair || process.argv.includes('--distance-repair=any-horizontal');
const distanceRepair = broadDistanceRepair || process.argv.includes('--distance-repair');
const stock = Number(process.argv.find(arg => arg.startsWith('--stock='))?.split('=')[1] ?? 7);
assert([6, 7, 8].includes(stock) && Number.isSafeInteger(v) && v >= 0 && v <= stock);
assert(!distanceRepair || stock >= 7);
const defaultHorizon = stock === 8 ? 17 : 16;
const horizon = Number(process.argv.find(arg => arg.startsWith('--horizon='))?.split('=')[1]
  ?? defaultHorizon);
assert(horizon === defaultHorizon || (stock === 7 && horizon === 17));
const wanted = [stock - v, v];
const pawnTurns = Number(process.argv.find(arg => arg.startsWith('--pawn-turns='))?.split('=')[1]
  ?? horizon - stock);
assert([9, 10].includes(pawnTurns) && (pawnTurns === horizon - stock ||
  (stock === 7 && horizon === 17 && pawnTurns === 9)));
const traceCount = pawnTurns === 9 ? 16 : 72;
const chosenRange = process.argv.find(arg => arg.startsWith('--trace-range='))?.split('=')[1];
const [fromTrace, throughTrace] = chosenRange ? chosenRange.split(':').map(Number) : [0, traceCount];
assert(Number.isSafeInteger(fromTrace) && Number.isSafeInteger(throughTrace) &&
  0 <= fromTrace && fromTrace < throughTrace && throughTrace <= traceCount);
const guardSlots = [walls.find(w => w.label === 'Hd8'), walls.find(w => w.label === 'He8')];
const type = wall => wall.horizontal ? 0 : 1;
const gapOf = wall => wall.row + 1;
const conflicts = walls.map(wall => Uint8Array.from(walls, other => Number(!compatible([wall], other))));
const touched = (wall, gap, left) => wall.horizontal
  ? gapOf(wall) === gap && wall.col <= left + 2 && wall.col + 1 >= left
  : Math.abs(gapOf(wall) - gap) <= 1 && left <= wall.col && wall.col < left + 2;
const crosses = (wall, from, to) => {
  const low = Math.min(from, to);
  const file = low % 9;
  const row = low / 9 | 0;
  if (Math.abs(from - to) === 9) {
    return wall.horizontal && wall.row === row && wall.col <= file && file <= wall.col + 1;
  }
  return !wall.horizontal && wall.col === file && wall.row <= row && row <= wall.row + 1;
};
const count = bits => {
  let total = 0;
  for (; bits; bits &= bits - 1) total++;
  return total;
};
const stats = {stock, attackerVerticals: v, traceRange: [fromTrace, throughTrace], traces: [], witnesses: []};
const branch = {6: 'six', 7: 'seven', 8: 'eight'}[stock];
const fileSuffix = chosenRange ? '-' + fromTrace + '-' + throughTrace : '';
const output = new URL('./research-root-delay-' + horizon + '-' + branch + '-incidences-' +
  v + (pawnTurns === horizon - stock ? '' : '-early') + fileSuffix + (checkFixedSuffix ? '-suffix' : '') +
  (auditGlobalStop ? '-global-stop-audit' : checkGlobalStop ? '-global-stop' : '') +
  (twoWallRepair ? '-distance-repair-two-walls' :
    broadDistanceRepair ? '-distance-repair-any-horizontal' : distanceRepair ? '-distance-repair' : '') +
  '.json', import.meta.url);

function repairByDistance(a, b, layer, guard, turn, usedWalls) {
  return (broadDistanceRepair || usedWalls === stock) &&
    hasWallDistanceExit(a, b, layer, guard, turn, usedWalls, horizon, broadDistanceRepair);
}

function repairByTwoWalls(a, b, layer, guard, turn, usedWalls) {
  return repairByDistance(a, b, layer, guard, turn, usedWalls) ||
    hasTwoWallDistanceExit(a, b, layer, guard, turn, usedWalls, horizon);
}

// The first guard is attempted with at most one attacker wall on the board.
// The exceptional e2 opening has the extra H(d,2) before that attempt.
const firstGuard = guardSlots[0];
const earlyStop = walls.find(wall => wall.label === 'Hd2');
let guardBoards = 0;
for (const defender of [[], [earlyStop]]) {
  for (const attacker of [null, ...walls]) {
    if (attacker && !compatible(defender, attacker)) continue;
    const layout = attacker ? [...defender, attacker] : defender;
    if (!compatible(layout, firstGuard)) continue;
    const before = gridOf(layout);
    const after = gridOf([...layout, firstGuard]);
    for (const goal of [0, 8]) {
      const prior = pathMask(before, goal);
      const withGuard = pathMask(after, goal);
      assert(prior.every((reachable, cell) => !reachable || withGuard[cell]));
    }
    guardBoards++;
  }
}
assert.equal(guardBoards, 246);
stats.checkedGuardBoards = guardBoards;

function scanTrace(dir, pivots) {
  const path = [4];
  const gaps = [];
  const demands = [];
  const possibleStops = new Set();
  let col = 4;
  for (let rank = 1; rank <= 8; rank++) {
    const changesHere = pivots.filter(rankOfChange => rankOfChange === rank).length;
    const exitFile = col + changesHere * dir;
    for (let shift = 0; shift < changesHere; shift++) {
      if (rank > 1 && checkGlobalStop) {
        for (const anchor of [col - 1, col]) {
          if (anchor <= exitFile && exitFile <= anchor + 1) continue;
          possibleStops.add(walls[(rank - 1) * 16 + 2 * anchor]);
        }
      }
      col += dir;
      path.push(9 * (rank - 1) + col);
    }
    if (!changesHere && rank >= 2) {
      const gap = {rank, file: col, pathIndex: path.length - 1};
      gaps.push(gap);
      demands.push({gap, left: col - 2}, {gap, left: col});
    }
    path.push(9 * rank + col);
  }
  assert(path.length === pawnTurns + 1);
  const trace = path.slice(0, -1);
  const pathEdges = path.slice(1).map((to, i) => [path[i], to]);
  const [lastEdgeFrom, lastEdgeTo] = pathEdges.at(-1);
  const all = (1 << demands.length) - 1;
  for (const gap of gaps) {
    gap.exclusions = new Set(walls.filter(wall =>
      pathEdges.slice(gap.pathIndex).some(([a, b]) => crosses(wall, a, b))
    ).map(wall => wall.index));
  }
  const covers = walls.map(wall => demands.reduce((mask, {gap, left}, bit) =>
    mask | ((touched(wall, gap.rank, left) && !gap.exclusions.has(wall.index)) << bit), 0));
  const row = {dir, pivots, coverVisits: 0, inspected: 0, prunedByGuard: 0,
    prunedByStrip: 0, exactCalls: 0, visits: 0};
  if (checkGlobalStop) Object.assign(row, {prunedByGlobalStop: 0, auditedGlobalStopCalls: 0});
  if (distanceRepair) Object.assign(row, {distanceRepairCalls: 0, distanceRepairVisits: 0});
  if (twoWallRepair) Object.assign(row, {twoWallRepairCalls: 0, twoWallRepairVisits: 0});

  function hasGlobalStop(ordered, guard) {
    const earlierStops = [...possibleStops].filter(stop =>
      compatible(ordered, stop) && compatible([guard], stop));
    for (const gap of gaps) {
      const present = ordered.filter(wall => !gap.exclusions.has(wall.index));
      if (!present.includes(guard)) present.push(guard);
      // Earlier stops may occur only on ranks where A moves sideways.
      // Testing their union also covers overlapping options.
      present.push(...earlierStops.filter(stop => gapOf(stop) < gap.rank));
      // The real prefix is a subset of present, so these routes certify the
      // placement even without knowing the attacker's exact wall order.
      const start = (gap.rank - 1) * 9 + gap.file;
      for (const anchor of [gap.file - 1, gap.file]) {
        const stop = walls[(gap.rank - 1) * 16 + 2 * anchor];
        if (!compatible(present, stop)) continue;
        const grid = gridOf([...present, stop]);
        if (!pathMask(grid, 8)[start]) continue;
        const defendingRoute = pathMask(grid, 0);
        if (defendingRoute[72 + guard.col] && defendingRoute[73 + guard.col]) return true;
      }
    }
    return false;
  }
  for (const guard of guardSlots) {
    if (pathEdges.some(([a, b]) => crosses(guard, a, b))) continue;
    const chosen = [];
    const used = [0, 0];
    // Every attacker wall in a final layout has already been placed when
    // the last rung is crossed, including when the last move is diagonal.
    const skipped = Uint8Array.from(walls, wall => Number(
      (wall !== guard && conflicts[guard.index][wall.index]) ||
      (checkFixedSuffix && crosses(wall, lastEdgeFrom, lastEdgeTo))
    ));
    const available = wall => used[type(wall)] < wanted[type(wall)] &&
      !skipped[wall.index] && chosen.every(other => !conflicts[other.index][wall.index]);
    const relevant = walls.filter(wall => !skipped[wall.index] && wanted[type(wall)]);

    function inspect() {
      row.inspected++;
      if (guard !== firstGuard && !chosen.some(wall => conflicts[firstGuard.index][wall.index])) {
        row.prunedByGuard++;
        return;
      }
      const ordered = [...chosen].sort((a, b) => a.index - b.index);
      if (gaps.some(gap => stopsStraightCrossing(ordered, gap.rank, gap.file, gap.exclusions, guard))) {
        row.prunedByStrip++;
        return;
      }
      const labels = ordered.map(wall => wall.label);
      const moveOrders = guard === firstGuard ? [true, false] : [true];
      if (checkGlobalStop && hasGlobalStop(ordered, guard)) {
        row.prunedByGlobalStop++;
        if (auditGlobalStop && row.prunedByGlobalStop <= 128) {
          for (const attackerFirst of moveOrders) {
            const {answer} = tryAttack(labels, attackerFirst, horizon, 2, trace, 0, null, checkFixedSuffix);
            assert.equal(answer, null, JSON.stringify({labels, guard: guard.label, attackerFirst}));
            row.auditedGlobalStopCalls++;
          }
        }
        return;
      }
      // With the defender taking the first turn, H(d,8) is already present.
      for (const attackerFirst of moveOrders) {
        let result = tryAttack(labels, attackerFirst, horizon, 2, trace, 0, null, checkFixedSuffix);
        row.exactCalls++;
        row.visits += result.expanded;
        if (distanceRepair && result.answer) {
          result = tryAttack(labels, attackerFirst, horizon, 2, trace, 0, repairByDistance, checkFixedSuffix);
          row.distanceRepairCalls++;
          row.distanceRepairVisits += result.expanded;
        }
        if (twoWallRepair && result.answer) {
          result = tryAttack(labels, attackerFirst, horizon, 2, trace, 0, repairByTwoWalls, checkFixedSuffix);
          row.twoWallRepairCalls++;
          row.twoWallRepairVisits += result.expanded;
        }
        if (result.answer) {
          stats.witnesses.push({dir, pivots, guard: guard.label, attackerFirst, labels, history: result.answer});
          break;
        }
      }
    }

    function fill(from) {
      if (chosen.length === stock) {
        inspect();
        return;
      }
      for (let i = from; i < relevant.length && !stats.witnesses.length; i++) {
        const wall = relevant[i];
        if (!available(wall)) continue;
        chosen.push(wall);
        used[type(wall)]++;
        fill(i + 1);
        used[type(wall)]--;
        chosen.pop();
      }
    }

    function cover(covered) {
      row.coverVisits++;
      const pending = all & ~covered;
      if (!pending) {
        fill(0);
        return;
      }
      const options = relevant.filter(wall => available(wall) && (covers[wall.index] & pending));
      let joint = 0;
      const best = [0, 0];
      for (const wall of options) {
        const mask = covers[wall.index] & pending;
        joint |= mask;
        best[type(wall)] = Math.max(best[type(wall)], count(mask));
      }
      if (joint !== pending || best[0] * (wanted[0] - used[0]) +
          best[1] * (wanted[1] - used[1]) < count(pending)) return;
      let minimal;
      for (let bit = 0; bit < demands.length; bit++) {
        if (!(pending & (1 << bit))) continue;
        const choices = options.filter(wall => covers[wall.index] & (1 << bit));
        if (!minimal || choices.length < minimal.length) minimal = choices;
      }
      assert(minimal?.length);
      const newlySkipped = [];
      for (const wall of minimal) {
        chosen.push(wall);
        used[type(wall)]++;
        cover(covered | covers[wall.index]);
        used[type(wall)]--;
        chosen.pop();
        if (stats.witnesses.length) break;
        skipped[wall.index] = 1;
        newlySkipped.push(wall.index);
      }
      for (const index of newlySkipped) skipped[index] = 0;
    }

    cover(covers[guard.index]);
    if (stats.witnesses.length) break;
  }
  stats.traces.push(row);
  const pendingOutput = new URL(output.href + '.tmp');
  writeFileSync(pendingOutput, JSON.stringify(stats, null, 2) + '\n');
  renameSync(pendingOutput, output);
  console.log(JSON.stringify(row));
}

const allTraces = [];
for (const dir of [-1, 1]) {
  for (let first = 1; first <= 8; first++) {
    if (pawnTurns === 9) allTraces.push({dir, pivots: [first]});
    else for (let second = first; second <= 8; second++) {
      allTraces.push({dir, pivots: [first, second]});
    }
  }
}
assert.equal(allTraces.length, traceCount);
for (const {dir, pivots} of allTraces.slice(fromTrace, throughTrace)) {
  scanTrace(dir, pivots);
  if (stats.witnesses.length) break;
}
if (stats.witnesses.length) console.log(JSON.stringify(stats.witnesses[0]));
else assert.equal(stats.traces.length, throughTrace - fromTrace);
