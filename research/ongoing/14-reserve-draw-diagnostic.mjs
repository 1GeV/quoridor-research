import { readFileSync, writeFileSync } from 'node:fs';
import { walls, compatible, gridOf, solve, square, encode, pawnChildren, positionCount,
  startA, startB, winA, winB, forEachPosition } from './02-small-studies.mjs';

const base = JSON.parse(readFileSync(new URL('./13-draw-certificate.json', import.meta.url), 'utf8'));
const final = base.walls.map(label => walls.find(w => w.label === label));
const wallRoot = next => encode(startA, startB, next);
const zeroCache = new Map();
const oneCache = new Map();
let zeroSolves = 0;
let oneSolves = 0;
const cap = 3200;

function layoutKey(layout) {
  return layout.map(w => w.index).sort((a, b) => a - b).join(',');
}

function withExits(layout, inv) {
  const grid = gridOf(layout);
  if (!inv[0] && !inv[1]) {
    const key = layoutKey(layout);
    let out = zeroCache.get(key);
    if (!out) {
      if (zeroSolves >= cap) throw Error('Zero-layer solve limit reached');
      out = solve(grid);
      if (zeroCache.size >= 128) zeroCache.delete(zeroCache.keys().next().value);
      zeroCache.set(key, { valid: out.valid, outcome: out.outcome, rank: out.rank });
      zeroSolves++;
    }
    return out;
  }
  const partial = inv[0] + inv[1] === 1;
  const key = partial ? layoutKey(layout) + ':' + inv[0] : '';
  if (partial && oneCache.has(key)) return oneCache.get(key);
  const exits = new Uint8Array(positionCount);
  for (let player = 0; player < 2; player++) {
    if (!inv[player]) continue;
    const remaining = inv.slice();
    remaining[player]--;
    for (const w of walls) {
      if (!compatible(layout, w)) continue;
      const table = withExits([...layout, w], remaining);
      forEachPosition(grid, (_a, _b, turn, state) => {
        if (player !== turn) return;
        const child = state ^ 1;
        if (table.valid[child]) exits[state] |= table.outcome[child] || 4;
      });
    }
  }
  const solved = solve(grid, exits);
  if (partial) {
    oneSolves++;
    if (oneCache.size >= 128) oneCache.delete(oneCache.keys().next().value);
    oneCache.set(key, { valid: solved.valid, outcome: solved.outcome, rank: solved.rank });
  }
  return solved;
}

function decode(s) {
  if (s === winA) return 'A-wins';
  if (s === winB) return 'B-wins';
  return [square(Math.floor(s / 162)), square(Math.floor(s / 2) % 81), (s & 1) ? 'B' : 'A'];
}

function firstReachableDraw(layout, result, next) {
  const graph = gridOf(layout);
  const root = wallRoot(next);
  const states = [root];
  const before = new Int16Array(positionCount).fill(-1);
  before[root] = root;
  for (const s of states) {
    if (!result.outcome[s]) {
      const trace = [];
      for (let t = s; ; t = before[t]) {
        trace.push(decode(t));
        if (t === root) return trace.reverse();
      }
    }
    pawnChildren(graph, Math.floor(s / 162), Math.floor(s / 2) % 81, s & 1, child => {
      if (child < positionCount && before[child] === -1) {
        before[child] = s;
        states.push(child);
      }
    });
  }
  return null;
}

function diagnose(indices) {
  const layout = final.filter((_w, i) => !indices.includes(i));
  const inv = indices.length === 1 ? [0, 1] : [1, 1];
  const jump = 1 & layout.length;
  const result = withExits(layout, inv);
  let draws = 0;
  for (let s = 0; s < positionCount; s++) if (result.valid[s] && !result.outcome[s]) draws++;
  return {
    reserves: inv, removedWalls: indices.map(i => final[i].label), draws,
    trace: draws ? firstReachableDraw(layout, result, jump) : null,
    layout: layout.map(w => w.label),
  };
}

const oneWallUp = [];
const twoWallsUp = [];
let limitReached = false;
try {
  // First solve all 19-wall parents. Try the parent of the original final round first.
  for (let i = 19; i >= 0; i--) oneWallUp.push(diagnose([i]));
  // Then consider a fixed shortlist of 18-wall parents.
  const pairs = [[18, 19], [17, 19], [15, 19], [14, 19], [17, 18]];
  for (const pair of pairs) {
    const result = diagnose(pair);
    twoWallsUp.push(result);
    if (result.trace) break;
  }
} catch (err) {
  if (err.message !== 'Zero-layer solve limit reached') throw err;
  limitReached = true;
}
const report = { zeroSolves, oneSolves, limitReached, oneWallUp, twoWallsUp };
writeFileSync(new URL('./14-reserve-draw-diagnostic.json', import.meta.url), JSON.stringify(report, null, 2) + '\n');
const summary = group => group.filter(r => r.draws).map(({ removedWalls, draws, trace }) =>
  ({ removedWalls, draws, reachable: trace?.at(-1) || null }));
console.log(JSON.stringify({ zeroSolves, oneSolves, limitReached,
  checked: [oneWallUp.length, twoWallsUp.length], one: summary(oneWallUp), two: summary(twoWallsUp) }));

