import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import {walls, compatible, gridOf, solve, encode, positionCount, winA, winB,
  pawnChildren, forEachPosition} from './02-small-studies.mjs';

const data = JSON.parse(readFileSync(new URL('./186-d6-e5-direct-frontier-check.json', import.meta.url)));
const byName = new Map(walls.map(wall => [wall.label, wall]));
const reference = data.history.filter(action => /^[HV]/.test(action)).map(label => byName.get(label));
const cell = name => 9 * (Number(name[1]) - 1) + name.charCodeAt(0) - 97;
const pawns = state => [Math.floor(state / 162), (state >> 1) % 81, state & 1];
const guard = byName.get('Va7');
const roots = new Map();
for (const order of Object.keys(data.second_ply_blockers)) {
  const [first, second] = order.split('/');
  if (/^[HV]/.test(first) === /^[HV]/.test(second)) continue;
  const [wall, b] = /^[HV]/.test(first) ? [first, second] : [second, first];
  if (!roots.has(wall)) roots.set(wall, new Set());
  roots.get(wall).add(encode(cell('e6'), cell(b), 0));
}
assert.deepEqual([...roots.keys()].sort(), ['Hd5', 'He5']);
roots.set('Vd6', new Set([encode(cell('d6'), cell('g4'), 0)]));

function trace(grid, table, starts, onB = () => {}) {
  const seen = new Set(starts);
  const queue = [...seen];
  const rows = [];
  for (let head = 0; head < queue.length; head++) {
    const state = queue[head];
    const [a, b, side] = pawns(state);
    assert.equal(table.outcome[state], 1);
    const rank = table.rank[state];
    assert(rank > 0);
    const move = side ? null : table.winningMove[state];
    rows.push([state, rank, move]);
    const visit = child => {
      if (child === winA) return;
      assert(child < positionCount && table.rank[child] < rank);
      if (seen.has(child)) return;
      seen.add(child);
      queue.push(child);
    };
    if (side) {
      pawnChildren(grid, a, b, side, visit);
      onB(state);
    } else visit(move);
  }
  return rows;
}

function oneLiveWall(first, starts) {
  const base = [...reference, byName.get(first)];
  const board = gridOf(base);
  const exits = new Uint8Array(positionCount);
  const positions = [];
  forEachPosition(board, (a, b, side, state) => {
    if (side) positions.push(state);
  });
  const continuations = walls.filter(wall => compatible(base, wall)).map(wall => {
    const nextLayout = [...base, wall];
    const nextBoard = gridOf(nextLayout);
    const spent = solve(nextBoard, undefined, false);
    const guardedBoard = compatible(nextLayout, guard) ? gridOf([...nextLayout, guard]) : null;
    const guarded = guardedBoard ? solve(guardedBoard, undefined, false) : null;
    for (const state of positions) {
      if (!spent.valid[state - 1] || spent.outcome[state - 1] === 1) continue;
      if (guarded?.outcome[state] === 1) continue;
      exits[state] |= 2;
    }
    return {wall, nextBoard, spent, guardedBoard, guarded, direct: [], repaired: []};
  });
  const live = solve(board, exits);
  const rows = trace(board, live, starts, state => {
    for (const item of continuations) {
      if (!item.spent.valid[state - 1]) continue;
      if (item.spent.outcome[state - 1] === 1) item.direct.push(state - 1);
      else {
        assert.equal(item.guarded?.outcome[state], 1);
        item.repaired.push(state);
      }
    }
  });
  const after = {};
  for (const item of continuations) {
    if (!item.direct.length && !item.repaired.length) continue;
    after[item.wall.label] = {
      direct: trace(item.nextBoard, item.spent, item.direct),
      repaired: trace(item.guardedBoard, item.guarded, item.repaired),
      repairRoots: item.repaired,
    };
  }
  console.log(first, starts.size, 'roots,', rows.length, 'live states,',
    Object.keys(after).length, 'reachable last wall placements,',
    Object.values(after).reduce((sum, item) => sum + item.repairRoots.length, 0), 'guard uses');
  return {rows, after};
}

const cases = Object.fromEntries([...roots].sort().map(([key, starts]) => [key, oneLiveWall(key, starts)]));
writeFileSync(new URL('./191-d6-one-wall-ranked-policies.json', import.meta.url),
  JSON.stringify({history: data.history, cases}) + '\n');
