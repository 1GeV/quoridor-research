import { writeFileSync } from 'node:fs';
import {
  walls, compatible, gridOf, solve, encode, startA, startB,
  positionCount, forEachPosition, pawnChildren, square, pathMask, winA, winB,
} from './02-small-studies.mjs';

const mode = process.argv[2] ?? 'opening';
const opening = encode(startA, startB, 1);
const select = process.argv.slice(3);
const targets = select.length ? select : ['Hd8', 'He7', 'Hd6', 'Vd7', 'Hd4', 'Va1'];
const sortedLabel = (w) => w.map(x => x.label).sort().join(',');
const games = new Map();

function availableOutcomes(placed, spender) {
  const layout = gridOf(placed);
  const exitBits = new Uint8Array(positionCount);
  const count = [0, 0, 0];
  const tables = [];
  for (const wall of walls) {
    if (!compatible(placed, wall)) continue;
    const key = sortedLabel([...placed, wall]);
    let child = games.get(key);
    if (!child) {
      child = solve(gridOf([...placed, wall]));
      if (mode === 'opening') games.set(key, child);
    }
    tables.push({ wall, child });
    forEachPosition(layout, (a, b, turn, parent) => {
      if (turn !== spender) return;
      const next = encode(a, b, 1 - turn);
      if (!child.valid[next]) return;
      const sign = child.outcome[next];
      exitBits[parent] |= sign === 0 ? 4 : sign;
    });
  }
  const local = solve(layout, exitBits);
  forEachPosition(layout, (_a, _b, _turn, parent) => {
    count[local.outcome[parent]]++;
  });
  return { local, count, tables, layout, exitBits };
}

function sampleLine(result) {
  const trace = [];
  let state = opening;
  for (let depth = 0; depth < 64 && state < positionCount; depth++) {
    const a = Math.floor(state / 162);
    const b = Math.floor(state / 2) % 81;
    const turn = state & 1;
    if (result.local.outcome[state] !== 2) break;
    if (turn === 1 && result.local.winningMove[state] === winB) {
      const witness = result.tables.find(({ child }) => child.valid[state ^ 1] && child.outcome[state ^ 1] === 2);
      trace.push({ move: witness ? witness.wall.label : 'B reaches goal', turn: 'B' });
      break;
    }
    let next = result.local.winningMove[state];
    if (turn === 0) {
      next = -1;
      pawnChildren(result.layout, a, b, turn, child => {
        if (next < 0 || result.local.rank[child] > result.local.rank[next]) next = child;
      });
    }
    if (next === winB || next === winA) {
      trace.push({ move: next === winB ? 'B reaches goal' : 'A reaches goal', turn: turn === 0 ? 'A' : 'B' });
      break;
    }
    trace.push({ move: square(turn === 0 ? Math.floor(next / 162) : Math.floor(next / 2) % 81),
      turn: turn === 0 ? 'A' : 'B' });
    state = next;
  }
  return trace;
}

const reports = [];
for (const label of targets) {
  const wall = walls.find(w => w.label === label);
  if (!wall) throw Error('Unknown wall: ' + label);
  const result = availableOutcomes([wall], 1);
  reports.push({ firstWall: label, winner: ['draw', 'A', 'B'][result.local.outcome[opening]],
    rankToGoalOrSecondWall: result.local.rank[opening], stateCountsDrawAB: result.count,
    oneRankDescent: sampleLine(result) });
}
const report = { inventoriesAtRoot: [1, 1], AForcedToOpenWithSpecifiedWall: reports,
  meaningOfRank: 'An absorbing exit omits the time to play the final pawn race.' };
writeFileSync(new URL('./05-one-wall-opening.json', import.meta.url), JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report, null, 2));

