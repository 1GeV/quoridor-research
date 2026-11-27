// Enumerate turn-16 attacks with a fixed number and orientation of wall placements.
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {compatible, walls} from './02-small-studies.mjs';
import {tryAttack} from './research-root-delay-14-exact.mjs';
import {stopsStraightCrossing} from './research-root-timed-stops.mjs';

const horizontals = walls.filter(wall => wall.horizontal);
const verticals = walls.filter(wall => !wall.horizontal);
const guards = horizontals.filter(wall => ['Hd8', 'He8'].includes(wall.label));
const gapOf = wall => wall.row + 1;
const blocks = (wall, gap, file) =>
  gapOf(wall) === gap && wall.col <= file && file <= wall.col + 1;
const probe = process.argv.includes('--count-only');
const numberOption = (name, defaultValue) => Number(process.argv
  .find(arg => arg.startsWith('--' + name + '='))?.split('=')[1] ?? defaultValue);
const stock = numberOption('stock', 5);
const orientation = numberOption('verticals', 1);
assert(Number.isSafeInteger(stock) && stock >= 5 && stock <= 7);
assert(Number.isSafeInteger(orientation) && orientation >= 1 && orientation <= stock);
const horizontalStock = stock - orientation;
const start = numberOption('start-vertical', 0);
const end = numberOption('end-vertical', 65 - orientation);
assert(Number.isSafeInteger(start) && Number.isSafeInteger(end) && 0 <= start &&
  start < end && end <= 65 - orientation);
const stats = {
  mode: probe ? 'count only' : 'full replay', stock, orientation, verticalAnchorRange: [start, end],
  crossingTraces: 0, examinedVerticalSets: 0,
  layouts: 0, exactCalls: 0, searchVisits: 0, witness: null,
};

const traces = [];
function collect(remaining, previous = 4, crossings = []) {
  if (crossings.length === 8) {
    if (previous === 4) return;
    traces.push(crossings.flatMap((file, index) =>
      index > 0 && file === crossings[index - 1] ? [[index + 1, file]] : []
    ).map(([gap, file]) => ({gap, file})));
    return;
  }
  for (let file = Math.max(0, previous - remaining); file <= Math.min(8, previous + remaining); file++) {
    collect(remaining - Math.abs(file - previous), file, [...crossings, file]);
  }
}
collect(8 - stock);
stats.crossingTraces = traces.length;

const minimalCache = new Map();
function minimalObstructions(verticalSet, guard, gap, file) {
  // A guard cannot allow a first crossing through either rung it blocks.
  if (blocks(guard, gap, file)) return [];
  const localVerticals = verticalSet.filter(wall => Math.abs(gapOf(wall) - gap) <= 1);
  const key = [gap, file, gap === 8 ? guard.index : -1,
    ...localVerticals.map(wall => wall.index)].join(',');
  if (minimalCache.has(key)) return minimalCache.get(key);
  const options = horizontals.filter(wall =>
    gapOf(wall) === gap && wall !== guard && !blocks(wall, gap, file) &&
    compatible([...localVerticals, guard], wall));
  const all = [];
  function choose(start, added) {
    if (!stopsStraightCrossing([...localVerticals, ...added], gap, file, null, guard)) {
      all.push(added);
      return;
    }
    if (added.length === horizontalStock) return;
    for (let i = start; i < options.length; i++) {
      if (compatible(added, options[i])) choose(i + 1, [...added, options[i]]);
    }
  }
  choose(0, []);
  const minimal = all.filter(layout => !all.some(other =>
    other.length < layout.length && other.every(wall => layout.includes(wall))));
  if (minimalCache.size >= 80_000) minimalCache.clear();
  minimalCache.set(key, minimal);
  return minimal;
}

function* compatibleVerticals(chosen = [], first = start) {
  if (chosen.length === orientation) {
    yield chosen;
    return;
  }
  const last = chosen.length ? verticals.length - (orientation - chosen.length) : end - 1;
  for (let i = first; i <= last; i++) {
    const wall = verticals[i];
    if (compatible(chosen, wall)) yield* compatibleVerticals([...chosen, wall], i + 1);
  }
}

outer: for (const verticalSet of compatibleVerticals()) {
  stats.examinedVerticalSets++;
  const tested = new Set();
  for (const guard of guards) {
    if (!compatible(verticalSet, guard)) continue;
    const local = new Map();
    const allowed = wall => wall === guard || compatible([guard], wall);
    const choices = horizontals.filter(wall => compatible(verticalSet, wall) && allowed(wall));
    for (const straight of traces) {
      const byGap = [];
      let cost = 0;
      for (const {gap, file} of straight) {
        const index = 9 * gap + file;
        if (!local.has(index)) {
          local.set(index, minimalObstructions(verticalSet, guard, gap, file));
        }
        const options = local.get(index);
        cost += options.length ? Math.min(...options.map(added => added.length)) : Infinity;
        if (cost > horizontalStock) break;
        byGap.push(options);
      }
      if (cost > horizontalStock) continue;

      function fill(start, chosen) {
        if (chosen.length === horizontalStock) {
          const sorted = chosen.map(wall => (wall.index - (wall.index & 1)) / 2).sort((a, b) => a - b);
          const key = sorted.reduce((value, id) => value * 64 + id, 0);
          if (tested.has(key)) return;
          tested.add(key);
          stats.layouts++;
          if (probe) return;
          const labels = [...verticalSet, ...chosen].map(wall => wall.label);
          for (const attackerFirst of [true, false]) {
            const result = tryAttack(labels, attackerFirst, 16, 2);
            stats.exactCalls++;
            stats.searchVisits += result.expanded;
            if (result.answer) {
              stats.witness = {attackerFirst, labels, history: result.answer};
              return;
            }
          }
          return;
        }
        for (let i = start; i < choices.length && !stats.witness; i++) {
          const wall = choices[i];
          if (!compatible(chosen, wall)) continue;
          fill(i + 1, [...chosen, wall]);
        }
      }

      function combine(index, chosen) {
        if (index === byGap.length) {
          fill(0, chosen);
          return;
        }
        for (const walls of byGap[index]) {
          if (stats.witness) return;
          if (chosen.length + walls.length <= horizontalStock && walls.every(wall => compatible(chosen, wall))) {
            combine(index + 1, [...chosen, ...walls]);
          }
        }
      }

      combine(0, []);
      if (stats.witness) break outer;
    }
  }
}
assert(stats.witness || orientation !== 1 || stats.examinedVerticalSets === end - start);
const numberName = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven'][stock];
const split = orientation === 1 ? 'one-vertical' : orientation + '-verticals';
const range = start > 0 || end < 65 - orientation ? '-' + start + '-' + end : '';
writeFileSync(new URL('./research-root-delay-16-' + numberName + '-' + split + range
    + (probe ? '-count' : '') + '.json',
  import.meta.url), JSON.stringify(stats, null, 2) + '\n');
console.log(JSON.stringify(stats));
