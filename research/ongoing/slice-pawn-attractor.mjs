import {pathMask, positionCount, winA, winB} from './02-small-studies.mjs';

const cells = 81;
const positionStride = 2 * cells;
const nextTo = [[2, 3], [2, 3], [0, 1], [0, 1]];
const nominalNeighbor = (from, to) => {
  const offset = to - from;
  if (offset === 1 && from % 9 !== 8) return 0;
  if (offset === -1 && from % 9 !== 0) return 1;
  if (offset === 9) return 2;
  if (offset === -9) return 3;
  return -1;
};

// Arrays belong to the workspace and are overwritten by the next evaluation.
// The FIFO queue processes resolved states at nondecreasing local ranks.
export function makePawnAttractor(aWinsOnly = false, withRanks = false) {
  const valid = new Uint8Array(positionCount);
  const value = new Uint8Array(positionCount);
  const remaining = new Uint8Array(positionCount);
  const queue = new Uint16Array(positionCount);
  const rank = withRanks ? new Uint16Array(positionCount) : null;
  const winningMove = withRanks ? new Int16Array(positionCount) : null;
  const degree = new Uint8Array(cells);
  const directGoal = new Uint8Array(2 * cells);
  const jumpCount = new Uint8Array(4 * cells);
  const jumpGoal = new Uint8Array(8 * cells);

  function evaluate(grid, exits) {
    valid.fill(0);
    value.fill(0);
    rank?.fill(0);
    winningMove?.fill(-1);
    let write = 0;
    const aRoute = pathMask(grid, 8);
    const bRoute = pathMask(grid, 0);
    for (let own = 0; own < cells; own++) {
      let count = 0;
      let goalsA = 0;
      let goalsB = 0;
      for (let dir = 0; dir < 4; dir++) {
        const index = 4 * own + dir;
        const other = grid[index];
        if (other < 0) continue;
        count++;
        goalsA += Number(other >= 72);
        goalsB += Number(other < 9);
        const straight = grid[4 * other + dir];
        if (straight >= 0) {
          jumpCount[index] = 1;
          jumpGoal[2 * index] = Number(straight >= 72);
          jumpGoal[2 * index + 1] = Number(straight < 9);
        } else {
          const [sideA, sideB] = nextTo[dir];
          const first = grid[4 * other + sideA];
          const second = grid[4 * other + sideB];
          jumpCount[index] = Number(first >= 0) + Number(second >= 0);
          jumpGoal[2 * index] = Number(first >= 72) + Number(second >= 72);
          jumpGoal[2 * index + 1] = Number(first >= 0 && first < 9)
            + Number(second >= 0 && second < 9);
        }
      }
      degree[own] = count;
      directGoal[2 * own] = goalsA;
      directGoal[2 * own + 1] = goalsB;
    }
    for (let a = 0; a < 72; a++) {
      if (!aRoute[a]) continue;
      for (let b = 9; b < 81; b++) {
        if (a === b || !bRoute[b]) continue;
        const state = positionStride * a + 2 * b;
        const aExit = exits?.[state] ?? 0;
        const bExit = exits?.[state + 1] ?? 0;
        const dir = nominalNeighbor(a, b);
        const adjacent = dir >= 0 && grid[4 * a + dir] === b;
        const aEdge = 4 * a + dir;
        const bEdge = 4 * b + (dir ^ 1);
        const goalA = directGoal[2 * a] + (adjacent ? jumpGoal[2 * aEdge] - Number(b >= 72) : 0);
        const goalB = directGoal[2 * b + 1] + (adjacent ? jumpGoal[2 * bEdge + 1] - Number(a < 9) : 0);
        const aDegree = degree[a] + (adjacent ? jumpCount[aEdge] - 1 : 0);
        const bDegree = degree[b] + (adjacent ? jumpCount[bEdge] - 1 : 0);
        valid[state] = 1;
        valid[state + 1] = 1;
        // A wall action leading to an opponent win is already resolved
        // unfavorably. A draw exit remains unresolved throughout.
        remaining[state] = aDegree + Number(Boolean(aExit & 4));
        remaining[state + 1] = bDegree + Number(Boolean(bExit & (aWinsOnly ? 6 : 4)));
        if (goalA || (aExit & 1)) {
          value[state] = 1;
          if (withRanks) {
            rank[state] = 1;
            winningMove[state] = winA;
          }
          queue[write++] = state;
        }
        if (goalB || (!aWinsOnly && (bExit & 2))) {
          value[state + 1] = 2;
          if (withRanks) {
            rank[state + 1] = 1;
            winningMove[state + 1] = winB;
          }
          if (!aWinsOnly) queue[write++] = state + 1;
        }
      }
    }
    function resolve(parent, winner, side, child) {
      if (!valid[parent] || value[parent]) return;
      if (winner !== side + 1 && --remaining[parent] !== 0) return;
      value[parent] = winner;
      if (withRanks) {
        rank[parent] = rank[child] + 1;
        if (winner === side + 1) winningMove[parent] = child;
      }
      queue[write++] = parent;
    }
    for (let read = 0; read < write; read++) {
      const child = queue[read];
      const side = (child & 1) ^ 1;
      const a = Math.floor(child / positionStride);
      const b = (child >> 1) % cells;
      const dest = side ? b : a;
      const other = side ? a : b;
      const base = side ? positionStride * a + 1 : 2 * b;
      const stride = side ? 2 : positionStride;
      const winner = value[child];
      let contact = -1;
      for (let dir = 0; dir < 4; dir++) {
        const from = grid[4 * dest + dir];
        if (from < 0) continue;
        if (from === other) contact = dir;
        else resolve(base + stride * from, winner, side, child);
      }
      if (contact < 0) continue;
      // On a straight jump the origin is opposite the destination. On a
      // diagonal it is perpendicular and its own straight landing was cut.
      const otherEdge = 4 * other;
      const straightOrigin = grid[otherEdge + contact];
      if (straightOrigin >= 0) resolve(base + stride * straightOrigin, winner, side, child);
      for (const dir of nextTo[contact]) {
        const from = grid[otherEdge + dir];
        if (from >= 0 && grid[otherEdge + (dir ^ 1)] < 0) resolve(base + stride * from, winner, side, child);
      }
    }
    return withRanks ? {valid, outcome: value, rank, winningMove} : {valid, outcome: value};
  }
  return evaluate;
}
