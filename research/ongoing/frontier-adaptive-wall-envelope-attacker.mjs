// Conservative finite-horizon solver. Optional robust route checks allow some
// attacker walls after hidden defender placements without tracking histories.
import {compatible, gridOf, walls, winA, winB, pawnChildren, positionCount, encode} from './02-small-studies.mjs';
import {pessimisticBoard, robustWallRule} from './frontier-robust-hidden-wall.mjs';

const goals = [winA, winB];
const empty = gridOf([]);
export const cell = sq => (+sq[1] - 1) * 9 + sq.charCodeAt(0) - 97;
export const square = p => String.fromCharCode(97 + p % 9) + (Math.floor(p / 9) + 1);
const atGoal = (p, side) => side ? p < 9 : p >= 72;
export const byLabel = new Map(walls.map(w => [w.label, w]));
const ekey = (p, q) => Math.min(p, q) * 81 + Math.max(p, q);
const edgesOf = wall => wall.cells.map(p => ekey(p, empty[4 * p + wall.dir]));

export function footprint(grid, a, b, turn, horizon) {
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
  const value = new Int8Array(81).fill(-1), queue = [];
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

export function project(placed, a, b, turn, attacker, stocks, horizon, cap = 12000, options = {}) {
  if (!Array.isArray(stocks) || stocks.length !== 2 || stocks.some(x => !Number.isInteger(x) || x < 0 || x > 10))
    throw new Error('Expected exact A/B wall stocks');
  const visibleEdges = footprint(gridOf(placed), a, b, turn, horizon);
  const available = walls.filter(w => compatible(placed, w));
  const visible = available.filter(w => edgesOf(w).some(edge => visibleEdges.has(edge)));
  const hiddenSlots = available.filter(w => edgesOf(w).every(edge => !visibleEdges.has(edge)));
  const hidden = hiddenSlots.length;
  const layers = new Map(), rows = new Map(), limited = Symbol('limited');
  let nodes = 0;
  const label = (a,b,turn,stockA,stockB,hiddenUsed,ply,layer) =>
    [a,b,turn,stockA,stockB,Number(hiddenUsed),ply,layer.key].join(':');

  function geometry(extra) {
    const key = extra.map(w => w.index).join(',');
    if (!layers.has(key)) {
      if (layers.size >= (options.layoutCap ?? Infinity)) throw limited;
      const grid = gridOf([...placed, ...extra]);
      layers.set(key, {extra, key, grid, d: [distance(grid, 0), distance(grid, 1)]});
    }
    return layers.get(key);
  }

  function* pawnActions(a,b,turn,layer) {
    const options = [];
    pawnChildren(layer.grid,a,b,turn,child => {
      if (child >= positionCount) options.push(['goal',child]);
      else {
        const na = Math.floor(child / 162), nb = Math.floor(child / 2) % 81;
        options.push([square(turn ? nb : na),{a:na,b:nb}]);
      }
    });
    options.sort((x,y) => {
      const score = ([,v]) => typeof v === 'number' ? -1 : layer.d[turn][turn === 0 ? v.a : v.b];
      return score(x)-score(y);
    });
    yield* options;
  }

  function* children(a,b,turn,stockA,stockB,hiddenUsed,layer) {
    for (const [action,next] of pawnActions(a,b,turn,layer)) {
      yield [action,typeof next === 'number' ? next : {
        ...next, turn:turn^1, stockA, stockB, hiddenUsed, layer
      }];
    }
    const moverStock = turn === 0 ? stockA : stockB;
    if (moverStock === 0) return;
    if (turn === attacker) {
      if (hiddenUsed && !options.robust) return;
      for (const w of visible) {
        if (!compatible(layer.extra,w)) continue;
        if (hiddenUsed) {
          const pess = layer.pess ??= pessimisticBoard([...placed,...layer.extra], hiddenSlots);
          if (!robustWallRule(pess.grid, pess.possible, w, a, b)) continue;
        }
        const after = geometry([...layer.extra,w].sort((x,y)=>x.index-y.index));
        if (after.d[0][a] < 0 || after.d[1][b] < 0) continue;
        yield [w.label,{
          a,b,turn:turn^1,stockA:stockA-(turn===0),stockB:stockB-(turn===1),
          hiddenUsed,layer:after
        }];
      }
      return;
    }
    // A hidden defender wall spends a turn and stock. Its identity is omitted;
    // only history-independent attacker walls can be selected after this.
    if (hidden) yield ['hidden',{
      a,b,turn:turn^1,stockA:stockA-(turn===0),stockB:stockB-(turn===1),hiddenUsed:true,layer
    }];
    for (const w of visible) {
      if (!compatible(layer.extra,w)) continue;
      const after = geometry([...layer.extra,w].sort((x,y)=>x.index-y.index));
      if (after.d[0][a] < 0 || after.d[1][b] < 0) continue;
      yield [w.label,{
        a,b,turn:turn^1,stockA:stockA-(turn===0),stockB:stockB-(turn===1),hiddenUsed,layer:after
      }];
    }
  }

  function solve(a,b,turn,stockA,stockB,hiddenUsed,ply,layer) {
    if (ply <= 0) return false;
    const own = turn === attacker;
    const turns = Math.floor((ply+Number(own))/2);
    const gap = Math.abs(Math.floor(a/9)-Math.floor(b/9))+Math.abs(a%9-b%9);
    const noJumps = Math.floor((Math.min(ply,gap-1)+Number(own))/2);
    if (2*turns-noJumps < layer.d[attacker][attacker ? b : a]) return false;
    const key = label(a,b,turn,stockA,stockB,hiddenUsed,ply,layer);
    if (rows.has(key)) return rows.get(key) !== false;
    if (++nodes > cap) throw limited;
    let hasMove = false;
    for (const [action,next] of children(a,b,turn,stockA,stockB,hiddenUsed,layer)) {
      hasMove = true;
      const outcome = typeof next === 'number'
        ? next === goals[attacker]
        : solve(next.a,next.b,next.turn,next.stockA,next.stockB,next.hiddenUsed,ply-1,next.layer);
      if (outcome === own) {
        rows.set(key,own ? action : false);
        return own;
      }
    }
    const result = !own && hasMove;
    rows.set(key,result ? null : false);
    return result;
  }

  const start = geometry([]);
  let win;
  try { win=solve(a,b,turn,stocks[0],stocks[1],false,horizon,start); }
  catch(e) { if(e!==limited) throw e; win=null; }

  const proof=[],seen=new Set();
  function collect(a,b,turn,stockA,stockB,hiddenUsed,ply,layer) {
    const key=label(a,b,turn,stockA,stockB,hiddenUsed,ply,layer);
    if(seen.has(key)) return;
    seen.add(key);
    const action=rows.get(key);
    if(action===undefined || action===false) throw new Error('Missing proof row');
    proof.push([square(a),square(b),turn,stockA,stockB,hiddenUsed,ply,layer.extra.map(w=>w.label),action]);
    for(const [move,next] of children(a,b,turn,stockA,stockB,hiddenUsed,layer)) {
      if(action!==null && action!==move) continue;
      if(typeof next==='number') {
        if(next!==goals[attacker]) throw new Error('Wrong proof goal');
      } else collect(next.a,next.b,next.turn,next.stockA,next.stockB,next.hiddenUsed,ply-1,next.layer);
      if(action!==null) break;
    }
  }
  if(win) collect(a,b,turn,stocks[0],stocks[1],false,horizon,start);
  return {win,nodes:Math.min(cap,nodes),layers:layers.size,edges:visibleEdges.size,
    hidden,visible:visible.map(w=>w.label),proof};
}

