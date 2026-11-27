import {writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';

const all = Array.from({length: 128}, (_, index) => ({
  index, kind: index & 1 ? 'V' : 'H', col: (index >>> 1) & 7, row: 1 + (index >>> 4),
}));
const wall = (kind, col, row) => ({kind, col, row});
const label = value => value.kind + String.fromCharCode(97 + value.col) + value.row;

function compatible(left, right) {
  if (left.kind !== right.kind) return left.col !== right.col || left.row !== right.row;
  return left.kind === 'H' ? left.row !== right.row || Math.abs(left.col - right.col) > 1
    : left.col !== right.col || Math.abs(left.row - right.row) > 1;
}

const conflicts = all.map(left => all.map(right => Number(!compatible(left, right))));
const pop = Uint8Array.from({length: 128}, (_, value) => {
  let count = 0;
  for (let bits = value; bits; bits &= bits - 1) count++;
  return count;
});
const stripIndices = all.map(value => {
  let slots = 0;
  for (let gap = 2; gap <= 8; gap++) {
    if (value.kind === 'H' ? value.row === gap : Math.abs(value.row - gap) <= 1) slots |= 1 << (gap - 2);
  }
  return slots;
});

const maskCache = new Map();
function component(placed, anchor, gap) {
  const parent = Uint8Array.from({length: 18}, (_, n) => n);
  function root(node) {
    while (parent[node] !== node) node = parent[node];
    return node;
  }
  function merge(a, b) { parent[root(a)] = root(b); }
  for (let row = 0; row <= 1; row++) {
    for (let col = 0; col < 8; col++) {
      if (placed.some(w => w.kind === 'V' && w.col === col &&
        (w.row === gap + row || w.row + 1 === gap + row))) continue;
      merge(col + row * 9, col + 1 + row * 9);
    }
  }
  for (let col = 0; col < 9; col++) {
    if (placed.some(w => w.kind === 'H' && w.row === gap &&
      (w.col === col || w.col + 1 === col))) continue;
    merge(col, col + 9);
  }
  return root(anchor) === root(anchor + 9) && root(anchor + 1) === root(anchor + 10);
}

export function guaranteedMask(indices, gap) {
  const top = gap === 8;
  const local = indices.filter(id => stripIndices[id] & (1 << (gap - 2)))
    .map(id => all[id]);
  if (local.some(w => w.kind === 'H')) return top ? 16 : 0;
  const key = [Number(top), ...local.map(w => (w.row - gap + 1) * 8 + w.col)].join(',');
  if (maskCache.has(key)) return maskCache.get(key);
  function attempt(placed, already) {
    let result = already;
    for (let anchor = 0; anchor < 8; anchor++) {
      const candidate = wall('H', anchor, gap);
      if (placed.every(w => compatible(candidate, w)) && component([...placed, candidate], anchor, gap)) {
        result |= 3 << anchor;
      }
    }
    return result;
  }
  let guaranteed;
  if (top) {
    guaranteed = 511;
    for (const anchor of [3, 4]) {
      const guard = wall('H', anchor, gap);
      // If the guard conflicts with a final attacker wall, that guard could
      // never persist alongside this final set.
      if (local.some(w => !compatible(guard, w))) continue;
      guaranteed &= attempt([...local, guard], 3 << anchor);
    }
    guaranteed |= 16;
  } else guaranteed = attempt(local, 0);
  maskCache.set(key, guaranteed);
  return guaranteed;
}

function allowTrace(indices, budget) {
  const possibleFiles = 511 & (((1 << (2 * Math.min(4, budget) + 1)) - 1)
    << (4 - Math.min(4, budget)));
  const masks = new Uint16Array(7);
  let requiringMoves = 0;
  for (let i = 0; i < 7; i++) {
    masks[i] = guaranteedMask(indices, i + 2);
    if ((masks[i] & possibleFiles) === possibleFiles && ++requiringMoves > budget) return false;
  }
  let best = Int8Array.from({length: 9}, (_, file) => Math.abs(file - 4));
  for (const mask of masks) {
    const next = new Int8Array(9).fill(127);
    let canContinue = false;
    for (let file = 0; file < 9; file++) {
      const cost = best[file];
      if (cost > budget) continue;
      const remaining = budget - cost;
      for (let out = Math.max(file - remaining, 0); out <= Math.min(file + remaining, 8); out++) {
        if (out === file && (mask & (1 << file))) continue;
        canContinue = true;
        next[out] = Math.min(next[out], cost + Math.abs(file - out));
      }
    }
    if (!canContinue) return false;
    best = next;
  }
  return true;
}

function enumerate(k) {
  const budget = horizon - 8 - k;
  const candidates = [];
  const selection = [];
  const inspected = {compatible: 0, eligible: 0};
  function visit(start, remaining, any, twice, singlyPossible) {
    if (remaining === 0) {
      inspected.compatible++;
      const possiblyAvoided = budget >= 4 ? any : budget === 3 ? twice | singlyPossible : twice;
      if (pop[possiblyAvoided & 63] < 6 - budget) return;
      inspected.eligible++;
      if (allowTrace(selection, budget)) candidates.push(selection.map(id => label(all[id])));
      return;
    }
    for (let index = start; index <= 128 - remaining; index++) {
      if (selection.some(other => conflicts[index][other])) continue;
      const w = all[index];
      const touching = stripIndices[index];
      const between = w.row >= 2 && w.row <= 7 ? 1 << (w.row - 2) : 0;
      selection.push(index);
      visit(index + 1, remaining - 1, any | touching,
        twice | (w.kind === 'H' ? touching : any & touching), singlyPossible | between);
      selection.pop();
    }
  }
  visit(0, k, 0, 0, 0);
  return {k, budget, ...inspected, survivors: candidates.length, candidates};
}

const horizon = process.argv.includes('--fifteen') ? 15 : 14;
if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
const selected = process.argv.slice(2).filter(value => value !== '--fifteen').map(Number);
if (!selected.length || selected.some(k => !Number.isInteger(k) || k < 1 || k > horizon - 9)) {
  throw Error('Pass one or more wall counts, from 1 through horizon minus nine.');
}
for (const k of selected) {
  const result = enumerate(k);
  writeFileSync(new URL('./research-root-delay-' + horizon + '-k' + k + '.json', import.meta.url),
    JSON.stringify(result) + '\n');
  console.log(k, result.compatible, result.eligible, result.survivors);
}
}
