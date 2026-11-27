import {A_H, A_V, distMap, stepOk} from '../../vendor/rules.js';

const directions = [[-1, 0], [1, 0], [0, -1], [0, 1]];

function neighbors(board, square) {
  const row = square / 9 | 0;
  const file = square % 9;
  const result = [];
  for (const [dr, dc] of directions) {
    if (row + dr < 0 || row + dr > 8 || file + dc < 0 || file + dc > 8) continue;
    if (!stepOk(board.hw, board.vw, row, file, dr, dc)) continue;
    result.push(square + 9 * dr + dc);
  }
  return result;
}

function openDistances(graph, start) {
  const distance = new Uint8Array(81).fill(100);
  const queue = [start];
  distance[start] = 0;
  for (const cell of queue) for (const near of graph[cell]) {
    if (distance[near] !== 100) continue;
    distance[near] = distance[cell] + 1;
    queue.push(near);
  }
  return distance;
}

function cutters(a, b) {
  const lower = Math.min(a, b);
  const row = lower / 9 | 0;
  const file = lower % 9;
  const result = [];
  if (Math.abs(a - b) === 9) {
    if (file > 0) result.push(A_H + 8 * row + file - 1);
    if (file < 8) result.push(A_H + 8 * row + file);
  } else {
    if (row > 0) result.push(A_V + 8 * (row - 1) + file);
    if (row < 8) result.push(A_V + 8 * row + file);
  }
  return result;
}

// Work from the full footprint of each possible wall, including its second
// deleted edge. A later wall cannot restore a route missing in this board.
export function protectedFinish(board, contender, maxSteps = 7) {
  const graph = Array.from({length: 81}, (_, square) => neighbors(board, square));
  const opponent = contender ^ 1;
  const targetRow = contender ? 8 : 0;
  const opponentRow = 8 - targetRow;
  const opponentDistances = openDistances(graph, board.pos[opponent]);
  const opponentClock = Math.min(...opponentDistances.slice(9 * opponentRow, 9 * opponentRow + 9));
  const slots = board.walls[opponent] ? new Set(board.wallSlots()) : null;
  const afterCut = new Map();

  function blockedFrom(a, b) {
    if (slots === null) return false;
    for (const wall of cutters(a, b)) {
      if (!slots.has(wall)) continue;
      if (!afterCut.has(wall)) {
        const horizontal = wall < A_V;
        const changed = horizontal ? board.hw.slice() : board.vw.slice();
        changed[wall - (horizontal ? A_H : A_V)] = 1;
        afterCut.set(wall, distMap(horizontal ? changed : board.hw,
                                   horizontal ? board.vw : changed, targetRow));
      }
      if (afterCut.get(wall)[a] >= 0) return true;
    }
    return false;
  }

  const start = board.pos[contender];
  const visited = new Uint8Array(81);
  const queue = [[start]];
  visited[start] = 1;
  for (const path of queue) {
    const a = path.at(-1);
    const spent = path.length - 1;
    if (spent >= maxSteps) continue;
    const replies = spent + Number(board.turn !== contender);
    if (opponentClock <= replies || (replies && opponentDistances[a] <= replies)) continue;
    for (const b of graph[a]) {
      if (visited[b] || opponentDistances[b] <= replies || (replies && blockedFrom(a, b))) continue;
      const extended = [...path, b];
      if ((b / 9 | 0) === targetRow) return extended;
      visited[b] = 1;
      queue.push(extended);
    }
  }
  return null;
}

export function findProtectedWin(board, {wallTrials = true, stopAt = Infinity} = {}) {
  if (board.terminal || board.dist(board.turn) > 6) return null;
  const contender = board.turn;
  const direct = protectedFinish(board, contender);
  if (direct) return {action: direct[1], line: direct, remaining: 2 * direct.length - 3};
  if (!wallTrials) return null;
  for (const wall of board.wallsLegal()) {
    if (performance.now() >= stopAt) break;
    const after = board.doAction(wall);
    const line = protectedFinish(after, contender);
    if (line) return {action: wall, line, remaining: 2 * line.length - 1};
  }
  return null;
}
