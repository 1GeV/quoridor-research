import {compatible, walls} from './02-small-studies.mjs';

const rungCutters = new Map();
const results = new Map();
const guardWall = [3, 4].map(file => walls[16 * 7 + 2 * file]);

function coversRung(wall, gap, file) {
  return wall.horizontal && wall.row + 1 === gap && (wall.col === file || wall.col + 1 === file);
}

function localToGap(wall, gap) {
  return wall.horizontal ? wall.row + 1 === gap : Math.abs(wall.row + 1 - gap) <= 1;
}

function connectedAfterStop(placed, stop, gap) {
  const edge = new Uint8Array(27).fill(1);
  for (const wall of [...placed, stop]) {
    if (wall.horizontal) {
      edge[18 + wall.col] = 0;
      edge[18 + wall.col + 1] = 0;
    } else {
      if (wall.row + 1 >= gap - 1 && wall.row + 1 <= gap) edge[wall.col] = 0;
      if (wall.row + 1 >= gap && wall.row + 1 <= gap + 1) edge[9 + wall.col] = 0;
    }
  }
  const parent = Uint8Array.from({length: 18}, (_, i) => i);
  function find(i) {
    while (parent[i] !== i) i = parent[i];
    return i;
  }
  const merge = (a, b) => { parent[find(a)] = find(b); };
  for (const offset of [0, 9]) {
    for (let file = 0; file < 8; file++) {
      if (edge[offset + file]) merge(offset + file, offset + file + 1);
    }
  }
  for (let file = 0; file < 9; file++) if (edge[18 + file]) merge(file, file + 9);
  return find(stop.col) === find(stop.col + 9) && find(stop.col + 1) === find(stop.col + 10);
}

export function stopsStraightCrossing(finalSet, gap, file, excludes = null, fixedGuard = null) {
  const relevant = finalSet.filter(wall => localToGap(wall, gap));
  const precluded = wall => coversRung(wall, gap, file) || (excludes?.has(wall.index) ?? false);
  const couldPrecedeCrossing = relevant.filter(wall => !precluded(wall));
  const guards = gap < 8 ? [null] : (fixedGuard ? [fixedGuard] : guardWall).filter(guard =>
    !precluded(guard) && compatible(relevant.filter(wall => wall !== guard), guard));
  const signature = [gap, file, guards.map(wall => wall?.index ?? -1).join(','),
    couldPrecedeCrossing.map(wall => wall.index).join(',')].join('/');
  if (results.has(signature)) return results.get(signature);
  const rungKey = gap * 9 + file;
  let possible = rungCutters.get(rungKey);
  if (!possible) {
    possible = walls.filter(wall => coversRung(wall, gap, file));
    rungCutters.set(rungKey, possible);
  }
  // A permanently placed wall spanning this rung cannot have been on the
  // board before the proposed straight crossing. It cannot obstruct the
  // defender's first stop attempt at this rank.
  const blocked = guards.every(guard => {
    const present = guard && !couldPrecedeCrossing.includes(guard)
      ? [...couldPrecedeCrossing, guard] : couldPrecedeCrossing;
    return possible.some(stop => compatible(present, stop) && connectedAfterStop(present, stop, gap));
  });
  if (results.size >= 100_000) results.clear();
  results.set(signature, blocked);
  return blocked;
}
