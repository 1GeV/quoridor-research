import { readFileSync, renameSync, writeFileSync } from 'node:fs';
import { compatible, encode, gridOf, pathMask, pawnChildren, positionCount,
  solve, square, walls, winA, winB } from './02-small-studies.mjs';
import { makeParallelLastWall } from './frontier-parallel-last-wall.mjs';

const [input, output, family = "cuts"] = process.argv.slice(2);
if (!input || !output || !['cuts', 'preserve', 'complete'].includes(family)) throw new Error('Usage: node SCRIPT FIXTURES CERTIFICATE [cuts|preserve|complete]');
const fixtures = JSON.parse(readFileSync(input, 'utf8').replace(/^\uFEFF/, ''));
const limit = 24;
const byName = new Map(walls.map(wall => [wall.label, wall]));
const cell = label => 9 * (Number(label[1]) - 1) + label.charCodeAt(0) - 97;
const from = encode(cell('c7'), cell(fixtures.defender_square), 1);
const decode = key => [Math.floor(key / 162), Math.floor(key / 2) % 81, key & 1];
const actionForA = key => key === winA ? 'A-wins' : square(decode(key)[0]);

function makeBoard(name) {
  const placed = fixtures.histories[name].filter(label => byName.has(label)).map(label => byName.get(label));
  const grid = gridOf(placed);
  const lastWalls = walls.filter(wall => compatible(placed, wall)).map(wall => {
    const after = gridOf([...placed, wall]);
    return {name: wall.label, grid: after, routeA: pathMask(after, 8), routeB: pathMask(after, 0)};
  });
  return {name, placed, grid, lastWalls};
}

function legalLast(board, a, b) {
  return board.lastWalls.filter(last => last.routeA[a] && last.routeB[b]);
}

function pawns(board, a, b, side) {
  const result = new Set();
  pawnChildren(board.grid, a, b, side, child => result.add(child));
  return result;
}

function postTable(last) {
  last.table ??= solve(last.grid);
  return last.table;
}

// One full pre-spend strategy across the group. The defender pawn union can
// admit extra histories, so any returned win holds for every actual layout.
function sharedSearch(group) {
  const levels = Array.from({length: limit + 1}, () => new Map());
  let visits = 0;
  const budget = 12000;
  function choose(pos, depth) {
    if (pos === winA) return true;
    if (!depth || pos === winB) return false;
    const memo = levels[depth];
    if (memo.has(pos)) return memo.get(pos) !== false;
    if (++visits > budget) throw new Error('shared node cap');
    const [a, b, side] = decode(pos);
    const moves = group.map(board => pawns(board, a, b, side));
    let result = false;
    if (side === 0) {
      for (const candidate of moves[0]) {
        if (moves.every(set => set.has(candidate)) && choose(candidate, depth - 1)) {
          result = candidate;
          break;
        }
      }
    } else if (moves.every(set => set.size > 0) &&
        group.every(board => legalLast(board, a, b).every(last => {
          const table = postTable(last);
          const child = encode(a, b, 0);
          return table.outcome[child] === 1 && table.rank[child] < depth;
        }))) {
      const replies = new Set(moves.flatMap(set => [...set]));
      if ([...replies].every(child => choose(child, depth - 1))) result = null;
    }
    memo.set(pos, result);
    return result !== false;
  }
  let outcome;
  try {
    outcome = choose(from, limit) ? 'win' : 'open';
  } catch (error) {
    if (error.message !== 'shared node cap') throw error;
    outcome = 'capped';
  }
  return {outcome, levels, visits};
}

function certificate(group, levels) {
  const live = new Map();
  const spent = {};
  for (const board of group) {
    const visited = new Set();
    const outputs = new Map();
    function extractSpent(last, pos, depth) {
      const table = postTable(last);
      const rank = table.rank[pos];
      if (table.outcome[pos] !== 1 || !rank || rank > depth) throw new Error('Invalid spent rank');
      if (!outputs.has(last.name)) outputs.set(last.name, new Map());
      const rows = outputs.get(last.name);
      if (rows.has(pos)) return;
      const [a, b, side] = decode(pos);
      const action = side ? null : table.winningMove[pos];
      rows.set(pos, [pos, rank, side ? null : actionForA(action)]);
      if (side) {
        pawnChildren(last.grid, a, b, side, child => extractSpent(last, child, rank - 1));
      } else if (action !== winA) {
        extractSpent(last, action, rank - 1);
      }
    }
    function extractLive(pos, depth) {
      if (pos === winA) return;
      const key = depth * positionCount + pos;
      if (visited.has(key)) return;
      visited.add(key);
      const [a, b, side] = decode(pos);
      const action = levels[depth].get(pos);
      if (action === false || action === undefined) throw new Error('Missing live move');
      live.set(key, [pos, depth, side ? null : actionForA(action)]);
      if (side) {
        for (const child of pawns(board, a, b, side)) extractLive(child, depth - 1);
        for (const last of legalLast(board, a, b)) extractSpent(last, encode(a, b, 0), depth - 1);
      } else {
        extractLive(action, depth - 1);
      }
    }
    extractLive(from, limit);
    spent[board.name] = Object.fromEntries([...outputs].map(([label, rows]) => [label, [...rows.values()]]));
  }
  return {defender_square: fixtures.defender_square, group: group.map(board => board.name),
    horizon: limit, live: [...live.values()], spent};
}

const cuts = ['Hb7', 'Hc7'];
const order = Object.keys(fixtures.histories).filter(name => family !== 'preserve' || !cuts.includes(name)).sort();
for (const name of cuts.slice().reverse()) {
  const index = order.indexOf(name);
  if (index >= 0) order.unshift(...order.splice(index, 1));
}
const [a, b, side] = decode(from);
const single = {};
const winners = [];
for (const name of order) {
  const board = makeBoard(name);
  const model = makeParallelLastWall(board.placed, 0, {nodeLimit: 40000});
  const pass = model.force(a, b, side, limit);
  single[name] = {result: pass === true ? 'win' : pass === false ? 'open' : 'capped',
    nodes: model.nodes()};
  if (pass === true) winners.push(board);
}
if (family === 'complete') {
  if (winners.length !== order.length) throw new Error('Individual checks left open wall replies.');
  let pending = winners;
  const batches = [];
  while (pending.length) {
    const group = [];
    const deferred = [];
    let best;
    for (const board of pending) {
      if (group.length === 12) {
        deferred.push(board);
        continue;
      }
      const trial = sharedSearch([...group, board]);
      if (trial.outcome === 'win') {
        group.push(board);
        best = trial;
      } else {
        deferred.push(board);
        for (const last of board.lastWalls) delete last.table;
      }
    }
    if (!best) throw new Error('Could not certify the next layout batch.');
    const file = output + '-' + (batches.length + 1) + '.json';
    writeFileSync(file + '.tmp', JSON.stringify(certificate(group, best.levels)) + '\n');
    renameSync(file + '.tmp', file);
    batches.push({file, layouts: group.map(board => board.name), shared_visits: best.visits});
    console.log(JSON.stringify(batches.at(-1)));
    for (const board of group) for (const last of board.lastWalls) delete last.table;
    pending = deferred;
  }
  writeFileSync(output + '-index.json', JSON.stringify({batches, screened: order.length}, null, 2) + '\n');
  process.exit(0);
}

const group = [];
const trials = [];
let best;
for (const board of winners) {
  const trial = sharedSearch([...group, board]);
  trials.push({added: board.name, result: trial.outcome, visits: trial.visits});
  if (trial.outcome === 'win') {
    group.push(board);
    best = trial;
    if (group.length >= 6) break; // Bound certificate storage for this pilot.
  } else {
    // Avoid retaining large tablebases from rejected trial boards.
    for (const last of board.lastWalls) delete last.table;
  }
}
if (!best) throw new Error('No shared policy found');
const report = {...certificate(group, best.levels), screening: single, group_trials: trials};
writeFileSync(output + '.tmp', JSON.stringify(report) + '\n');
renameSync(output + '.tmp', output);
console.log(JSON.stringify({group: report.group, live: report.live.length, trials,
  singletonWins: winners.length, screened: order.length}));
