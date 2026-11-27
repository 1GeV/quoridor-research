import assert from 'node:assert/strict';
import {createReadStream, readFileSync, writeFileSync} from 'node:fs';
import {createInterface} from 'node:readline';
import {compatible, encode, gridOf, pawnChildren, positionCount, solve, square, walls, winA, winB}
  from './02-small-studies.mjs';
import {makeProjectedPawnMoves} from './frontier-parallel-last-wall.mjs';

const [summary] = JSON.parse(readFileSync(new URL('./slice-c4-three-wall-proof-summary.json', import.meta.url)));
const [rawCount = '32', mode = 'ordered'] = process.argv.slice(2);
const groupLimit = Number(rawCount);
assert(Number.isSafeInteger(groupLimit) && groupLimit > 0);
assert(['ordered', 'high-rank', 'rank-transfer'].includes(mode));
const runName = mode + '-' + groupLimit;
const output = new URL('./slice-c4-fourth-wall-probe-' + runName + '.json', import.meta.url);
const fixtures = new URL('./frontier-vb7-c4-fourth-wall-cases-' + runName + '.json', import.meta.url);
const byName = new Map(walls.map(wall => [wall.label, wall]));
const base = summary.history.flatMap(action => byName.has(action) ? [byName.get(action)] : []);
const decode = index => [Math.floor(index / 162), Math.floor(index / 2) % 81, index & 1];
const squareIndex = label => (Number(label[1]) - 1) * 9 + label.charCodeAt(0) - 97;
const key = (indices, index) => indices.join(',') + '/' + index;
const readGroups = () => createInterface({
  input: createReadStream(new URL('./slice-c4-three-wall-proof.jsonl', import.meta.url)),
  crlfDelay: Infinity,
});

async function* groups() {
  const byRank = [];
  for await (const line of readGroups()) {
    const [stock, indices, rows] = JSON.parse(line);
    if (stock !== 0) continue;
    if (mode !== 'high-rank') {
      yield [indices, rows];
      continue;
    }
    let priority = 0;
    for (let i = 0; i < rows.length; i += 3) {
      if (rows[i] & 1) priority = Math.max(priority, rows[i + 1]);
    }
    byRank[priority] ??= [];
    if (byRank[priority].length < groupLimit) byRank[priority].push([indices, rows]);
  }
  for (let rank = byRank.length - 1; rank >= 0; rank--) {
    if (byRank[rank]) yield* byRank[rank];
  }
}

// Reuse the old rank on the subset of pawn positions already in the checked
// policy. Look at every legal move in each layout, including new diagonals.
function transferable(graph, options, records) {
  const moves = makeProjectedPawnMoves(graph, options);
  const complete = (1n << BigInt(options.length)) - 1n;
  const ranked = [];
  const ranks = new Map();
  const accepted = new Map([[winA, complete], [winB, 0n]]);
  for (let i = 0; i < records.length; i += 3) {
    const [index, rank] = [records[i], records[i + 1]];
    ranked.push(index);
    ranks.set(index, rank);
  }
  ranked.sort((left, right) => ranks.get(left) - ranks.get(right));
  function combine(index, childValueFor) {
    const [a, b, turn] = decode(index);
    let value = turn ? complete : 0n;
    let movable = 0n;
    for (const [dest, legal] of moves(a, b, turn)) {
      const child = turn
        ? (dest < 9 ? winB : encode(a, dest, 0))
        : (dest >= 72 ? winA : encode(dest, b, 1));
      const childValue = childValueFor(child);
      movable |= legal;
      if (turn) value &= ~(legal & ~childValue);
      else value |= legal & childValue;
      if (value === (turn ? 0n : complete)) break;
    }
    return turn ? value & movable : value;
  }
  for (const index of ranked) {
    const rank = ranks.get(index);
    accepted.set(index, combine(index, child =>
      child >= positionCount || ranks.get(child) < rank ? accepted.get(child) ?? 0n : 0n));
  }
  const repairs = [accepted, new Map(), new Map(), new Map()];
  function extend(index, depth) {
    const saved = repairs[depth].get(index);
    if (saved !== undefined) return saved;
    const known = accepted.get(index) ?? 0n;
    if (!depth || known === complete || index >= positionCount) return known;
    const repaired = known | combine(index, child => extend(child, depth - 1));
    repairs[depth].set(index, repaired);
    return repaired;
  }
  return index => extend(index, 3);
}

const tested = {groups: 0, rankTransfers: 0, postWallTables: 0, legalEdges: 0, aWins: 0, bWins: 0, draws: 0};
const hits = [];
const reportedSlots = new Set();
scan: for await (const [indices, rows] of groups()) {
  tested.groups++;
  const layout = [...base, ...indices.map(index => walls[index])];
  const defenses = [];
  for (let i = 0; i < rows.length; i += 3) {
    if (rows[i] & 1) defenses.push(rows[i]);
  }
  const options = walls.filter(wall => compatible(layout, wall));
  const transfer = mode === 'rank-transfer' ? transferable(gridOf(layout), options, rows) : null;
  const transferableFrom = transfer
    && new Map(defenses.map(index => [index, transfer(index - 1)]));
  if (defenses.length) for (const [option, wall] of options.entries()) {
    const bit = 1n << BigInt(option);
    const unresolved = !transferableFrom ? defenses : defenses.filter(index => {
      if (!(transferableFrom.get(index) & bit)) return true;
      tested.rankTransfers++;
      return false;
    });
    if (!unresolved.length) continue;
    const table = solve(gridOf([...layout, wall]));
    tested.postWallTables++;
    for (const index of unresolved) {
      const after = index - 1;
      if (!table.valid[after]) continue;
      tested.legalEdges++;
      const value = table.outcome[after];
      tested[['draws', 'aWins', 'bWins'][value]]++;
      if (value === 1 || reportedSlots.has(wall.index)) continue;
      reportedSlots.add(wall.index);
      hits.push({indices, index, wall: wall.label, value, rank: table.rank[after]});
      if (hits.length === 8) break scan;
    }
  }
  if (tested.groups % 1000 === 0) console.log(JSON.stringify(tested));
  if (tested.groups === groupLimit) break;
}

// Reconstruct concrete prefixes. Keeping only subsets of the three target
// walls preserves every prefix that could lead to a selected defense node.
const proofGroups = new Map();
for await (const line of readGroups()) {
  const [, indices, rows] = JSON.parse(line);
  if (!hits.some(hit => indices.every(index => hit.indices.includes(index)))) continue;
  const actions = new Map();
  for (let i = 0; i < rows.length; i += 3) actions.set(rows[i], rows[i + 2]);
  proofGroups.set(indices.join(','), {
    graph: gridOf([...base, ...indices.map(index => walls[index])]),
    actions,
  });
}

function precedingActions(hit) {
  const [a, b] = summary.position.map(squareIndex);
  const pending = [{indices: [], index: encode(a, b, 0), parent: null, action: null}];
  const targetKey = key(hit.indices, hit.index);
  const seen = new Set([key([], pending[0].index)]);
  for (const state of pending) {
    const {indices, index} = state;
    if (key(indices, index) === targetKey) {
      const actions = [];
      for (let current = state; current.parent; current = current.parent) actions.push(current.action);
      return actions.reverse();
    }
    const [a, b, turn] = decode(index);
    const group = proofGroups.get(indices.join(','));
    const prescribed = group.actions.get(index);
    assert.notEqual(prescribed, undefined);
    function enqueue(next, child, action) {
      const childKey = key(next, child);
      if (seen.has(childKey)) return;
      seen.add(childKey);
      pending.push({indices: next, index: child, parent: state, action});
    }
    pawnChildren(group.graph, a, b, turn, child => {
      if (child >= positionCount || (!turn && child !== prescribed)) return;
      enqueue(indices, child, square(decode(child)[turn]));
    });
    if (!turn) continue;
    for (const wall of hit.indices) {
      if (indices.includes(wall)) continue;
      const next = [...indices, wall].sort((left, right) => left - right);
      const child = index - 1;
      const placed = proofGroups.get(next.join(','));
      if (!placed?.actions.has(child)) continue;
      // Both goal paths exist if the post-placement position has a proof row.
      enqueue(next, child, walls[wall].label);
    }
  }
  throw new Error('No certificate path to the selected fourth-wall defense');
}

const witnesses = hits.map(hit => {
  const preceding = precedingActions(hit);
  return {
    position: decode(hit.index).slice(0, 2).map(square),
    extraWalls: hit.indices.map(index => walls[index].label),
    fourthWall: hit.wall,
    after: [...preceding, hit.wall],
    zeroStockOutcome: ['draw', 'A', 'B'][hit.value],
    zeroStockRank: hit.rank,
  };
});
writeFileSync(output, JSON.stringify({mode, groupLimit, tested, witnesses}, null, 2) + '\n');
writeFileSync(fixtures, JSON.stringify(witnesses.map((witness, i) => ({
  name: 'Fourth-wall continuation ' + (i + 1) + ' / ' + witness.fourthWall,
  history: [...summary.history, ...witness.after],
})), null, 2) + '\n');
console.log(JSON.stringify({mode, groupLimit, tested, witnesses}, null, 2));
