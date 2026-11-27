// Sound bounded abstraction for a pawn-only attacker versus live reserves.
import {compatible, gridOf, walls, winA, winB, pawnChildren, positionCount, encode} from './02-small-studies.mjs';

const goals = [winA, winB];
const empty = gridOf([]);
export const cell = sq => (+sq[1] - 1) * 9 + sq.charCodeAt(0) - 97;
export const square = p => String.fromCharCode(97 + p % 9) + (Math.floor(p / 9) + 1);
const atGoal = (p, side) => side ? p < 9 : p >= 72;
export const byLabel = new Map(walls.map(w => [w.label, w]));
const ekey = (p, q) => Math.min(p, q) * 81 + Math.max(p, q);
const edgesOf = wall => wall.cells.map(p => ekey(p, empty[4 * p + wall.dir]));

// Explore all pawn pairs that occur under stays and unrestricted open
// two-edge jumps. Include each open approach edge and each open edge
// queried at the other pawn after contact, including the test of straight
// jump availability. Do not continue after a goal.
function footprint(grid, a, b, turn, horizon) {
  let current = new Set([encode(a, b, turn)]);
  const edges = new Set();
  for (let ply = 0; ply < horizon; ply++) {
    const next = new Set();
    for (const key of current) {
      const pa = Math.floor(key / 162), pb = Math.floor(key / 2) % 81, t = key & 1;
      const start = t ? pb : pa, occupied = t ? pa : pb;
      const add = dest => {
        if (!atGoal(dest, t)) next.add(t ? encode(pa, dest, 0) : encode(dest, pb, 1));
      };
      add(start);
      for (let d = 0; d < 4; d++) {
        const q = grid[4 * start + d];
        if (q < 0) continue;
        edges.add(ekey(start, q));
        if (q !== occupied) add(q);
        else for (let j = 0; j < 4; j++) {
          const r = grid[4 * q + j];
          if (r < 0) continue;
          edges.add(ekey(q, r));
          if (r !== start) add(r);
        }
      }
    }
    current = next;
  }
  return edges;
}

function distance(grid, side) {
  const value = new Int8Array(81).fill(-1);
  const queue = [];
  for (let p = 0; p < 81; p++) if (atGoal(p, side)) {
    value[p] = 0;
    queue.push(p);
  }
  for (const p of queue) for (let j = 0; j < 4; j++) {
    const q = grid[4 * p + j];
    if (q >= 0 && value[q] < 0) { value[q] = value[p] + 1; queue.push(q); }
  }
  return value;
}

export function project(placed, a, b, t, attacker, reserve, horizon, cap = 16000) {
  const visibleEdges = footprint(gridOf(placed), a, b, t, horizon);
  const available = walls.filter(w => compatible(placed, w));
  const visible = available.filter(w => edgesOf(w).some(edge => visibleEdges.has(edge)));
  const hidden = available.length - visible.length;
  const layers = new Map(), rows = new Map();
  const limited = Symbol('limited');
  let nodes = 0;
  const label = (a, b, turn, stock, ply, layer) => [a,b,turn,stock,ply,layer.key].join(':');
  function geometry(extra) {
    const key = extra.map(w => w.index).join(',');
    if (!layers.has(key)) {
      const grid = gridOf([...placed, ...extra]);
      layers.set(key, {extra, key, grid, d: [distance(grid, 0), distance(grid, 1)]});
    }
    return layers.get(key);
  }
  function* pawnActions(a, b, turn, layer) {
    const options = [];
    pawnChildren(layer.grid, a, b, turn, child => {
      if (child >= positionCount) options.push(['goal', child]);
      else {
        const na = Math.floor(child / 162), nb = Math.floor(child / 2) % 81;
        options.push([square(turn ? nb : na), [na, nb]]);
      }
    });
    options.sort((x,y) => {
      const score = ([,v]) => typeof v === 'number' ? -1 : layer.d[turn][v[turn]];
      return score(x) - score(y);
    });
    yield* options;
  }
  function* children(a, b, turn, stock, layer) {
    yield* pawnActions(a, b, turn, layer);
    if (turn === attacker || stock === 0) return;
    // This can give the defender more options than the true hidden history.
    if (hidden) yield ['hidden', layer];
    for (const w of visible) {
      if (!compatible(layer.extra, w)) continue;
      const after = geometry([...layer.extra,w].sort((x,y) => x.index-y.index));
      if (after.d[0][a] >= 0 && after.d[1][b] >= 0) yield [w.label, after];
    }
  }
  function childOf(a, b, turn, stock, ply, layer, next) {
    if (typeof next === 'number') return next === goals[attacker];
    return Array.isArray(next)
      ? solve(...next, turn ^ 1, stock, ply - 1, layer)
      : solve(a, b, turn ^ 1, stock - 1, ply - 1, next);
  }
  function solve(a,b,turn,stock,ply,layer) {
    if (ply <= 0) return false;
    const own = turn === attacker;
    const turns = Math.floor((ply+Number(own))/2);
    const gap = Math.abs(Math.floor(a/9)-Math.floor(b/9)) + Math.abs(a%9-b%9);
    const noJumps = Math.floor((Math.min(ply,gap-1)+Number(own))/2);
    if (2 * turns - noJumps < layer.d[attacker][attacker ? b : a]) return false;
    const key = label(a,b,turn,stock,ply,layer);
    if (rows.has(key)) return rows.get(key) !== false;
    if (++nodes > cap) throw limited;
    let hasMove = false;
    for (const [action,next] of children(a,b,turn,stock,layer)) {
      hasMove = true;
      const outcome = childOf(a,b,turn,stock,ply,layer,next);
      if (outcome === own) {
        rows.set(key, own ? action : false);
        return own;
      }
    }
    const result = !own && hasMove;
    rows.set(key, result ? null : false);
    return result;
  }
  const start = geometry([]);
  let win;
  try { win = solve(a,b,t,reserve,horizon,start); }
  catch (e) { if (e !== limited) throw e; win = null; }
  const proof = [], seen = new Set();
  function collect(a,b,t,stock,ply,layer) {
    const key = label(a,b,t,stock,ply,layer);
    if (seen.has(key)) return;
    seen.add(key);
    const action = rows.get(key);
    if (action === undefined || action === false) throw Error('Missing proof row');
    proof.push([square(a),square(b),t,stock,ply,layer.extra.map(w => w.label),action]);
    for (const [move,next] of children(a,b,t,stock,layer)) {
      if (action !== null && action !== move) continue;
      if (typeof next === 'number') {
        if (next !== goals[attacker]) throw Error('Wrong proof goal');
      } else if (Array.isArray(next)) collect(...next,t^1,stock,ply-1,layer);
      else collect(a,b,t^1,stock-1,ply-1,next);
    }
  }
  if (win) collect(a,b,t,reserve,horizon,start);
  return {win, nodes: Math.min(cap,nodes), layers: layers.size, edges: visibleEdges.size,
    hidden, visible: visible.map(w => w.label), proof};
}
