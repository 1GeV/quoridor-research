// Extract a ranked policy from the existing last-wall and pawn-only solvers.
import {readFileSync, writeFileSync} from 'node:fs';
import {encode, gridOf, pawnChildren, positionCount, solve, square, walls, winA, winB} from './02-small-studies.mjs';
import {makeParallelLastWall} from './frontier-parallel-last-wall.mjs';

const read = file => JSON.parse(readFileSync(new URL(file, import.meta.url), 'utf8').replace(/^\uFEFF/, ''));
const prior = read('254-vd4-hb7-repair-envelope-check.json');
const pocket = read('253-vd4-hb7-strip-obstruction-check.json');
const byLabel = new Map(walls.map(wall => [wall.label, wall]));
const hc7 = process.argv.includes('--hc7');
const cut = hc7 ? 'Hc7' : 'Hb7';
const setup = [...pocket.history_before_c7, 'c7', cut, 'Vb3'];
const requested = hc7 ? prior.legal_cut_B_squares : prior.open;
const filename = hc7 ? '256-vd4-hc7-policy.json' : '255-vd4-hb7-near-policy.json';
const board = setup.filter(move => byLabel.has(move)).map(move => byLabel.get(move));
const model = makeParallelLastWall(board, 0, {nodeLimit: 150000});
const limit = 24;
const cell = name => 9 * (Number(name[1]) - 1) + name.charCodeAt(0) - 97;
const split = pos => [Math.floor(pos / 162), Math.floor(pos / 2) % 81, pos & 1];
const require = condition => {
  if (!condition) throw Error('Cannot extract the bounded policy on this state.');
};
const grid = gridOf(board);
const live = new Map();
const boards = new Map();

function spent(wall, pos, ceiling) {
  if (!boards.has(wall)) {
    const grid = gridOf([...board, byLabel.get(wall)]);
    boards.set(wall, {grid, table: solve(grid), rows: new Map()});
  }
  const {grid, table, rows} = boards.get(wall);
  const rank = table.rank[pos];
  require(table.outcome[pos] === 1 && rank > 0 && rank <= ceiling);
  if (rows.has(pos)) return;
  const [a, b, turn] = split(pos);
  const chosen = turn ? null : table.winningMove[pos];
  const action = chosen === winA ? 'A-wins' : chosen === null ? null : square(split(chosen)[0]);
  rows.set(pos, [pos, rank, action]);
  if (!turn) {
    if (chosen !== winA) spent(wall, chosen, rank - 1);
    return;
  }
  pawnChildren(grid, a, b, turn, next => spent(wall, next, rank - 1));
}

function visit(pos, rank) {
  const key = [pos, rank].join('/');
  if (live.has(key)) return;
  const [a, b, turn] = split(pos);
  require(rank > 0);
  const children = [];
  pawnChildren(grid, a, b, turn, next => children.push(next));
  if (turn) {
    live.set(key, [pos, rank, null]);
    require(!children.includes(winB));
    for (const child of children) visit(child, rank - 1);
    for (const label of model.legalLastWalls(a, b)) {
      spent(label, encode(a, b, 0), rank - 1);
    }
    return;
  }
  const chosen = children.find(child => {
    if (child === winA) return true;
    if (child >= positionCount) return false;
    return model.force(...split(child), rank - 1) === true;
  });
  require(chosen !== undefined);
  const action = chosen === winA ? 'A-wins' : square(split(chosen)[0]);
  live.set(key, [pos, rank, action]);
  if (chosen !== winA) visit(chosen, rank - 1);
}

const roots = {};
for (const name of requested) {
  const pos = encode(cell('c7'), cell(name), 1);
  require(model.force(...split(pos), limit) === true);
  roots[name] = [pos, limit];
  visit(pos, limit);
}
const spentRows = Object.fromEntries([...boards].map(([label, {rows}]) => [label, [...rows.values()]]));
const liveRows = [...live.values()];
require(liveRows.length + Object.values(spentRows).reduce((sum, rows) => sum + rows.length, 0) < 80000);
const out = {roots, live: liveRows, spent: spentRows};
if (process.argv.includes('--record')) {
  writeFileSync(new URL(filename, import.meta.url), JSON.stringify(out) + '\n');
}
console.log('Policy roots', roots, 'live rows', liveRows.length, 'spent boards', boards.size,
  'spent rows', Object.values(spentRows).reduce((sum, rows) => sum + rows.length, 0),
  'projected discovery visits', model.nodes());
