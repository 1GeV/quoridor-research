import {gridOf, walls} from './02-small-studies.mjs';

const empty = gridOf([]);
const edgeKey = (p, q) => 81 * Math.min(p, q) + Math.max(p, q);
const edgeWalls = new Map();
for (const wall of walls) for (const p of wall.cells) {
  const q = empty[4 * p + wall.dir];
  const key = edgeKey(p, q);
  const hit = edgeWalls.get(key) ?? [];
  hit.push(wall.index);
  edgeWalls.set(key, hit);
}
const sideways = [[2, 3], [2, 3], [0, 1], [0, 1]];

// Return a complete set of wall placements that can disable the chosen
// immediate finish. null means no current witness; an empty set means the
// witness cannot be cut. A diagonal witness requires its straight landing
// to be closed/offboard; adding walls cannot invalidate that condition.
export function finishingCuts(grid, own, other, goalRow, compatibleOptions) {
  let best = null;
  const offer = (dest, ...edges) => {
    if (dest < 0 || Math.floor(dest / 9) !== goalRow) return;
    const cuts = new Set(edges.flatMap(key => edgeWalls.get(key) ?? [])
      .filter(index => compatibleOptions.some(wall => wall.index === index)));
    if (best === null || cuts.size < best.size) best = cuts;
  };
  for (let dir = 0; dir < 4; dir++) {
    const through = grid[4 * own + dir];
    if (through < 0) continue;
    const approach = edgeKey(own, through);
    if (through !== other) {
      offer(through, approach);
      continue;
    }
    const straight = grid[4 * other + dir];
    if (straight >= 0) offer(straight, approach, edgeKey(other, straight));
    else for (const side of sideways[dir]) {
      const exit = grid[4 * other + side];
      if (exit >= 0) offer(exit, approach, edgeKey(other, exit));
    }
  }
  return best;
}
