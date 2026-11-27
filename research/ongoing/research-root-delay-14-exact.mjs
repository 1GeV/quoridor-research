import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {guaranteedMask} from './research-root-delay-14.mjs';
import {readFileSync, writeFileSync} from 'node:fs';
import {compatible, gridOf, pathMask, pawnChildren, positionCount, square,
  startA, startB, walls, winA} from './02-small-studies.mjs';

const byLabel = new Map(walls.map(wall => [wall.label, wall]));
const guards = ['Hd8', 'He8'].map(label => byLabel.get(label));
const early = byLabel.get('Hd2');
const geometry = new Map();
const twoWallExits = new Map();
const horizon = process.argv.includes('--fifteen') ? 15 : 14;
const allCrossings = process.argv.includes('--all-crossings');
const corridorSix = process.argv.includes('--corridor-six');
const rungPrune = allCrossings || process.argv.includes('--rung-prune');
const suffixPrune = rungPrune || process.argv.includes('--suffix-prune');
const readOptionCount = (option, fallback) => {
  const arg = process.argv.find(value => value.startsWith('--' + option + '='));
  if (!arg) return fallback;
  const count = Number(arg.slice(arg.indexOf('=') + 1));
  assert(Number.isSafeInteger(count) && count >= 0, arg);
  return count;
};
const startIndex = readOptionCount('start', 0);
const countLimit = readOptionCount('count', Infinity);
const stockRoots = process.argv.slice(2).filter(value => !value.startsWith('--')).map(Number);
const commandLine = process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url;

function distanceToGoal(grid) {
  const distance = new Int8Array(81).fill(-1);
  const queue = [];
  for (let cell = 72; cell < 81; cell++) {
    distance[cell] = 0;
    queue.push(cell);
  }
  for (const cell of queue) {
    for (let direction = 0; direction < 4; direction++) {
      const target = grid[cell * 4 + direction];
      if (target < 0 || distance[target] >= 0) continue;
      distance[target] = distance[cell] + 1;
      queue.push(target);
    }
  }
  return distance;
}

function geometryOf(layout) {
  const key = layout.map(wall => wall.index).join(',');
  const cached = geometry.get(key);
  if (cached) return cached;
  if (geometry.size >= 12000) geometry.clear();
  const grid = gridOf(layout);
  const layer = {layout, grid, key, distance: distanceToGoal(grid), bRoute: pathMask(grid, 0)};
  if (allCrossings) {
    layer.crossings = new Uint16Array(9);
    for (let rank = 1; rank <= 8; rank++) {
      for (let file = 0; file < 9; file++) {
        if (grid[4 * ((rank - 1) * 9 + file) + 2] >= 0) layer.crossings[rank] |= 1 << file;
      }
    }
  }
  geometry.set(key, layer);
  return layer;
}

function place(layer, wall, a, b) {
  if (!compatible(layer.layout, wall)) return null;
  const next = geometryOf([...layer.layout, wall].sort((left, right) => left.index - right.index));
  return next.distance[a] >= 0 && next.bRoute[b] ? next : null;
}

// A defender on the guarded back row can keep shuttling. Every live attacker
// move is ordinary and a terminal jump still needs an open entry into row 9.
export function hasWallDistanceExit(a, b, layer, guard, turn, usedWalls, horizon, anywhere) {
  if (!guard) return false;
  if (turn + layer.distance[a] > horizon) return true;
  if (layer.layout.length - usedWalls >= 10) return false;
  const row = Math.floor(a / 9);
  if (row >= 8) return false;
  const file = a % 9;
  const candidates = anywhere ? walls : [file - 1, file]
    .filter(anchor => anchor >= 0 && anchor < 8)
    .map(anchor => walls[row * 16 + 2 * anchor]);
  for (const wall of candidates) {
    if (!wall.horizontal) continue;
    const next = place(layer, wall, a, b);
    if (next && turn + next.distance[a] > horizon) return true;
  }
  return false;
}

// Choose the first defensive placement before seeing the attacker's reply.
// Each legal attacker reply must admit a distance exit on the next B turn.
export function hasTwoWallDistanceExit(a, b, layer, guard, turn, usedWalls, horizon) {
  if (!guard || turn >= horizon || layer.layout.length - usedWalls > 8) return false;
  const key = [a, b, layer.key, guard.index, turn, usedWalls, horizon].join('/');
  if (twoWallExits.has(key)) return twoWallExits.get(key);
  let safe = false;
  for (const wall of walls) {
    if (!wall.horizontal) continue;
    const prepared = place(layer, wall, a, b);
    if (!prepared) continue;
    const pawns = [];
    pawnChildren(prepared.grid, a, b, 0, child => pawns.push(child));
    if (pawns.some(child => child >= positionCount ||
      !hasWallDistanceExit(Math.floor(child / 162), b, prepared, guard, turn + 1, usedWalls, horizon, true))) {
      continue;
    }
    // Every attacker placement spends a turn and can only increase the
    // distance, so in this case the entire wall-reply layer can be skipped.
    if (usedWalls < 10 && turn + 1 + prepared.distance[a] <= horizon && walls.some(attackWall => {
      const after = place(prepared, attackWall, a, b);
      return after && !hasWallDistanceExit(a, b, after, guard, turn + 1, usedWalls + 1, horizon, true);
    })) continue;
    safe = true;
    break;
  }
  if (twoWallExits.size >= 4096) twoWallExits.clear();
  twoWallExits.set(key, safe);
  return safe;
}

function respond(a, b, layer, guard, highest, turn, remainingExtra, priorPosition) {
  const row = Math.floor(a / 9) + 1;
  if (!guard && turn === 1 && a === startA + 9 && !layer.layout.length) {
    const next = place(layer, early, a, b);
    assert(next);
    return {layer: next, b, guard, highest: 2, remainingExtra, action: early.label};
  }
  const firstTimedStop = row > highest;
  const extraTimedStop = remainingExtra > 0 && row === highest && a !== priorPosition;
  if (guard && row >= 2 && row <= 8 && (firstTimedStop || extraTimedStop)) {
    const col = a % 9;
    for (const anchor of [col - 1, col]) {
      if (anchor < 0 || anchor >= 8) continue;
      const wall = walls[(row - 1) * 16 + 2 * anchor];
      const next = place(layer, wall, a, b);
      if (next) return {layer: next, b, guard, highest: row, remainingExtra: remainingExtra - Number(!firstTimedStop), action: wall.label};
    }
  }
  const reached = Math.max(highest, row);
  if (!guard) {
    for (const candidate of guards) {
      if (layer.layout.includes(candidate)) {
        guard = candidate;
        break;
      }
      const next = place(layer, candidate, a, b);
      if (next) return {layer: next, b, guard: candidate, highest: reached, remainingExtra, action: candidate.label};
    }
    assert(guard);
  }
  const left = 72 + guard.col;
  const right = left + 1;
  assert(b === left || b === right);
  const target = b === left ? right : left;
  assert(layer.grid[b * 4 + Number(target < b)] === target);
  return {layer, b: target, guard, highest: reached, remainingExtra, action: square(target)};
}

function crossingBudget(layer, state, highest, budget, masks) {
  const initialRank = Math.floor(state / 9) + 1;
  const initialFile = state % 9;
  let costs = new Uint8Array(9).fill(81);
  let nextCosts = new Uint8Array(9);
  costs[initialFile] = 0;
  for (let rank = initialRank; rank <= 8; rank++) {
    const stopped = rank > highest ? masks[rank] : 0;
    const mask = layer.crossings[rank];
    nextCosts.fill(81);
    let nextReachable = false;
    for (let file = 0; file < 9; file++) {
      const allowance = budget - costs[file];
      if (allowance < 0) continue;
      for (let exit = Math.max(0, file - allowance); exit <= Math.min(8, file + allowance); exit++) {
        if (!(mask & (1 << exit)) || (file === exit && (stopped & (1 << file)))) continue;
        nextCosts[exit] = Math.min(nextCosts[exit], costs[file] + Math.abs(exit - file));
        nextReachable = true;
      }
    }
    if (!nextReachable) return false;
    [costs, nextCosts] = [nextCosts, costs];
  }
  return true;
}

function lateralLowerBounds(fixedWalls) {
  const indices = fixedWalls.map(value => value.index).sort((left, right) => left - right);
  const bounds = Array.from({length: 10}, () => new Uint8Array(9));
  const masks = new Uint16Array(9);
  for (let gap = 8; gap >= 2; gap--) {
    const stopped = masks[gap] = guaranteedMask(indices, gap);
    for (let entry = 0; entry < 9; entry++) {
      let best = 81;
      for (let start = 0; start < 9; start++) {
        for (let crossing = 0; crossing < 9; crossing++) {
          if (start === crossing && (stopped & (1 << start))) continue;
          const cost = Math.abs(start - entry) + Math.abs(crossing - start)
            + bounds[gap + 1][crossing];
          best = Math.min(best, cost);
        }
      }
      bounds[gap][entry] = best;
    }
  }
  return {bounds, masks};
}

// With the defender on rank 9, every live pawn step is ordinary. A
// terminal diagonal also needs the vertical edge immediately in front of A.
function fixedTraceEdges(trace) {
  const from = trace.at(-1);
  const path = from >= 63 && from < 72 ? [...trace, from + 9] : trace;
  const edges = [];
  for (let i = 1; i < path.length; i++) {
    const source = path[i - 1], target = path[i];
    const difference = target - source;
    const sameRank = Math.floor(source / 9) === Math.floor(target / 9);
    if (sameRank && difference === 1) edges.push(source * 4);
    else if (sameRank && difference === -1) edges.push(source * 4 + 1);
    else if (difference === 9) edges.push(source * 4 + 2);
    else if (difference === -9) edges.push(source * 4 + 3);
    else return null;
  }
  return edges;
}

export function tryAttack(wallLabels, first, horizon, extra = 0, pawnTrace = null, forbiddenFiles = 0,
                          safeAfterAttack = null, checkFixedSuffix = false) {
  const fixedWalls = wallLabels.map(label => byLabel.get(label));
  const traceEdges = checkFixedSuffix && pawnTrace ? fixedTraceEdges(pawnTrace) : null;
  const relaxation = suffixPrune ? lateralLowerBounds(fixedWalls) : null;
  const root = geometryOf([]);
  const start = first ? {layer: root, b: startB, guard: null, highest: 1, remainingExtra: extra} :
    respond(startA, startB, root, null, 1, 0, extra, startA);
  let expanded = 0;
  const visited = new Set();
  const checkedWithRepair = safeAfterAttack ? new Set() : null;
  const canonicalWins = safeAfterAttack ? new Map() : null;
  function search(a, b, layer, guard, highest, remaining, used, remainingExtra, useRepair = false) {
    expanded++;
    if (forbiddenFiles & (1 << (a % 9))) return null;
    const pawnActions = used - (fixedWalls.length - remaining.length);
    if (pawnTrace && a !== pawnTrace[pawnActions]) return null;
    if (traceEdges) {
      for (let i = pawnActions; i < traceEdges.length; i++) {
        if (layer.grid[traceEdges[i]] < 0) return null;
      }
    }
    if (layer.distance[a] < 0 || layer.distance[a] + remaining.length > horizon - used) return null;
    if (relaxation) {
      // Spent stop attempts are ignored. The remaining masks were checked
      // with every final attacker wall and so preserve the future bound.
      const beforeNextStop = relaxation.bounds[Math.max(2, highest + 1)];
      const currentFile = a % 9;
      let laterals = beforeNextStop[currentFile];
      if (rungPrune) {
        // Any future path must cross this gap, on a rung that is open now.
        // Count only horizontal displacement while approaching it.
        laterals = 81;
        const startOfRank = (highest - 1) * 9;
        for (let file = 0; file < 9; file++) {
          if (layer.grid[4 * (startOfRank + file) + 2] < 0) continue;
          const cost = Math.abs(file - currentFile) + beforeNextStop[file];
          if (cost < laterals) laterals = cost;
        }
      }
      const need = 8 - Math.floor(a / 9) + laterals + remaining.length;
      if (need > horizon - used) return null;
      if (allCrossings && highest < 8) {
        const slack = horizon - used - remaining.length - (8 - Math.floor(a / 9));
        if (!crossingBudget(layer, a, highest, slack, relaxation.masks)) return null;
      }
    }
    if (remaining.some(wall => !compatible(layer.layout, wall))) return null;
    const key = [a, b, layer.key, guard?.index ?? -1, highest, ...remaining.map(wall => wall.index), used, remainingExtra]
      .join('/');
    if (!useRepair && canonicalWins?.has(key)) return canonicalWins.get(key);
    const searched = useRepair ? checkedWithRepair : visited;
    if (searched.has(key)) return null;
    searched.add(key);
    const pawnTargets = [];
    pawnChildren(layer.grid, a, b, 0, next => pawnTargets.push(next));
    if (!remaining.length && pawnTargets.includes(winA)
      && (!pawnTrace || pawnActions === pawnTrace.length - 1)) {
      // On rank 8 the occupied square on rank 9 can enable two diagonals.
      // Terminal traces are independently checked from this last live state.
      const finish = ['A-wins'];
      if (!useRepair && canonicalWins) canonicalWins.set(key, finish);
      return finish;
    }
    const actions = pawnTargets.filter(next => next < positionCount
      && (!pawnTrace || Math.floor(next / 162) === pawnTrace[pawnActions + 1])).map(next => {
      const target = Math.floor(next / 162);
      return {move: square(target), pawn: target, layer, remaining};
    });
    for (const wall of remaining) {
      const after = place(layer, wall, a, b);
      if (after) actions.push({move: wall.label, pawn: a, layer: after,
        remaining: remaining.filter(other => other !== wall)});
    }
    for (const action of actions) {
      const after = respond(action.pawn, b, action.layer, guard, highest, used + 1, remainingExtra, a);
      const next = [action.pawn, after.b, after.layer, after.guard, after.highest,
        action.remaining, used + 1, after.remainingExtra];
      if (useRepair) {
        // A sound switch can only erase winning attacks. Test it only when
        // the unmodified continuation would allow a win.
        if (!search(...next)) continue;
        if (safeAfterAttack(action.pawn, b, action.layer, guard, used + 1,
          fixedWalls.length - action.remaining.length)) continue;
      }
      const child = useRepair ? search(...next, true) : search(...next);
      if (child) {
        const answer = [action.move, after.action, ...child];
        if (!useRepair && canonicalWins) canonicalWins.set(key, answer);
        return answer;
      }
    }
    return null;
  }
  const answer = search(startA, start.b, start.layer, start.guard, start.highest, fixedWalls, 0,
    start.remainingExtra, Boolean(safeAfterAttack));
  return {answer, expanded};
}

if (commandLine) {
assert(stockRoots.length && stockRoots.every(k => Number.isInteger(k) && k >= 0 && k <= 6));
const allResults = [];
for (const stock of stockRoots) {
  const variant = corridorSix && horizon === 15 && stock === 6 ? '-corridor' : '';
  const input = new URL('./research-root-delay-' + horizon + '-k' + stock + variant + '.json', import.meta.url);
  const source = stock ? JSON.parse(readFileSync(input, 'utf8')) : {candidates: [[]], survivors: 1};
  assert(source.candidates.length === source.survivors);
  let expanded = 0;
  const witnesses = [];
  const selected = source.candidates.slice(startIndex, startIndex + countLimit);
  for (const [index, candidates] of selected.entries()) {
    for (const order of [true, false]) {
      const {answer, expanded: added} = tryAttack(candidates, order, horizon, horizon === 15 && !process.argv.includes('--no-extra') ? 2 : 0);
      expanded += added;
      if (answer) witnesses.push({walls: candidates, attackerFirst: order, history: answer});
    }
    if (index % 2000 === 1999) console.log(stock, index + 1, source.survivors, expanded, witnesses.length);
  }
  allResults.push({stock, availableWallSets: source.survivors, startIndex,
    checkedWallSets: selected.length, expanded, witnesses});
  console.log(stock, 'finished', selected.length, expanded, witnesses.length);
}
writeFileSync(new URL('./research-root-delay-' + horizon + '-js-' + stockRoots.join('') + (process.argv.includes('--no-extra') ? '-no-extra' : '') + (allCrossings ? '-crossings' : rungPrune ? '-rung' : suffixPrune ? '-suffix' : '')
  + (corridorSix ? '-corridor' : '') + (startIndex || Number.isFinite(countLimit) ? '-' + startIndex + '-' + countLimit : '') + '.json', import.meta.url),
  JSON.stringify(allResults, null, 2) + '\n');
}
