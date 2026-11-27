import { writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { walls, compatible, gridOf, solve, encode, square, startA, startB, root,
  forEachPosition, positionCount, winA, winB, pawnChildren } from './02-small-studies.mjs';

const wallTransform = Array.from({ length: 4 }, (_, id) =>
  walls.map(w => walls[2 * (8 * ((id & 2) ? 7 - w.row : w.row)
    + ((id & 1) ? 7 - w.col : w.col)) + Number(!w.horizontal)]));

function transformCell(cell, map) {
  const col = cell % 9;
  const row = Math.floor(cell / 9);
  return 9 * ((map & 2) ? 8 - row : row) + ((map & 1) ? 8 - col : col);
}

const stateTransform = Array.from({ length: 4 }, (_, map) => {
  const states = new Int16Array(positionCount);
  for (let a = 0; a < 81; a++) {
    for (let b = 0; b < 81; b++) {
      for (let t = 0; t < 2; t++) {
        states[encode(a, b, t)] = (map & 2)
          ? encode(transformCell(b, map), transformCell(a, map), t ^ 1)
          : encode(transformCell(a, map), transformCell(b, map), t);
      }
    }
  }
  return states;
});

function swapSign(sign, map) {
  return (map & 2) && (sign === 1 || sign === 2) ? 3 - sign : sign;
}

function twoWallTable(w, v) {
  let lowKey = Infinity;
  let chosenMap = -1;
  let chosenWalls;
  for (let map = 0; map < 4; map++) {
    const first = wallTransform[map][w.index];
    const second = wallTransform[map][v.index];
    const key = 128 * Math.min(first.index, second.index) + Math.max(first.index, second.index);
    if (key < lowKey) {
      lowKey = key;
      chosenMap = map;
      chosenWalls = [first, second];
    }
  }
  let labels = twoWalls.get(lowKey);
  if (labels === undefined) {
    const solved = solve(gridOf(chosenWalls));
    labels = { labels: solved.outcome, ranks: solved.rank };
    for (let s = 0; s < positionCount; s++) if (!solved.valid[s]) labels.labels[s] = 255;
    twoWalls.set(lowKey, labels);
  }
  return { table: labels, map: chosenMap };
}

function addExits(parentGrid, mover, exits, exitReader) {
  forEachPosition(parentGrid, (_a, _b, turn, parent) => {
    if (turn !== mover) return;
    const sign = exitReader(parent ^ 1);
    if (sign !== 255) exits[parent] |= sign === 0 ? 4 : sign;
  });
}

function oneWallTableWithBReserve(w) {
  const chosen = (w.col >= 4) ? wallTransform[1][w.index] : w;
  let labels = oneWalls.get(chosen.index);
  if (labels === undefined) {
    const grid = gridOf([chosen]);
    const exits = new Uint8Array(positionCount);
    for (const w2 of walls) {
      if (!compatible([chosen], w2)) continue;
      const child = twoWallTable(chosen, w2);
      addExits(grid, 1, exits, s => swapSign(child.table.labels[stateTransform[child.map][s]], child.map));
    }
    const result = solve(grid, exits);
    labels = { labels: result.outcome, ranks: result.rank };
    for (let s = 0; s < positionCount; s++) if (!result.valid[s]) labels.labels[s] = 255;
    oneWalls.set(chosen.index, labels);
  }
  return labels;
}

const twoWalls = new Map();
const oneWalls = new Map();
const grid = gridOf([]);
const exits = new Uint8Array(positionCount);
const rootWallLabels = {};
for (const w of walls) {
  const reflected = wallTransform[2][w.index];
  const mapA = w.col >= 4 ? 1 : 0;
  const mapB = reflected.col >= 4 ? 3 : 2;
  const layerA = oneWallTableWithBReserve(w);
  const layerB = oneWallTableWithBReserve(reflected);
  addExits(grid, 0, exits, s => layerA.labels[stateTransform[mapA][s]]);
  addExits(grid, 1, exits, s => swapSign(layerB.labels[stateTransform[mapB][s]], mapB));
  rootWallLabels[w.label] = layerA.labels[stateTransform[mapA][root ^ 1]];
}

const solved = solve(grid, exits);
const rootMoves = {};
pawnChildren(grid, startA, startB, 0, state => {
  rootMoves[square(Math.floor(state / 162))] =
    { sign: solved.outcome[state], compressedRank: solved.rank[state] };
});
const stateCounts = [0, 0, 0];
for (let s = 0; s < positionCount; s++) {
  if (solved.valid[s]) stateCounts[solved.outcome[s]]++;
}
const report = {
  inventories: [1, 1],
  winnerEncoding: { 0: 'draw', 1: 'A', 2: 'B' },
  root: { sign: solved.outcome[root], compressedRank: solved.rank[root] },
  rootMoves,
  rootWallOutcomeCounts: [0, 1, 2].map(x => Object.values(rootWallLabels).filter(y => y === x).length),
  rootWallLabels,
  stateCounts,
  checkedOneWallCopies: oneWalls.size,
  checkedTwoWallCopies: twoWalls.size,
  compressedRankExplanation: 'Ranks stop at the first wall. Its exact outcome is independently calculated through the remaining layers.',
  rootTableSha256: createHash('sha256').update(solved.outcome).digest('hex'),
};
writeFileSync(new URL('./06-one-wall-each.json', import.meta.url), JSON.stringify(report, null, 2) + '\n');
const { rootWallLabels: _omitted, ...compact } = report;
console.log(JSON.stringify(compact, null, 2));

function tableForState(aWall, bWall, state) {
  if (aWall < 0 && bWall < 0) {
    return [solved.outcome[state], solved.rank[state]];
  }
  if (aWall >= 0 && bWall >= 0) {
    const { map, table } = twoWallTable(walls[aWall], walls[bWall]);
    const id = stateTransform[map][state];
    return [swapSign(table.labels[id], map), table.ranks[id]];
  }
  const flip = aWall < 0 ? 2 : 0;
  const seenWall = wallTransform[flip][Math.max(aWall, bWall)];
  const map = flip | Number(seenWall.col >= 4);
  const table = oneWallTableWithBReserve(seenWall);
  const id = stateTransform[map][state];
  return [swapSign(table.labels[id], map), table.ranks[id]];
}

const gridMemo = new Map();
const nodeMemo = new Map();
const certificationRoot = [root, -1, -1];

function visit(state, aWall, bWall) {
  if (state === winB) return 0;
  if (state === winA) throw Error('A victory present in the alleged B certificate.');
  const identifier = [state, aWall, bWall].join(',');
  if (nodeMemo.has(identifier)) return nodeMemo.get(identifier).bound;
  const [sign, ourRank] = tableForState(aWall, bWall, state);
  if (sign !== 2 || ourRank === 0) throw Error('Invalid B certificate state: ' + identifier);
  const a = Math.floor(state / 162);
  const b = Math.floor(state / 2) % 81;
  const turn = state & 1;
  const ownWall = turn === 0 ? aWall : bWall;
  const present = [aWall, bWall].filter(index => index >= 0).map(index => walls[index]);
  const gridKey = present.map(w => w.index).sort((x, y) => x - y).join(',');
  if (!gridMemo.has(gridKey)) gridMemo.set(gridKey, gridOf(present));
  const here = gridMemo.get(gridKey);
  const branches = [];
  pawnChildren(here, a, b, turn, child => {
    const nextMove = child >= positionCount ? -2
      : (turn === 0 ? Math.floor(child / 162) : Math.floor(child / 2) % 81);
    if (child === winB) branches.push({ child, aWall, bWall, move: nextMove, estimate: 1 });
    else if (child === winA) branches.push({ child, aWall, bWall, move: nextMove, estimate: Infinity });
    else {
      const [winner, rank] = tableForState(aWall, bWall, child);
      const estimate = winner === 2 && rank < ourRank ? rank + 1 : Infinity;
      branches.push({ child, aWall, bWall, move: nextMove, estimate });
    }
  });
  if (ownWall < 0) {
    for (const w of walls) {
      if (!compatible(present, w)) continue;
      const nextA = turn === 0 ? w.index : aWall;
      const nextB = turn === 1 ? w.index : bWall;
      const [winner, rank] = tableForState(nextA, nextB, state ^ 1);
      if (winner === 255) continue;
      const estimate = winner === 2 ? rank + 1 : Infinity;
      branches.push({ child: state ^ 1, aWall: nextA, bWall: nextB, move: 81 + w.index, estimate });
    }
  }
  if (!branches.length) throw Error('Nonterminal has no move.');
  let plan = branches;
  if (turn === 1) {
    plan = [branches.reduce((best, item) => item.estimate < best.estimate ? item : best)];
  }
  let bound = 0;
  for (const option of plan) {
    if (!Number.isFinite(option.estimate)) throw Error('Rank does not decrease in B certificate at ' + identifier);
    bound = Math.max(bound, 1 + visit(option.child, option.aWall, option.bWall));
  }
  nodeMemo.set(identifier, { move: turn === 0 ? -1 : plan[0].move, bound });
  return bound;
}

const bound = visit(...certificationRoot);
const rows = Array.from(nodeMemo, ([identifier, { move, bound }]) =>
  [...identifier.split(',').map(Number), bound, move]);
const certificate = { inventories: [1, 1], root: certificationRoot, winner: 'B',
  upperBoundHalfTurns: bound, rows };
writeFileSync(new URL('./08-one-wall-each-certificate.json', import.meta.url), JSON.stringify(certificate) + '\n');
console.log(JSON.stringify({ certificateRows: rows.length, upperBoundHalfTurns: bound }));
