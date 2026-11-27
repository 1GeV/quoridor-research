// A bounded probe for the 16-turn extension. Use all trace families, but
// visit at most the requested number of wall sets per trace.
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {compatible, walls} from './02-small-studies.mjs';
import {guaranteedMask} from './research-root-delay-14.mjs';
import {tryAttack} from './research-root-delay-14-exact.mjs';
import {stopsStraightCrossing} from './research-root-timed-stops.mjs';

const [stockText = '7', maximumText = '2000'] = process.argv.slice(2);
const stock = Number(stockText), maximum = Number(maximumText);
assert([6, 7].includes(stock) && Number.isSafeInteger(maximum) && maximum > 0);
const goalGap = 8;
const singleLateral = process.argv.includes('--one-lateral');
const lateralCount = singleLateral ? 1 : 8 - stock;
const totalTurnLimit = 16;
const fixedTrace = process.argv.includes('--fixed-trace');
const timedStops = process.argv.includes('--timed-stops');
const futureEdges = process.argv.includes('--future-edges');
assert(!futureEdges || (timedStops && fixedTrace));
const run = {stock, maximumPerTrace: maximum, lateralCount, fixedTrace, timedStops, futureEdges,
  traces: [], witnesses: []};

const conflict = walls.map(wall => Uint8Array.from(walls, other => Number(!compatible([wall], other))));
const countBits = bits => {
  let count = 0;
  while (bits) { bits &= bits - 1; count++; }
  return count;
};

function obstructsTriple(wall, gap, firstFile) {
  return wall.horizontal
    ? wall.row + 1 === gap && wall.col + 1 >= firstFile && wall.col <= firstFile + 2
    : Math.abs(wall.row + 1 - gap) <= 1 && wall.col >= firstFile && wall.col < firstFile + 2;
}

function traceCutters(path, start) {
  const all = new Set();
  for (let i = start; i < path.length - 1; i++) {
    const current = path[i], next = path[i + 1];
    const horizontalWall = Math.abs(current - next) === 9;
    const lower = Math.min(current, next);
    const row = Math.floor(lower / 9);
    const file = lower % 9;
    if (horizontalWall) {
      for (const anchor of [file - 1, file]) {
        if (anchor >= 0 && anchor < 8) all.add(16 * row + 2 * anchor);
      }
    } else {
      for (const anchor of [row - 1, row]) {
        if (anchor >= 0 && anchor < 8) all.add(16 * anchor + 2 * file + 1);
      }
    }
  }
  return all;
}

function scanTrace(direction, pivots) {
  let file = 4;
  const pawnTrace = [file];
  for (let rank = 1; rank <= goalGap; rank++) {
    for (const pivot of pivots) if (pivot === rank) {
      file += direction;
      pawnTrace.push(9 * (rank - 1) + file);
    }
    if (rank < goalGap) pawnTrace.push(9 * rank + file);
  }
  const gaps = [];
  const pivotSet = new Set(pivots);
  for (let gap = 2; gap <= goalGap; gap++) {
    if (pivotSet.has(gap)) continue;
    const file = 4 + direction * pivots.filter(pivot => pivot < gap).length;
    const start = pawnTrace.indexOf(9 * (gap - 1) + file);
    assert(start >= 0);
    const finalRung = pawnTrace.at(-1) + 9;
    const exclusions = futureEdges ? traceCutters([...pawnTrace, finalRung], start) : null;
    gaps.push({gap, file, exclusions});
  }
  const strips = gaps.filter(({gap}) => gap < goalGap)
    .flatMap(({gap, file}) => [[gap, file - 2], [gap, file]]);
  const needAll = (1 << strips.length) - 1;
  const covers = walls.map(wall => strips.reduce((mask, [gap, file], bit) =>
    mask | (Number(obstructsTriple(wall, gap, file)) << bit), 0));
  const chosen = [];
  const forbidden = new Uint8Array(walls.length);
  const result = {direction, pivots, candidates: 0, leaves: 0, searchVisits: 0, coveredExhaustively: true};

  function inspect() {
    result.leaves++;
    const sorted = [...chosen].sort((a, b) => a - b);
    if (gaps.some(({gap, file}) => guaranteedMask(sorted, gap) & (1 << file))) return false;
    if (timedStops && gaps.some(({gap, file, exclusions}) =>
      stopsStraightCrossing(sorted.map(id => walls[id]), gap, file, exclusions))) {
      result.timedRejections = (result.timedRejections ?? 0) + 1;
      return false;
    }
    result.candidates++;
    const labels = sorted.map(index => walls[index].label);
    for (const attackerFirst of [true, false]) {
      const search = tryAttack(labels, attackerFirst, totalTurnLimit, 2, fixedTrace ? pawnTrace : null);
      result.searchVisits += search.expanded;
      if (search.answer) {
        run.witnesses.push({attackerFirst, walls: labels, ...search});
        result.coveredExhaustively = false;
        return true;
      }
    }
    if (result.candidates >= maximum) {
      result.coveredExhaustively = false;
      return true;
    }
    return false;
  }

  function available(index) {
    return !forbidden[index] && chosen.every(other => !conflict[index][other]);
  }

  function addFillers(start) {
    if (chosen.length === stock) return inspect();
    for (let index = start; index < walls.length; index++) {
      if (!available(index)) continue;
      chosen.push(index);
      const stop = addFillers(index + 1);
      chosen.pop();
      if (stop) return true;
    }
    return false;
  }

  function cover(covered) {
    const pending = needAll & ~covered;
    if (!pending) return addFillers(0);
    const slots = stock - chosen.length;
    if (!slots) return false;
    const legal = walls.filter(wall => available(wall.index));
    let possible = 0, maximumCover = 0;
    for (const {index} of legal) {
      const works = covers[index] & pending;
      possible |= works;
      maximumCover = Math.max(maximumCover, countBits(works));
    }
    if (possible !== pending || slots * maximumCover < countBits(pending)) return false;
    let best = null;
    for (let bit = 0; bit < strips.length; bit++) {
      if (!(pending & (1 << bit))) continue;
      const use = legal.filter(({index}) => covers[index] & (1 << bit));
      if (!best || use.length < best.length) best = use;
    }
    assert(best?.length);
    for (const {index} of best) {
      chosen.push(index);
      const stop = cover(covered | covers[index]);
      chosen.pop();
      if (stop) return true;
      forbidden[index] = 1;
    }
    for (const {index} of best) forbidden[index] = 0;
    return false;
  }

  cover(0);
  run.traces.push(result);
  console.log(JSON.stringify(result));
}

outer: for (const direction of [-1, 1]) for (let entry = 1; entry <= goalGap; entry++) {
  for (let later = entry; later <= (lateralCount === 1 ? entry : goalGap); later++) {
    scanTrace(direction, lateralCount === 1 ? [entry] : [entry, later]);
    if (run.witnesses.length) break outer;
  }
}
writeFileSync(new URL('./research-root-delay-16-corridors-' + stock + '-' + maximum
  + (fixedTrace ? '-fixed' : '') + (singleLateral ? '-single' : '')
  + (timedStops ? '-timed' : '') + (futureEdges ? '-future' : '') + '.json', import.meta.url),
  JSON.stringify(run, null, 2) + '\n');
