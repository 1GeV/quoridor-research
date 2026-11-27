import { writeFileSync } from 'node:fs';
import { walls, compatible, gridOf, solve, pathMask, pawnChildren, square,
  startA, startB, root, positionCount } from './02-small-studies.mjs';

let seed = 684323922;
function next(n) {
  seed ^= seed << 13;
  seed ^= seed >>> 17;
  seed ^= seed << 5;
  return (seed >>> 0) % n;
}

function extend(sequence, number) {
  const result = sequence.slice();
  for (let tries = 0; result.length < number && tries < 512; tries++) {
    const w = walls[next(walls.length)];
    if (!compatible(result, w)) continue;
    const graph = gridOf([...result, w]);
    if (pathMask(graph, 8)[startA] && pathMask(graph, 0)[startB]) result.push(w);
  }
  return result.length === number ? result : null;
}

function reachableDraw(graph, outcome) {
  const states = [root];
  const before = new Int16Array(positionCount).fill(-1);
  before[root] = root;
  for (const state of states) {
    const a = Math.floor(state / 162);
    const b = Math.floor(state / 2) % 81;
    if (!outcome[state]) {
      const trace = [];
      for (let s = state; ; s = before[s]) {
        trace.push([square(Math.floor(s / 162)), square(Math.floor(s / 2) % 81), (s & 1) ? 'B' : 'A']);
        if (s === root) return trace.reverse();
      }
    }
    pawnChildren(graph, a, b, state & 1, child => {
      if (child < positionCount && before[child] === -1) {
        before[child] = state;
        states.push(child);
      }
    });
  }
  return null;
}

const seen = new Set();
const pool = [];
let recordRank = 0;
let boardsWithDraws = 0;
let witness;
const limit = 768;
for (let attempt = 0; attempt < limit; attempt++) {
  let retained = [];
  if (pool.length && attempt % 8 !== 0) {
    const parent = pool[next(pool.length)].layout;
    retained = parent.slice();
    const replace = 1 + next(4);
    for (let i = 0; i < replace; i++) retained.splice(next(retained.length), 1);
  }
  const layout = extend(retained, 20);
  if (!layout) continue;
  const key = layout.map(w => w.index).sort((a, b) => a - b).join(',');
  if (seen.has(key)) continue;
  seen.add(key);
  const graph = gridOf(layout);
  const result = solve(graph);
  let draws = 0;
  let longest = 0;
  for (let s = 0; s < positionCount; s++) {
    if (!result.valid[s]) continue;
    if (!result.outcome[s]) draws++;
    longest = Math.max(longest, result.rank[s]);
  }
  recordRank = Math.max(longest, recordRank);
  if (draws > 0) {
    boardsWithDraws++;
    const trace = reachableDraw(graph, result.outcome);
    witness = { walls: layout.map(w => w.label), draws, trace };
    if (trace) break;
  }
  pool.push({ layout, longest });
  pool.sort((a, b) => b.longest - a.longest);
  if (pool.length > 12) pool.pop();
}
const summary = { attemptsAtMost: limit, boardsExamined: seen.size, recordRank,
  boardsWithDraws, witness: witness ?? null,
  highestRankWalls: pool[0]?.layout.map(w => w.label) };
writeFileSync(new URL('./13-draw-diagnostic.json', import.meta.url), JSON.stringify(summary, null, 2) + '\n');
console.log(JSON.stringify(summary));

