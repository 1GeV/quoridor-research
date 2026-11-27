import {A_H, A_V, winningMove} from '../../vendor/rules.js';

const orthogonal = (a, b) =>
  Math.abs(Math.floor(a / 9) - Math.floor(b / 9)) + Math.abs(a % 9 - b % 9) === 1;

function blockingWalls(a, b) {
  const lower = Math.min(a, b);
  const row = Math.floor(lower / 9);
  const col = lower % 9;
  const walls = [];
  if (Math.abs(a - b) === 9) {
    if (col > 0) walls.push(A_H + 8 * row + col - 1);
    if (col < 8) walls.push(A_H + 8 * row + col);
  } else {
    if (row > 0) walls.push(A_V + 8 * (row - 1) + col);
    if (row < 8) walls.push(A_V + 8 * row + col);
  }
  return walls;
}

function possibleWallDefenses(state, attacker, target) {
  if (!state.walls[state.turn]) return [];
  const runner = state.pos[attacker];
  const defender = state.pos[state.turn];
  const path = orthogonal(runner, target) ? [runner, target] : [runner, defender, target];
  const blocking = new Set();
  for (let i = 1; i < path.length; i++) {
    for (const wall of blockingWalls(path[i - 1], path[i])) blocking.add(wall);
  }
  const legal = [];
  for (const action of state.wallSlots()) {
    if (!blocking.has(action)) continue;
    const horizontal = action < A_V;
    const slot = action - (horizontal ? A_H : A_V);
    if (state.keepsPath(horizontal ? 'H' : 'V', Math.floor(slot / 8), slot % 8)) legal.push(action);
  }
  return legal;
}

// For a selected immediate finishing move, walls outside its movement
// footprint preserve it. Deleting edges cannot restore a straight jump
// whose unavailability enabled a diagonal.
export function shortForcedWin(state) {
  if (state.terminal || state.dist(state.turn) > 4) return null;
  const attacker = state.turn;
  const direct = winningMove(state, attacker);
  if (direct !== undefined) return {action: direct, halfTurns: 1};
  const rootMoves = state.moves();
  const rootWalls = () => state.wallsLegal();
  for (const actions of [() => rootMoves, rootWalls]) {
    for (const action of actions()) {
      const after = state.doAction(action);
      const threat = winningMove(after, attacker);
      if (threat === undefined || winningMove(after, after.turn) !== undefined) continue;
      const retainsThreat = reply => {
        const next = after.doAction(reply);
        return !next.terminal && winningMove(next, attacker) !== undefined;
      };
      if (!after.moves().every(retainsThreat)) continue;
      if (!possibleWallDefenses(after, attacker, threat).every(retainsThreat)) continue;
      return {action, halfTurns: 3};
    }
  }
  return null;
}
