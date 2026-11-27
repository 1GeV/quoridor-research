import { readFileSync, writeFileSync } from 'node:fs';
import { walls, compatible, gridOf, pathMask, solve, encode, pawnChildren,
  positionCount, winA, winB } from './02-small-studies.mjs';

const data = JSON.parse(readFileSync('186-d6-e5-direct-frontier-check.json', 'utf8'));
const wallByLabel = new Map(walls.map(wall => [wall.label, wall]));
const reference = data.history.filter(action => /^[HV]/.test(action));
const cell = label => 9 * (Number(label[1]) - 1) + label.charCodeAt(0) - 97;
const a = cell('e6');
const b = cell('g4');

function rankedPolicy(grid, table, root, winner) {
  const rows = [];
  const seen = new Set([root]);
  const queue = [root];
  for (let head = 0; head < queue.length; head++) {
    const current = queue[head];
    const side = current % 2;
    const a = Math.floor(current / 162);
    const b = (current >> 1) % 81;
    if (table.outcome[current] !== winner || !table.rank[current]) {
      throw Error('Invalid fixed-board rank');
    }
    const selected = side + 1 === winner ? table.winningMove[current] : null;
    const successors = [];
    if (selected !== null) successors.push(selected);
    else pawnChildren(grid, a, b, side, child => successors.push(child));
    for (const child of successors) {
      if (child >= positionCount) {
        if (child !== (winner === 1 ? winA : winB)) throw Error('Wrong terminal');
      } else if (!seen.has(child)) {
        seen.add(child);
        queue.push(child);
      }
    }
    rows.push([current, table.rank[current], selected]);
  }
  return { rank: table.rank[root], rows };
}

const pairKeys = new Set();
for (const key of Object.keys(data.second_ply_blockers)) {
  const names = key.split('/');
  if (names.every(label => /^[HV]/.test(label))) pairKeys.add(names.sort().join('/'));
}
if (pairKeys.size !== 138) throw Error('Incorrect fixture count');
const results = {};
for (const pair of [...pairKeys].sort()) {
  const labels = [...reference, ...pair.split('/')];
  const footprint = labels.map(label => wallByLabel.get(label));
  const grid = gridOf(footprint);
  const table = solve(grid);
  const root = encode(a, b, 0);
  if (table.outcome[root] === 1) {
    results[pair] = { wall: null, winnerPolicy: rankedPolicy(grid, table, root, 1) };
    continue;
  }
  if (table.outcome[root] !== 2) throw Error('Unresolved fixed board ' + pair);
  const guard = wallByLabel.get('Va7');
  if (!compatible(footprint, guard)) throw Error('Incompatible repair ' + pair);
  const repaired = gridOf([...footprint, guard]);
  if (!pathMask(repaired, 8)[a] || !pathMask(repaired, 0)[b]) {
    throw Error('Illegal repair ' + pair);
  }
  results[pair] = {
    wall: 'Va7',
    reducedBwinPolicy: rankedPolicy(grid, table, root, 2),
    winnerPolicy: rankedPolicy(repaired, solve(repaired), encode(a, b, 1), 1),
  };
}
writeFileSync('190-d6-two-wall-ranked-policies.json', JSON.stringify({ history: data.history, results }) + '\n');
console.log('Generated', pairKeys.size, 'ranked policies.', Object.entries(results)
  .filter(([, item]) => item.wall)
  .map(([pair, item]) => [pair, item.reducedBwinPolicy.rank, item.winnerPolicy.rank]));
