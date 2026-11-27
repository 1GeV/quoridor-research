// Experimental bounded uniform-policy solver for the exact wall-envelope belief game.
import { readFileSync, writeFileSync } from 'node:fs';
import { compatible, gridOf, walls, encode } from './02-small-studies.mjs';

const FORMAT = 'quoridor-exact-belief-v1';
const N = 81, board = gridOf([]);
const sideOf = s => { requireThat(s === 'A' || s === 'B', 'Invalid side'); return s === 'B' ? 1 : 0; };
const atGoal = (p, t) => Math.floor(p / 9) === (t ? 0 : 8);
const square = p => String.fromCharCode(97 + p % 9) + (1 + Math.floor(p / 9));
const cell = s => {
  requireThat(typeof s === 'string' && /^[a-i][1-9]$/.test(s), 'Invalid square');
  return (+s[1] - 1) * 9 + s.charCodeAt(0) - 97;
};
const byLabel = new Map(walls.map(w => [w.label, w.index]));
const slot = s => { requireThat(byLabel.has(s), 'Invalid wall label'); return byLabel.get(s); };
const edgeId = (p, q) => Math.min(p, q) * N + Math.max(p, q);
const edgeName = e => square(Math.floor(e / N)) + '-' + square(e % N);
const wallEdges = walls.map(w => w.cells.map(p => edgeId(p, board[4 * p + w.dir])));
const order = (a, b) => {
  for (let i = 0; i < Math.min(a.length, b.length); i++) if (a[i] !== b[i]) return a[i] - b[i];
  return a.length - b.length;
};
const insert = (xs, w) => [...xs, w].sort((a,b) => a-b);
const labels = ids => ids.map(i => walls[i].label);
const names = (a,b,t) => [square(a), square(b), 'AB'[t]];
function requireThat(ok, message) { if (!ok) throw new Error(message); }
function boundedInt(x, low, high) { return Number.isInteger(x) && x >= low && x <= high; }

function footprint(grid, a, b, t, horizon) {
  let current = new Set([encode(a, b, t)]);
  const edges = new Set();
  for (let n = 0; n < horizon; n++, t ^= 1) {
    const next = new Set();
    for (const key of current) {
      const pa = Math.floor(key / 162), pb = Math.floor(key / 2) % N;
      const own = t ? pb : pa, other = t ? pa : pb;
      const add = q => {
        if (!atGoal(q,t)) next.add(t ? encode(pa,q,0) : encode(q,pb,1));
      };
      add(own); // a wall placement changes only the board, not the pawns
      for (let d = 0; d < 4; d++) {
        const q = grid[4 * own + d];
        if (q < 0) continue;
        edges.add(edgeId(own,q));
        if (q !== other) { add(q); continue; }
        // Include the straight-landing inspection AND both perpendicular edges.
        // Even a perpendicular move suppressed on W0 can become legal after a cut.
        for (let j = 0; j < 4; j++) {
          const z = grid[4 * q + j];
          if (z < 0 || z === own) continue; // return edge was already recorded
          edges.add(edgeId(q,z));
          add(z);
        }
      }
    }
    current = next;
  }
  return edges;
}

function distances(grid, turn) {
  const dist = new Int8Array(N).fill(-1), queue = [];
  for (let p = turn ? 0 : 72; p < (turn ? 9 : N); p++) {
    dist[p] = 0;
    queue.push(p);
  }
  for (const p of queue) for (let d = 0; d < 4; d++) {
    const q = grid[4 * p + d];
    if (q >= 0 && dist[q] < 0) { dist[q] = dist[p] + 1; queue.push(q); }
  }
  return dist;
}

function pawnTargets(grid, own, other) {
  const result = new Set();
  for (let d = 0; d < 4; d++) {
    const q = grid[4 * own + d];
    if (q < 0) continue;
    if (q !== other) { result.add(q); continue; }
    const straight = grid[4 * q + d];
    if (straight >= 0) { result.add(straight); continue; }
    for (let j = 0; j < 4; j++) if ((j >> 1) !== (d >> 1)) {
      const z = grid[4 * q + j];
      if (z >= 0) result.add(z);
    }
  }
  return [...result];
}

function model(c) {
  const {entry,horizon} = c, attacker = sideOf(c.attacker);
  requireThat(boundedInt(horizon,1,40), 'Horizon must be 1..40');
  requireThat(c.attackerWalls === undefined || typeof c.attackerWalls === 'boolean', 'Invalid attackerWalls flag');
  const allowAttackerWalls = c.attackerWalls !== false;
  const lim = c.limits ?? {};
  const limit = {nodes:lim.nodes ?? 2500, wallTests:lim.wallTests ?? 100000, belief:lim.belief ?? 3000};
  requireThat(boundedInt(limit.nodes,1,30000) && boundedInt(limit.wallTests,1,500000)
    && boundedInt(limit.belief,1,10000), 'Limits out of range');
  const [a,b,t] = [cell(entry.position[0]),cell(entry.position[1]),sideOf(entry.position[2])];
  requireThat(entry.position.length === 3 && a !== b && !atGoal(a,0) && !atGoal(b,1), 'Invalid nonterminal entry');
  const stock = entry.stocks;
  requireThat(Array.isArray(stock) && stock.length === 2 && stock.every(x => boundedInt(x,0,10)), 'Invalid stocks');
  const base = entry.walls.map(slot);
  requireThat(order(base,[...new Set(base)].sort((x,y) => x-y)) === 0,
    'Entry wall labels must be distinct and in board order');
  requireThat(base.length + stock[0] + stock[1] <= 20, 'Impossible total wall inventory');
  for (let i = 0; i < base.length; i++)
    requireThat(compatible(base.slice(0,i).map(w => walls[w]),walls[base[i]]), 'Conflicting entry walls');
  const boardCache = new Map();
  function geometry(ids) {
    const key = ids.join(',');
    let layer = boardCache.get(key);
    if (!layer) {
      const placed = ids.map(i => walls[i]), grid = gridOf(placed);
      layer = {placed, grid, d:[distances(grid,0),distances(grid,1)]};
      if (boardCache.size === 4096) boardCache.delete(boardCache.keys().next().value);
      boardCache.set(key,layer);
    }
    return layer;
  }
  const combined = (v,h) => [...base,...v,...h].sort((x,y) => x-y);
  const entryLayer = geometry(base);
  requireThat(entryLayer.d[0][a] >= 0 && entryLayer.d[1][b] >= 0, 'Entry lacks a goal route');
  const edges = footprint(entryLayer.grid,a,b,t,horizon);
  const visible = [], hidden = [];
  for (const w of walls) if (compatible(entryLayer.placed,w))
    (wallEdges[w.index].some(e => edges.has(e)) ? visible : hidden).push(w.index);
  const kind = new Map([...visible.map(w => [w,'visible']),...hidden.map(w => [w,'hidden'])]);
  const root = {a,b,t,stock,left:horizon,v:[],omega:[[]]};
  const stats = {nodes:0,wallTests:0,maxBelief:1};
  const cap = reason => { throw new Limit(reason); };
  function wallTest(s,h,w) {
    if (stats.wallTests === limit.wallTests) cap('wallTests');
    stats.wallTests++;
    const ids = combined(s.v,h);
    if (!compatible(geometry(ids).placed,walls[w])) return 'conflict';
    const {d} = geometry(insert(ids,w));
    const reason = (d[0][s.a] < 0 ? 'A' : '') + (d[1][s.b] < 0 ? 'B' : '');
    return reason ? 'route-' + reason : 'legal';
  }
  function* next(s, only = null) {
    if (s.left === 0) return;
    const stay = { ...s, t:s.t ^ 1, left:s.left - 1 };
    const {grid,d} = geometry(combined(s.v,[]));
    const pawn = s.t ? s.b : s.a, other = s.t ? s.a : s.b;
    const dests = pawnTargets(grid,pawn,other).sort((p,q) => d[s.t][p] - d[s.t][q] || p-q);
    for (const p of dests) if (only === null || only === square(p)) {
      const child = atGoal(p,s.t) ? s.t : (s.t ? {...stay,b:p} : {...stay,a:p});
      yield { move:square(p), child };
    }
    if (!s.stock[s.t] || (s.t === attacker && !allowAttackerWalls)) return;
    const paid = { ...stay, stock:s.stock.map((x,i) => x - Number(i === s.t)) };
    const own = s.t === attacker;
    for (const w of visible) {
      const move = walls[w].label;
      if (only !== null && only !== move) continue;
      const retained = [];
      for (const h of s.omega) {
        if (wallTest(s,h,w) === 'legal') retained.push(h);
        else if (own) break;
      }
      if (retained.length && (!own || retained.length === s.omega.length))
        yield {move,child:{...paid,v:insert(s.v,w),omega:retained}};
    }
    if (own || (only !== null && only !== 'hidden')) return;
    const unique = new Map();
    let legalExtensions = 0;
    for (const h of s.omega) for (const w of hidden) {
      if (wallTest(s,h,w) !== 'legal') continue;
      const after = insert(h,w);
      unique.set(after.join(','),after);
      legalExtensions++;
      if (unique.size > limit.belief) cap('belief'); // never truncate a belief
    }
    if (unique.size) {
      stats.maxBelief = Math.max(stats.maxBelief,unique.size);
      yield {move:'hidden',child:{...paid,omega:[...unique.values()].sort(order)},legalExtensions};
    }
  }
  const key = s => [s.a,s.b,s.t,...s.stock,s.left,s.v.join(','),s.omega.map(h=>h.join(',')).join(';')].join(':');
  const describe = (s,choice) => [names(s.a,s.b,s.t),s.stock,s.left,labels(s.v),s.omega.map(labels),choice];
  return {root,attacker,edges,visible,hidden,kind,limit,stats,geometry,combined,next,key,describe,wallTest};
}

class Limit extends Error {}

function solve(m) {
  const memo = new Map();
  function search(s) {
    if (!s.left) return false;
    const k = m.key(s);
    if (memo.has(k)) return memo.get(k);
    if (m.stats.nodes === m.limit.nodes) throw new Limit('nodes');
    m.stats.nodes++;
    const own = s.t === m.attacker;
    const distance = m.geometry(m.combined(s.v,[])).d[m.attacker][m.attacker ? s.b : s.a];
    const turns = Math.floor((s.left + Number(own)) / 2);
    const edges = [];
    let result = false;
    // Every pawn move (including a jump) traverses at most two open edges.
    if (distance >= 0 && distance <= 2 * turns) for (const {move,child} of m.next(s)) {
      const ok = typeof child === 'number' ? child === m.attacker : search(child);
      if (own && ok) { result = {s,choice:move,children:[child]}; break; }
      if (!own && !ok) { edges.length = 0; break; }
      if (!own) edges.push(child);
    }
    if (!own && edges.length) result = {s,choice:null,children:edges};
    memo.set(k,result);
    return result;
  }

  let answer;
  try { answer = search(m.root); }
  catch (e) { if (!(e instanceof Limit)) throw e; return {status:'capped',cap:e.message}; }
  if (!answer) return {status:'no-uniform-win-within-horizon'};
  const todo = [m.root], seen = new Set(), rows = [];
  for (const s of todo) {
    const k = m.key(s);
    if (seen.has(k)) continue;
    seen.add(k);
    const {choice,children} = memo.get(k);
    rows.push(m.describe(s,choice));
    for (const child of children) if (typeof child !== 'number') todo.push(child);
  }
  return {status:'certified-candidate',certificate:{rows}};
}

function probe(m,p) {
  let s = m.root;
  const steps = [];
  for (const move of p.path) {
    const transition = m.next(s,move).next().value;
    requireThat(transition && typeof transition.child !== 'number', 'Probe requires a legal nonterminal transition: ' + move);
    s = transition.child;
    steps.push({move,belief:s.omega.length,...(move === 'hidden' ? {legalExtensions:transition.legalExtensions} : {})});
  }
  const check = raw => {
    const ids = raw.map(slot);
    requireThat(order(ids,[...new Set(ids)].sort((a,b) => a-b)) === 0,
      'Probe layout must be sorted and contain distinct slots');
    return s.omega.findIndex(h => order(h,ids) === 0);
  };
  return {
    steps, position:names(s.a,s.b,s.t), stocks:s.stock, left:s.left,
    visible:labels(s.v), belief:s.omega.length, hiddenPerLayout:s.omega[0].length,
    beliefLayouts:s.omega.map(labels),
    layouts:(p.layouts ?? []).map(raw => check(raw) >= 0),
    walls:(p.walls ?? []).map(({wall,layoutSamples = []}) => {
      const w = slot(wall);
      const status = s.omega.map(h => m.wallTest(s,h,w));
      return {wall,kind:m.kind.get(w) ?? 'unavailable',
        legalHistories:status.filter(r => r === 'legal').length,
        emitted:Boolean(m.next(s,wall).next().value),
        samples:layoutSamples.map(raw => {
          const i = check(raw);
          return i < 0 ? 'not-in-belief' : status[i];
        }),
      };
    }),
  };
}

const [, , input, output] = process.argv;
if (!input || !output || process.argv.length !== 4)
  throw new Error('Usage: node frontier-exact-belief.mjs CASES.json NEW-RESULT.json');
const data = JSON.parse(readFileSync(input,'utf8').replace(/^\uFEFF/,''));
requireThat(Array.isArray(data.cases) && data.cases.length > 0 && data.cases.length <= 16, 'Expected 1..16 cases');
const seenNames = new Set();
const results = data.cases.map(c => {
  requireThat(typeof c.name === 'string' && c.name && !seenNames.has(c.name), 'Names must be unique');
  seenNames.add(c.name);
  const m = model(c);
  const result = c.search === false ? {status:'probe-only'} : solve(m);
  let probes;
  if (c.probes !== undefined) {
    requireThat(Array.isArray(c.probes) && c.probes.length <= 16, 'Expected at most 16 probes per case');
    // Independently bounded so search does not consume the probe allowance.
    probes = c.probes.map(p => {
      requireThat(Array.isArray(p.path) && p.path.length <= c.horizon, 'Probe path exceeds horizon');
      requireThat(p.path.every(move => typeof move === 'string'), 'Malformed probe move');
      requireThat((p.walls?.length ?? 0) <= 128 && (p.layouts?.length ?? 0) <= 128,
        'Too many probe queries');
      return probe(model(c),p);
    });
  }
  return {name:c.name,case:c,...result,limits:m.limit,stats:m.stats,
    footprintEdges:m.edges.size,footprint:[...m.edges].sort((a,b)=>a-b).map(edgeName),visibleSlots:m.visible.length,hiddenSlots:m.hidden.length,
    ...(probes ? {probes} : {})};
});
writeFileSync(output,JSON.stringify({format:FORMAT,results},null,2)+'\n',{flag:'wx'});

