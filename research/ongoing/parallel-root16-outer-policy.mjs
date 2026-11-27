// Inputs use the normalized attacker on row 1. A live state comes from the
// canonical guard policy or an accepted repair. A null result leaves the
// caller free to use the canonical reply.
import {pawnChildren, positionCount, walls, winA} from './02-small-studies.mjs';
import {named, place} from './parallel-root16-shaft-patch.mjs';

const decisions = new Map();

function candidates(a, edge) {
  const row = 1 + Math.floor(a / 9);
  const col = a % 9;
  const low = Math.max(0, Math.min(col, edge) - 1);
  const high = Math.min(7, Math.max(col, edge));
  const slots = new Set();
  for (let j = 8; j >= row; j--) slots.add(named.get('H' + (edge === 0 ? 'a' : 'h') + j));
  for (const j of [row, Math.min(8, row + 1), 8]) {
    for (const x of [col - 1, col]) if (x >= 0 && x < 8) slots.add(walls[16 * (j - 1) + 2 * x]);
  }
  for (let j = row; j <= 8; j++) {
    for (let x = low; x <= high; x++) slots.add(walls[16 * (j - 1) + 2 * x]);
  }
  for (let j = Math.max(1, row - 1); j <= 8; j++) {
    for (let x = low; x <= high; x++) slots.add(walls[16 * (j - 1) + 2 * x + 1]);
  }
  return slots;
}

function remember(key, action) {
  if (decisions.size >= 8000) decisions.clear();
  decisions.set(key, action);
  return action;
}

// After attacker turn t and before the defender's reply. The return value
// is a wall label, 'shuttle' for an absorbing distance exit, or null.
export function continuation(a, state, t, used, edge, depth) {
  const {g, b, guard} = state;
  if (!guard) return null;
  if (t + g.dist[a] > 16) return 'shuttle';
  if (depth === 0 || g.placed.length - used >= 10) return null;
  const key = [a, b, g.key, t, used, edge, depth].join('/');
  if (decisions.has(key)) return decisions.get(key);

  const pending = [];
  for (const wall of candidates(a, edge)) {
    const next = place(g, wall, a, b);
    if (!next) continue;
    if (t + next.dist[a] > 16) return remember(key, wall.label);
    // This filter limits only the defender's candidate strategies.
    if (depth > 1 && t + next.dist[a] >= 16 - depth) pending.push([wall, next]);
  }
  for (const [wall, next] of pending) {
    const after = {...state, g: next};
    const moves = [];
    pawnChildren(next.grid, a, b, 0, child => moves.push(child));
    if (moves.includes(winA)) continue;
    if (moves.some(child => child >= positionCount ||
      !continuation(Math.floor(child / 162), after, t + 1, used, edge, depth - 1))) continue;

    // An attacker placement costs a turn and only deletes edges. If that
    // suffices for a distance exit, every legal placement is covered at once.
    if (used < 10 && t + 1 + next.dist[a] <= 16 && walls.some(reply => {
      const layout = place(next, reply, a, b);
      return layout && !continuation(a, {...after, g: layout}, t + 1, used + 1, edge, depth - 1);
    })) continue;
    return remember(key, wall.label);
  }
  return remember(key, null);
}

// Call on an uncommitted defender turn. Keep the returned edge and call
// continuation with one fewer defender move after each subsequent attacker
// reply. Once 'shuttle' is returned, keep shuttling on the guard.
export function chooseOuterRepair(a, state, t, used) {
  for (const edge of [0, 8]) {
    const action = continuation(a, state, t, used, edge, 3);
    if (action) return {action, edge};
  }
  return null;
}
