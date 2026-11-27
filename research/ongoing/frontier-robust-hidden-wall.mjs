import {compatible, gridOf} from './02-small-studies.mjs';

// All omitted walls in a concrete history must be compatible with known.
// This superset need not itself be a legal wall layout: gridOf only deletes
// edges, so its graph is a common subgraph of every represented layout.
export function pessimisticBoard(known, hiddenSlots) {
  const possible = hiddenSlots.filter(w => compatible(known, w));
  return {possible, grid: gridOf([...known, ...possible])};
}

const base = gridOf([]);
export function robustWallRule(grid, possible, wall, a, b) {
  if (!compatible(possible, wall)) return null;
  const after = grid.slice();
  const cut = wall.cells.map(p => [p, base[p*4+wall.dir]]);
  for (const [p,q] of cut) {
    after[p*4+wall.dir] = -1;
    after[q*4+(wall.dir^1)] = -1;
  }
  const id = new Int8Array(81).fill(-1);
  const goals = [];
  function component(start) {
    if (id[start] >= 0) return id[start];
    const i = goals.length, queue = [start];
    id[start] = i;
    let targetRows = 0;
    for (const p of queue) {
      if (p < 9) targetRows |= 1;
      if (p >= 72) targetRows |= 2;
      for (let d=0; d<4; d++) {
        const q = after[p*4+d];
        if (q >= 0 && id[q] < 0) {id[q] = i; queue.push(q);}
      }
    }
    goals.push(targetRows);
    return i;
  }
  if (cut.every(([p,q]) => component(p) === component(q))) return 'detours';
  if ((goals[component(a)] & 2) && (goals[component(b)] & 1)) return 'common-paths';
  return null;
}
