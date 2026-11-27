// Test turn-16 attacks using four horizontal and two vertical wall placements.
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {compatible, walls} from './02-small-studies.mjs';
import {tryAttack} from './research-root-delay-14-exact.mjs';
import {stopsStraightCrossing} from './research-root-timed-stops.mjs';

const horizontal = walls.filter(wall => wall.horizontal);
const vertical = walls.filter(wall => !wall.horizontal);
const guards = horizontal.filter(wall => ['Hd8', 'He8'].includes(wall.label));
const gapOf = wall => wall.row + 1;
const touches = (wall, {gap, first}) => wall.horizontal
  ? gapOf(wall) === gap && wall.col <= first + 2 && wall.col + 1 >= first
  : Math.abs(gapOf(wall) - gap) <= 1 && first <= wall.col && wall.col < first + 2;
const closes = (wall, {gap, file}) =>
  wall.horizontal && gapOf(wall) === gap && wall.col <= file && file <= wall.col + 1;
const probe = process.argv.includes('--count-only');
const stats = {
  mode: probe ? 'count only' : 'full replay',
  traces: 0, guardedPairs: 0, layoutsByTrace: 0, stoppedByStrip: 0,
  exactCalls: 0, searchVisits: 0, witness: null,
};

function scanTrace(direction, firstPivot, secondPivot) {
  const trace = [4];
  const gaps = [];
  let file = 4;
  for (let gap = 1; gap <= 8; gap++) {
    const lateral = gap === firstPivot || gap === secondPivot;
    if (lateral) {
      file += direction;
      trace.push(9 * (gap - 1) + file);
    } else if (gap >= 2) {
      gaps.push({gap, file});
    }
    if (gap < 8) trace.push(9 * gap + file);
  }
  assert(gaps.length === 5 && trace.length === 10);
  const demands = gaps.flatMap(({gap, file}) => [{gap, first: file - 2}, {gap, first: file}]);
  const horizontalMasks = new Map(horizontal.map(wall => {
    const mask = demands.reduce((accumulator, demand, bit) =>
      accumulator | ((touches(wall, demand) && !gaps.some(gap => closes(wall, gap))) << bit), 0);
    assert((mask & (mask - 1)) === 0);
    return [wall, mask];
  }));
  const verticalMasks = new Map(vertical.map(wall => [wall, demands.reduce((mask, demand, bit) =>
    mask | (Number(touches(wall, demand)) << bit), 0)]));
  const all = (1 << demands.length) - 1;
  const seen = new Set();
  const count = initial => {
    let bits = initial;
    let total = 0;
    while (bits) { bits &= bits - 1; total++; }
    return total;
  };
  const options = demands.map((_, bit) => horizontal.filter(wall => horizontalMasks.get(wall) & (1 << bit)));

  function visit(layout) {
    const sorted = [...layout].sort((left, right) => left.index - right.index);
    const key = sorted.map(wall => wall.index).join(',');
    if (seen.has(key)) return;
    seen.add(key);
    stats.layoutsByTrace++;
    if (gaps.some(({gap, file}) => stopsStraightCrossing(sorted, gap, file))) {
      stats.stoppedByStrip++;
      return;
    }
    if (probe) return;
    const labels = sorted.map(wall => wall.label);
    for (const attackerFirst of [true, false]) {
      const result = tryAttack(labels, attackerFirst, 16, 2, trace);
      stats.exactCalls++;
      stats.searchVisits += result.expanded;
      if (result.answer) {
        stats.witness = {direction, firstPivot, secondPivot, attackerFirst, labels, history: result.answer};
        return;
      }
    }
  }

  for (const guard of guards) {
    if (gaps.some(gap => closes(guard, gap))) continue;
    const guardMask = horizontalMasks.get(guard);
    const allowed = vertical.filter(wall => compatible([guard], wall));
    for (const [i, left] of allowed.entries()) for (const right of allowed.slice(i + 1)) {
      if (!compatible([left], right)) continue;
      const pending = all & ~(guardMask | verticalMasks.get(left) | verticalMasks.get(right));
      if (count(pending) > 4) continue;
      stats.guardedPairs++;
      const chosen = [left, right];
      const canUse = wall => (wall === guard || compatible([guard], wall)) && compatible(chosen, wall);

      function fill(start) {
        if (chosen.length === 6) {
          visit(chosen);
          return;
        }
        for (let i = start; i < horizontal.length && !stats.witness; i++) {
          const wall = horizontal[i];
          if (!canUse(wall)) continue;
          chosen.push(wall);
          fill(i + 1);
          chosen.pop();
        }
      }

      function assign(remaining) {
        if (!remaining) return fill(0);
        const bit = 31 - Math.clz32(remaining & -remaining);
        for (const wall of options[bit]) {
          if (stats.witness) return;
          if (!canUse(wall)) continue;
          chosen.push(wall);
          assign(remaining & ~(1 << bit));
          chosen.pop();
        }
      }

      assign(pending);
      if (stats.witness) return;
    }
  }
}

outer: for (const direction of [-1, 1]) for (let first = 2; first <= 7; first++) {
  for (let second = first + 1; second <= 8; second++) {
    stats.traces++;
    scanTrace(direction, first, second);
    if (stats.witness) break outer;
  }
}
writeFileSync(new URL('./research-root-delay-16-six-two-vertical' + (probe ? '-count' : '') + '.json',
  import.meta.url), JSON.stringify(stats, null, 2) + '\n');
console.log(JSON.stringify(stats));
