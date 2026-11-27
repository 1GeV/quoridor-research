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
      if (zeroCache.size >= 2700) zeroCache.delete(zeroCache.keys().next().value);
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

const oneWallUp = [diagnose([17])];
function safetyPolicy(layout, start, defender) {
  const baseGrid = gridOf(layout);
  const grids = new Map([[-1, baseGrid]]);
  const finalTables = new Map();
  const initialTable = withExits(layout, [0, 1]);
  const wallExits = walls.filter(w => compatible(layout, w));
  const winner = defender + 1;
  const threat = 3 - winner;

  function childTable(added) {
    if (added < 0) return initialTable;
    if (!finalTables.has(added)) {
      const extension = [...layout, walls[added]];
      grids.set(added, gridOf(extension));
      finalTables.set(added, withExits(extension, [0, 0]));
    }
    return finalTables.get(added);
  }

  function visitChoices(state, added) {
    const list = [];
    const mover = state & 1;
    const table = childTable(added);
    pawnChildren(grids.get(added), Math.floor(state / 162), Math.floor(state / 2) % 81, mover, child => {
      list.push({ state: child, added, outcome: table.outcome[child], rank: table.rank[child] });
    });
    if (mover === 1 && added < 0) {
      for (const w of wallExits) {
        const next = childTable(w.index);
        const child = state ^ 1;
        if (next.valid[child]) list.push({
          state: child, added: w.index, outcome: next.outcome[child], rank: next.rank[child],
        });
      }
    }
    return list;
  }

  const startState = [start, -1];
  const seen = new Set([startState.join(',')]);
  const queue = [startState];
  const records = [];
  const wallLabel = added => added < 0 ? null : walls[added].label;
  for (const [state, added] of queue) {
    if (state === (defender ? winB : winA)) continue;
    if (state >= positionCount || childTable(added).outcome[state] === threat) {
      throw Error('Safety policy encountered the opposing winning region');
    }
    let children = visitChoices(state, added);
    let to = null;
    const ownTurn = (state & 1) === defender;
    const currentOutcome = childTable(added).outcome[state];
    if (ownTurn) {
      children = children.filter(child => child.outcome === currentOutcome);
      children.sort((a, b) => a.rank - b.rank);
      if (!children.length) throw Error('No safety move');
      const selected = children[0];
      to = [decode(selected.state), wallLabel(selected.added)];
      children = [selected];
    }
    records.push([decode(state), wallLabel(added), to]);
    for (const child of children) {
      const next = [child.state, child.added];
      const key = next.join(',');
      if (!seen.has(key)) {
        seen.add(key);
        queue.push(next);
      }
    }
  }
  return records;
}

const rowNumber = cell => 9 * (Number(cell[1]) - 1) + cell.charCodeAt(0) - 97;
const witness = oneWallUp[0];
const [first, second, turn] = witness.trace.at(-1);
const start = encode(rowNumber(first), rowNumber(second), Number(turn === 'B'));
const layout = witness.layout.map(label => walls.find(w => w.label === label));
const certificate = { ...witness, start: [first, second, turn],
  safeA: safetyPolicy(layout, start, 0), safeB: safetyPolicy(layout, start, 1) };
writeFileSync(new URL('./14-reserve-draw-certificate.json', import.meta.url), JSON.stringify(certificate) + '\n');
console.log(JSON.stringify({ start: certificate.start, rowsA: certificate.safeA.length, rowsB: certificate.safeB.length }));
