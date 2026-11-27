// Exact bounded reachability with pawn-only attacker and at most one defender wall.
// Independent wall layouts use separate bits: there is no averaging or
// interchange of moves between layouts.
import {compatible, encode, gridOf, pawnChildren, positionCount, walls, winA, winB} from './02-small-studies.mjs';

const targets = [winA, winB];
const cells = 81;
const finish = (player, p) => player === 0 ? p >= 72 : p < 9;
const step = gridOf([]);
const sides = [[2, 3], [2, 3], [0, 1], [0, 1]];

function reachesGoal(grid, player) {
  const queue = [];
  const seen = new Uint8Array(cells);
  for (let p = 0; p < cells; p++) if (finish(player, p)) {
    seen[p] = 1;
    queue.push(p);
  }
  for (const p of queue) for (let d = 0; d < 4; d++) {
    const q = grid[4 * p + d];
    if (q >= 0 && !seen[q]) { seen[q] = 1; queue.push(q); }
  }
  return seen;
}

export function makeProjectedPawnMoves(grid, lastWalls) {
  const complete = (1n << BigInt(lastWalls.length)) - 1n;
  const edgeBits = Array.from({length: 324}, (_, i) => grid[i] < 0 ? 0n : complete);
  for (const [i, wall] of lastWalls.entries()) {
    const bit = 1n << BigInt(i);
    for (const p of wall.cells) {
      const q = step[4 * p + wall.dir];
      edgeBits[4 * p + wall.dir] &= ~bit;
      edgeBits[4 * q + (wall.dir ^ 1)] &= ~bit;
    }
  }
  return function* projectedMoves(a, b, turn) {
    const own = turn ? b : a, other = turn ? a : b;
    for (let dir = 0; dir < 4; dir++) {
      const i = 4 * own + dir;
      const approach = edgeBits[i];
      if (!approach) continue;
      const adjacent = step[i];
      if (adjacent !== other) {
        yield [adjacent, approach];
        continue;
      }
      const after = 4 * other;
      const straight = approach & edgeBits[after + dir];
      if (straight) yield [step[after + dir], straight];
      const canSidestep = approach & ~straight;
      if (canSidestep) for (const side of sides[dir]) {
        const bits = canSidestep & edgeBits[after + side];
        if (bits) yield [step[after + side], bits];
      }
    }
  };
}

export function makeParallelLastWall(placed, attacker, {nodeLimit = 20000} = {}) {
  if (attacker !== 0 && attacker !== 1) throw new RangeError('Invalid attacker');
  const grid = gridOf(placed);
  const lastWalls = walls.filter(wall => compatible(placed, wall));
  const lanes = lastWalls.map((wall, i) => {
    const after = gridOf([...placed, wall]);
    return {wall, bit: 1n << BigInt(i), routes: [reachesGoal(after, 0), reachesGoal(after, 1)]};
  });
  const complete = (1n << BigInt(lanes.length)) - 1n;
  const projectedMoves = makeProjectedPawnMoves(grid, lastWalls);
  const reachBits = [Array(cells).fill(0n), Array(cells).fill(0n)];
  for (const {bit, routes} of lanes) {
    for (let p = 0; p < cells; p++) for (let side = 0; side < 2; side++) {
      if (routes[side][p]) reachBits[side][p] |= bit;
    }
  }
  const layers = [], before = [];
  let nodes = 0;
  const capped = Symbol('node budget');
  const takeNode = () => { if (++nodes > nodeLimit) throw capped; };

  function postWall(a, b, turn, ply) {
    if (ply <= 0 || !complete) return 0n;
    const key = encode(a, b, turn);
    const memo = layers[ply] ??= new Map();
    if (memo.has(key)) return memo.get(key);
    takeNode();
    const owned = turn === attacker;
    let result = owned ? 0n : complete;
    let movable = 0n;
    for (const [dest, allowed] of projectedMoves(a, b, turn)) {
      movable |= allowed;
      let child;
      if (finish(turn, dest)) child = owned ? complete : 0n;
      else child = turn ? postWall(a, dest, 0, ply - 1) : postWall(dest, b, 1, ply - 1);
      if (owned) result |= allowed & child;
      else result &= ~(allowed & ~child);
      if (result === (owned ? complete : 0n)) break;
    }
    // Legal Quoridor states have pawn moves; in any other lane do not certify
    // a vacuous victory from an artificial state with no defender reply.
    if (!owned) result &= movable;
    memo.set(key, result);
    return result;
  }

  function noPlacementYet(a, b, turn, ply) {
    if (ply <= 0) return false;
    const key = encode(a, b, turn);
    const memo = before[ply] ??= new Map();
    if (memo.has(key)) return memo.get(key);
    takeNode();
    const owned = turn === attacker;
    let result = !owned;
    let hasPawnReply = false;
    pawnChildren(grid, a, b, turn, next => {
      hasPawnReply = true;
      if (result === owned) return;
      const child = next >= positionCount ? next === targets[attacker]
        : noPlacementYet(Math.floor(next / 162), Math.floor(next / 2) % 81, turn ^ 1, ply - 1);
      if (child === owned) result = owned;
    });
    if (!owned && result) {
      const legal = reachBits[0][a] & reachBits[1][b];
      if (legal) {
        const winsAfter = postWall(a, b, attacker, ply - 1);
        result = (winsAfter & legal) === legal;
      } else {
        result = hasPawnReply;
      }
    }
    memo.set(key, result);
    return result;
  }

  function withinBudget(fn) {
    try { return fn(); } catch (error) { if (error === capped) return null; throw error; }
  }
  return {
    force: (a, b, turn, ply) => withinBudget(() => noPlacementYet(a, b, turn, ply)),
    legalLastWalls: (a, b) => lanes.filter(({bit}) => bit & reachBits[0][a] & reachBits[1][b])
      .map(({wall}) => wall.label),
    postWallWins: (a, b, turn, ply) => withinBudget(() => {
      const wins = postWall(a, b, turn, ply);
      return lanes.filter(({bit}) => bit & wins & reachBits[0][a] & reachBits[1][b])
        .map(({wall}) => wall.label);
    }),
    layoutCount: lanes.length,
    nodes: () => Math.min(nodes, nodeLimit),
  };
}
