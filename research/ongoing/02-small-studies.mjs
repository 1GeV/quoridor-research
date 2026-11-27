import { writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';

const width = 9;
const cells = width * width;
const positionCount = 2 * cells * cells;
const winA = positionCount;
const winB = positionCount + 1;
const draw = positionCount + 2;
const stateCount = positionCount + 3;
const encode = (a, b, turn) => 2 * (a * cells + b) + turn;
const toCell = (col, row) => row * width + col;
const rowOf = (cell) => Math.floor(cell / width);
const colOf = (cell) => cell % width;
const square = (cell) => String.fromCharCode(97 + colOf(cell)) + (rowOf(cell) + 1);
const directions = [[1, 0], [-1, 0], [0, 1], [0, -1]];
const turnAxes = [[2, 3], [2, 3], [0, 1], [0, 1]];

const emptyGrid = new Int16Array(4 * cells);
emptyGrid.fill(-1);
for (let cell = 0; cell < cells; cell++) {
  for (let dir = 0; dir < 4; dir++) {
    const [dx, dy] = directions[dir];
    const x = colOf(cell) + dx;
    const y = rowOf(cell) + dy;
    if (x >= 0 && x < width && y >= 0 && y < width) emptyGrid[4 * cell + dir] = toCell(x, y);
  }
}

const walls = [];
for (let row = 0; row < 8; row++) {
  for (let col = 0; col < 8; col++) {
    for (const horizontal of [true, false]) {
      const cell = toCell(col, row);
      walls.push({
        label: (horizontal ? 'H' : 'V') + square(cell),
        index: walls.length,
        col,
        row,
        horizontal,
        cells: horizontal ? [cell, cell + 1] : [cell, cell + width],
        dir: horizontal ? 2 : 0,
      });
    }
  }
}

function gridOf(placed) {
  const grid = emptyGrid.slice();
  for (const wall of placed) {
    for (const cell of wall.cells) {
      const across = emptyGrid[4 * cell + wall.dir];
      grid[4 * cell + wall.dir] = -1;
      grid[4 * across + (wall.dir ^ 1)] = -1;
    }
  }
  return grid;
}

function compatible(placed, w) {
  return placed.every((v) => {
    if (v.horizontal !== w.horizontal) return v.col !== w.col || v.row !== w.row;
    if (v.horizontal) return v.row !== w.row || Math.abs(v.col - w.col) > 1;
    return v.col !== w.col || Math.abs(v.row - w.row) > 1;
  });
}

function pathMask(grid, goalRow) {
  const seen = new Uint8Array(cells);
  const queue = [];
  for (let col = 0; col < width; col++) {
    const cell = toCell(col, goalRow);
    seen[cell] = 1;
    queue.push(cell);
  }
  for (let head = 0; head < queue.length; head++) {
    for (let dir = 0; dir < 4; dir++) {
      const n = grid[4 * queue[head] + dir];
      if (n >= 0 && !seen[n]) {
        seen[n] = 1;
        queue.push(n);
      }
    }
  }
  return seen;
}

function forEachPawnTarget(grid, own, other, visit) {
  for (let dir = 0; dir < 4; dir++) {
    const adjacent = grid[4 * own + dir];
    if (adjacent < 0) continue;
    if (adjacent !== other) {
      visit(adjacent);
      continue;
    }
    const straight = grid[4 * other + dir];
    if (straight >= 0) {
      visit(straight);
      continue;
    }
    for (const perpendicular of turnAxes[dir]) {
      const side = grid[4 * other + perpendicular];
      if (side >= 0) visit(side);
    }
  }
}

function forEachPosition(grid, visit) {
  const aMask = pathMask(grid, 8);
  const bMask = pathMask(grid, 0);
  for (let a = 0; a < 72; a++) {
    if (!aMask[a]) continue;
    for (let b = 9; b < 81; b++) {
      if (a === b || !bMask[b]) continue;
      visit(a, b, 0, encode(a, b, 0));
      visit(a, b, 1, encode(a, b, 1));
    }
  }
}

function pawnChildren(grid, a, b, turn, visit) {
  forEachPawnTarget(grid, turn === 0 ? a : b, turn === 0 ? b : a, (dest) => {
    if (turn === 0) visit(dest >= 72 ? winA : encode(dest, b, 1));
    else visit(dest < 9 ? winB : encode(a, dest, 0));
  });
}

// exits[state] is a bit mask of the outcomes of the optional wall actions.
// The extra absorbing draw child has an unresolved outcome.
function solve(grid, exits = undefined, check = true) {
  const forward = new Int16Array(positionCount * 8);
  const degree = new Uint8Array(positionCount);
  const remaining = new Uint8Array(positionCount);
  const reverseStart = new Int32Array(stateCount).fill(-1);
  const reversePrev = new Int32Array(positionCount * 8);
  const reverseParent = new Int16Array(positionCount * 8);
  const outcome = new Uint8Array(stateCount);
  const rank = new Uint16Array(stateCount);
  const winningMove = new Int16Array(positionCount).fill(-1);
  const valid = new Uint8Array(positionCount);
  let edgeCount = 0;
  function add(parent, child) {
    if (degree[parent] >= 8) throw Error('Degree bound exceeded.');
    forward[8 * parent + degree[parent]++] = child;
    reversePrev[edgeCount] = reverseStart[child];
    reverseParent[edgeCount] = parent;
    reverseStart[child] = edgeCount++;
  }
  forEachPosition(grid, (a, b, turn, parent) => {
    valid[parent] = 1;
    pawnChildren(grid, a, b, turn, (child) => add(parent, child));
    if (!degree[parent]) throw Error('No pawn move from a valid position.');
    if (exits?.[parent] & 1) add(parent, winA);
    if (exits?.[parent] & 2) add(parent, winB);
    if (exits?.[parent] & 4) add(parent, draw);
    remaining[parent] = degree[parent];
  });
  const queue = [winA, winB];
  outcome[winA] = 1;
  outcome[winB] = 2;
  for (let head = 0; head < queue.length; head++) {
    const child = queue[head];
    const winner = outcome[child];
    for (let i = reverseStart[child]; i >= 0; i = reversePrev[i]) {
      const parent = reverseParent[i];
      if (outcome[parent]) continue;
      remaining[parent]--;
      if (winner !== (parent & 1) + 1 && remaining[parent]) continue;
      outcome[parent] = winner;
      rank[parent] = rank[child] + 1;
      if (winner === (parent & 1) + 1) winningMove[parent] = child;
      queue.push(parent);
    }
  }
  if (check) {
    for (let s = 0; s < positionCount; s++) {
      if (!valid[s]) continue;
      let ownMin = Infinity;
      let otherMax = -1;
      let unresolved = false;
      for (let j = 0; j < degree[s]; j++) {
        const child = forward[8 * s + j];
        if (child < positionCount && !valid[child]) throw Error('Transition left the valid states.');
        if (!outcome[child]) unresolved = true;
        else if (outcome[child] === (s & 1) + 1) ownMin = Math.min(ownMin, rank[child]);
        else otherMax = Math.max(otherMax, rank[child]);
      }
      const expected = Number.isFinite(ownMin) ? (s & 1) + 1 : unresolved ? 0 : 2 - (s & 1);
      const expectedRank = Number.isFinite(ownMin) ? ownMin + 1 : unresolved ? 0 : otherMax + 1;
      if (outcome[s] !== expected || rank[s] !== expectedRank) throw Error('Attractor recurrence mismatch.');
    }
  }
  return { outcome, rank, valid, winningMove };
}

const startA = toCell(4, 0);
const startB = toCell(4, 8);
const root = encode(startA, startB, 0);
const formatWinner = (sign) => ['draw', 'A', 'B'][sign];

function oneWallStudy() {
  const base = solve(emptyGrid);
  const exits = new Uint8Array(positionCount);
  const usableWall = new Int16Array(positionCount).fill(-1);
  const directWinners = [];
  for (const w of walls) {
    const solved = solve(gridOf([w]));
    if (solved.outcome[encode(startA, startB, 1)] === 1) directWinners.push(w.label);
    forEachPosition(emptyGrid, (a, b, turn, s) => {
      if (turn !== 0) return;
      const child = encode(a, b, 1);
      if (!solved.valid[child]) return;
      const sign = solved.outcome[child];
      exits[s] |= sign === 0 ? 4 : sign;
      if (sign === 1 && usableWall[s] < 0) usableWall[s] = w.index;
    });
  }
  const oneWall = solve(emptyGrid, exits);
  const line = [];
  let state = root;
  while (state < positionCount && oneWall.outcome[root] === 1) {
    if (line.length > 20) throw Error('Diagnostic path exceeded 20 moves.');
    const turn = state & 1;
    const a = Math.floor(state / (2 * cells));
    const b = Math.floor(state / 2) % cells;
    if (turn === 0) {
      const next = oneWall.winningMove[state];
      if (next === winA && usableWall[state] >= 0) {
        line.push(walls[usableWall[state]].label);
        break;
      }
      if (next === winA) {
        line.push('A reaches goal');
        break;
      }
      line.push(square(Math.floor(next / (2 * cells))));
      state = next;
    } else {
      let worstChild = -1;
      pawnChildren(emptyGrid, a, b, turn, child => {
        if (worstChild < 0 || oneWall.rank[child] > oneWall.rank[worstChild]) worstChild = child;
      });
      line.push(square(Math.floor(worstChild / 2) % cells));
      state = worstChild;
    }
  }
  return {
    rule: '9x9 with A starting on e1 and B on e9, A to move',
    noReserveWalls: { winner: formatWinner(base.outcome[root]), halfTurns: base.rank[root] },
    AOneWallBZero: {
      winner: formatWinner(oneWall.outcome[root]),
      favorableOpeningWalls: directWinners,
      compressedRank: oneWall.rank[root],
      sampleRankDescentUntilWallOrWin: line,
    },
    exactRankNote: 'compressedRank counts the wall action as a labeled exit, not the subsequent pawn race',
  };
}

function sampledLayouts() {
  let randomState = 26001126;
  function random() {
    randomState = (Math.imul(randomState, 1664525) + 1013904223) >>> 0;
    return (randomState >>> 17) % walls.length;
  }
  const summaries = [];
  for (let sample = 0; sample < 12; sample++) {
    const placed = [];
    for (let tries = 0; tries < 4096 && placed.length < 20; tries++) {
      const w = walls[random()];
      if (!compatible(placed, w)) continue;
      const trial = gridOf([...placed, w]);
      if (pathMask(trial, 8)[startA] && pathMask(trial, 0)[startB]) placed.push(w);
    }
    if (placed.length !== 20) throw Error('No 20-wall layout found within deterministic sampling budget.');
    const grid = gridOf(placed);
    const solved = solve(grid);
    let draws = 0;
    let maximumOfRanks = 0;
    for (let s = 0; s < positionCount; s++) {
      if (!solved.valid[s]) continue;
      if (!solved.outcome[s]) draws++;
      maximumOfRanks = Math.max(maximumOfRanks, solved.rank[s]);
    }
    // Find drawn positions actually reachable from the post-wall root.
    const seen = new Uint8Array(positionCount);
    const queue = [root];
    seen[root] = 1;
    let firstDraw;
    for (let i = 0; i < queue.length && firstDraw === undefined; i++) {
      const s = queue[i];
      const turn = s & 1;
      const a = Math.floor(s / (2 * cells));
      const b = Math.floor(s / 2) % cells;
      if (!solved.outcome[s]) {
        firstDraw = { a: square(a), b: square(b), turn: turn === 0 ? 'A' : 'B' };
        break;
      }
      pawnChildren(grid, a, b, turn, child => {
        if (child < positionCount && !seen[child]) {
          seen[child] = 1;
          queue.push(child);
        }
      });
    }
    summaries.push({
      wallsInPlayOrder: placed.map(w => w.label),
      draws,
      firstReachableDraw: firstDraw ?? null,
      maximumOfRanks,
    });
  }
  return summaries;
}

export { walls, compatible, gridOf, solve, pathMask, encode, square, startA, startB, root, pawnChildren, positionCount, winA, winB, forEachPosition };

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
const report = { oneWall: oneWallStudy(), layouts: sampledLayouts() };
writeFileSync(new URL('./02-small-studies.json', import.meta.url), JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({
  oneWall: report.oneWall,
  drawsByLayout: report.layouts.map(row => row.draws),
  reachableDrawsByLayout: report.layouts.map(row => row.firstReachableDraw),
  largestPawnRank: Math.max(...report.layouts.map(row => row.maximumOfRanks)),
}, null, 2));
}
