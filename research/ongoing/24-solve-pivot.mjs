// Solve the Stage 23 pivot and extract strategies for independent checking.
import { readFileSync, writeFileSync } from 'node:fs';
import { walls, compatible, gridOf, solve, square, encode, pawnChildren, positionCount,
  winA, winB, forEachPosition } from './02-small-studies.mjs';

const input = JSON.parse(readFileSync(new URL('./23-post-pivot-reflection-check.json', import.meta.url)));
const base = input.opening_wall_pairs.flat().map(([kind, col, row]) =>
  walls.find(w => w.label === kind + String.fromCharCode(96 + col) + row));
const cell = name => 9 * (+name[1] - 1) + name.charCodeAt(0) - 97;
const pivot = encode(cell('e5'), cell('e4'), 0);
const afterE6 = encode(cell('e6'), cell('e4'), 1);
const cap = 2500;
const tables = new Map();
const counts = [0, 0, 0];

function keyOf(added, reserve) {
  return added.map(w => w.index).sort((a,b) => a-b).join(',') + '/' + reserve;
}

function layer(added, reserve) {
  const key = keyOf(added, reserve);
  if (tables.has(key)) return tables.get(key);
  const layout = [...base, ...added];
  const grid = gridOf(layout);
  const exits = new Uint8Array(positionCount);
  const remaining = Number(Boolean(reserve & 1)) + Number(Boolean(reserve & 2));
  if (remaining === 0 && counts[0] >= cap) throw Error('Zero-reserve layout cap reached');
  const wallOptions = [[], []];
  for (let side = 0; side < 2; side++) {
    const playerMask = 1 << side;
    if (!(reserve & playerMask)) continue;
    for (const wall of walls) {
      if (!compatible(layout, wall)) continue;
      const child = layer([...added, wall], reserve ^ playerMask);
      wallOptions[side].push({ wall: wall.label, child });
    }
  }
  if (remaining > 0) {
    forEachPosition(grid, (_a, _b, turn, state) => {
      for (const {child} of wallOptions[turn]) {
        if (child.valid[state ^ 1]) exits[state] |= child.outcome[state ^ 1] || 4;
      }
    });
  }
  const { outcome, rank, valid } = solve(grid, exits);
  const table = { key, grid, reserve, added, wallOptions, outcome, rank, valid };
  counts[remaining]++;
  tables.set(key, table);
  return table;
}

function decode(state) {
  if (state === winA || state === winB) return state === winA ? 'A-wins' : 'B-wins';
  return [square(Math.floor(state / 162)), square(Math.floor(state / 2) % 81), state & 1 ? 'B' : 'A'];
}

function children(table, state) {
  const moves = [];
  const a = Math.floor(state / 162), b = Math.floor(state / 2) % 81, turn = state & 1;
  pawnChildren(table.grid, a, b, turn, dest => moves.push({table, dest, wall: null}));
  for (const {wall, child} of table.wallOptions[turn]) {
    if (child.valid[state ^ 1]) moves.push({table: child, dest: state ^ 1, wall});
  }
  return moves;
}

function extract(roots, player, win) {
  const seen = new Set();
  const rows = [];
  function visit(node, state) {
    if (state >= positionCount) {
      if (state !== (player === 1 ? winA : winB)) throw Error('Wrong terminal');
      return;
    }
    const key = node.key + ':' + state;
    if (seen.has(key)) return;
    seen.add(key);
    const allowed = move => {
      const result = move.table.outcome[move.dest];
      if (!win) return result === 0 || result === player;
      return result === player && (move.table !== node || move.table.rank[move.dest] < node.rank[state]);
    };
    let moves = children(node, state);
    let action = null;
    if ((state & 1) + 1 === player) {
      // Prefer a wall when it is favorable. There are only two remaining stocks.
      const choice = moves.find(move => move.wall && allowed(move)) ?? moves.find(allowed);
      if (!choice) throw Error('Missing strategy choice');
      action = [decode(choice.dest), choice.wall];
      moves = [choice];
    }
    const rank = win ? [node.reserve === 3 ? 2 : Number(node.reserve !== 0), node.rank[state]] : null;
    rows.push([decode(state), node.added.map(w => w.label).sort(), node.reserve, action, rank]);
    for (const move of moves) {
      if (!allowed(move)) throw Error('Unexpected opponent child');
      visit(move.table, move.dest);
    }
  }
  for (const {table, dest} of roots) visit(table, dest);
  return { roots: roots.map(({table, dest}) => [decode(dest), table.added.map(w => w.label).sort(), table.reserve]), player: player === 1 ? 'A' : 'B', win, rows };
}

function outcomeName(code) { return ['draw', 'A', 'B'][code]; }
const top = layer([], 3);
const policies = [];
for (const root of [pivot, afterE6]) {
  const player = top.outcome[root];
  const sides = player ? [player] : [1, 2];
  for (const side of sides) policies.push(extract([{table: top, dest: root}], side, player !== 0));
}

const alternatives = children(top, afterE6);
const e6Replies = alternatives.map(({table, dest, wall}) =>
  ({ action: [decode(dest), wall], outcome: outcomeName(table.outcome[dest]) }));
policies.push(extract(alternatives.filter(({table, dest}) => table.outcome[dest] === 1), 1, true));
const summary = { counts, pivot: outcomeName(top.outcome[pivot]), afterE6: outcomeName(top.outcome[afterE6]),
  replyCounts: e6Replies.reduce((acc, {outcome}) => {
    acc[outcome] = (acc[outcome] || 0) + 1;
    return acc;
  }, {}),
  policies: policies.map(p => ({roots: p.roots.length, player: p.player, win: p.win, rows: p.rows.length})) };
const output = { base: base.map(w => w.label), pawnRounds: input.pawn_pivot_prefix, summary, e6Replies, policies };
writeFileSync(new URL('./24-pivot-certificate.json', import.meta.url), JSON.stringify(output) + '\n');
console.log(JSON.stringify(summary));
