// Enumerate additions in decreasing wall count. Scatter each child table
// into its immediate parents, instead of storing every bottom-level table.
import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import {compatible, encode, gridOf, pathMask, pawnChildren, positionCount, solve, square, walls}
  from './02-small-studies.mjs';
import {makePawnAttractor} from './slice-pawn-attractor.mjs';
import {streamBottomUpWin} from './slice-bottom-up-proof.mjs';

const [inputFile, outputFile, rawStock, ...options] = process.argv.slice(2);
const stock = Number(rawStock);
assert(inputFile && outputFile && Number.isInteger(stock) && stock >= 1 && stock <= 5);
assert(options.every(option => option === '--compact' || option === '--certificate'
  || option === '--family-certificate' || option === '--vb5-h4-family-certificate'
  || option === '--swap-sides'
  || /^--allow=(?:any|[HV][a-h][1-8])$/.test(option) || option === '--a-stock=2'
  || option === '--a-wins-only'
  || option.startsWith('--queries=')));
const familyCertificate = options.includes('--family-certificate');
const vb5H4Family = options.includes('--vb5-h4-family-certificate');
assert(!(familyCertificate && vb5H4Family));
const makeCertificate = options.includes('--certificate') || familyCertificate || vb5H4Family;
const swapSides = options.includes('--swap-sides');
const allowedOptions = options.filter(option => option.startsWith('--allow='));
assert(allowedOptions.length <= 1 && (!allowedOptions.length || !makeCertificate || allowedOptions[0] === '--allow=any'));
const anySingleWall = allowedOptions[0] === '--allow=any';
const mixedAStock = options.includes('--a-stock=2') ? 2 : Number(anySingleWall);
assert(!mixedAStock || mixedAStock + stock <= 4, 'Mixed-stock mode supports four total walls');
assert(mixedAStock < 2 || !allowedOptions.length);
const compact = options.includes('--compact');
const aWinsOnly = options.includes('--a-wins-only');
assert(!aWinsOnly || (compact && (!allowedOptions.length || anySingleWall) &&
  (!makeCertificate || !mixedAStock)));
assert(stock <= 4 || (aWinsOnly && !makeCertificate));
const maximumAdded = stock + mixedAStock;
const evaluate = compact
  ? makePawnAttractor(aWinsOnly)
  : (grid, exits) => solve(grid, exits, false);
const summary = JSON.parse(readFileSync(inputFile, 'utf8').replace(/^\uFEFF/, ''));
const [input] = summary;
assert(summary.length === 1 && Array.isArray(input.history));
const indexOf = label => (Number(label[1]) - 1) * 9 + label.charCodeAt(0) - 97;
const wallsByName = new Map(walls.map(wall => [wall.label, wall]));
const pawnPairs = positionCount / 2;
const base = [];
const actualStocks = [10, 10];
let a = indexOf('e1'), b = indexOf('e9'), turn = 0;
for (const action of input.history) {
  const wall = wallsByName.get(action);
  if (wall) {
    assert(actualStocks[turn] > 0 && compatible(base, wall));
    actualStocks[turn]--;
    base.push(wall);
    const after = gridOf(base);
    assert(pathMask(after, 8)[a] && pathMask(after, 0)[b]);
  } else {
    assert(/^[a-i][1-9]$/.test(action));
    const target = indexOf(action);
    const expected = turn ? encode(a, target, 0) : encode(target, b, 1);
    let found = false;
    pawnChildren(gridOf(base), a, b, turn, child => { if (child === expected) found = true; });
    assert(found, action);
    if (turn) b = target;
    else a = target;
  }
  turn ^= 1;
}
const originalRoot = [square(a), square(b), 'AB'[turn]];
if (swapSides) {
  assert(!makeCertificate && !mixedAStock && !allowedOptions.length &&
    !options.some(option => option.startsWith('--queries=')));
  const reflectSquare = index => 9 * (8 - Math.floor(index / 9)) + index % 9;
  [a, b] = [reflectSquare(b), reflectSquare(a)];
  turn ^= 1;
  actualStocks.reverse();
  for (let i = 0; i < base.length; i++) {
    const wall = base[i];
    base[i] = walls[16 * (7 - wall.row) + 2 * wall.col + Number(!wall.horizontal)];
  }
}
assert(actualStocks[1] >= stock);

const candidates = walls.filter(wall => compatible(base, wall));
const keywords = options.filter(option => option.startsWith('--queries='));
assert(keywords.length <= 1);
const queryPath = keywords[0]?.slice('--queries='.length);
assert(!(familyCertificate || vb5H4Family) || (queryPath && !allowedOptions.length && !mixedAStock));
assert(!vb5H4Family || stock === 4);
const allowed = allowedOptions.length && !anySingleWall
  ? wallsByName.get(allowedOptions[0].slice('--allow='.length)) : null;
assert(!allowed || (actualStocks[0] && candidates.includes(allowed)));
assert(actualStocks[0] >= mixedAStock);
const collision = candidates.map(wall => Uint8Array.from(candidates, other =>
  Number(!compatible([wall], other))));
const combinations = Array.from({length: candidates.length + 1}, () => new Uint32Array(maximumAdded + 1));
for (let n = 0; n < combinations.length; n++) {
  combinations[n][0] = 1;
  for (let k = 1; k <= Math.min(maximumAdded, n); k++) {
    combinations[n][k] = combinations[n - 1][k - 1] + combinations[n - 1][k];
  }
}
const byLevel = [];
const levelStats = [];
const progressFile = outputFile + '.progress.json';

function encodeLayout(indices) {
  let key = 0;
  for (const index of indices) key = key * 128 + index;
  return key;
}

function indexLayout(indices) {
  let rank = 0;
  for (let i = 0; i < indices.length; i++) rank += combinations[indices[i]][i + 1];
  return rank;
}

const labelOf = value => aWinsOnly
  ? (value === 1 ? 'A' : 'A not winning')
  : ['draw', 'A', 'B'][value];
const emptyCounts = () => aWinsOnly ? {A: 0, 'A not winning': 0} : {A: 0, B: 0, draw: 0};
const rowBytes = aWinsOnly ? Math.ceil(pawnPairs / 8) : pawnPairs;

const queryGroups = Array.from({length: stock + 1}, () => new Map());
const queryList = [];
if (queryPath) {
  const data = JSON.parse(readFileSync(queryPath, 'utf8'));
  assert.deepEqual(data.base, base.map(wall => wall.label).sort());
  const candidateIndices = new Map(candidates.map((wall, i) => [wall.label, i]));
  for (const query of data.queries) {
    const [first, second, side] = query.position;
    assert(/^[a-i][1-9]$/.test(first) && /^[a-i][1-9]$/.test(second) && ['A', 'B'].includes(side));
    const indices = query.added.map(label => candidateIndices.get(label)).sort((a, b) => a - b);
    assert(indices.length <= stock && indices.every(Number.isInteger)
      && new Set(indices).size === indices.length);
    const key = encodeLayout(indices);
    const group = queryGroups[indices.length].get(key) ?? [];
    const entry = {...query, indices,
      index: encode(indexOf(first), indexOf(second), Number(side === 'B'))};
    group.push(entry);
    queryGroups[indices.length].set(key, group);
    queryList.push(entry);
  }
}

function classifyQueries(layout, {valid, outcome}) {
  const matching = queryGroups[layout.length]?.get(encodeLayout(layout));
  if (!matching) return;
  for (const entry of matching) {
    assert(valid[entry.index] && entry.outcome === undefined);
    entry.outcome = labelOf(outcome[entry.index]);
  }
}

function* additions(count, start = 0, prefix = []) {
  if (!count) {
    yield prefix;
    return;
  }
  for (let i = start; i <= candidates.length - count; i++) {
    if (prefix.some(j => collision[i][j])) continue;
    yield* additions(count - 1, i + 1, [...prefix, i]);
  }
}

// Only B can place walls. Store one byte per pair for the three possible
// exit outcomes, and convert to the full position-indexed view for solve().
function allocate(level) {
  const indexes = new Int32Array(combinations[candidates.length][level]).fill(-1);
  const layouts = [...additions(level)];
  for (const [index, layout] of layouts.entries()) indexes[indexLayout(layout)] = index;
  const dataSize = layouts.length * rowBytes;
  if (mixedAStock) {
    const split = new Map();
    for (const {aSpent, bSpent} of spentStocks(level)) {
      split.set(aSpent, [
        aSpent < mixedAStock ? new Uint8Array(dataSize) : null,
        bSpent < stock ? new Uint8Array(dataSize) : null,
      ]);
    }
    return {layouts, indexes, split};
  }
  return {layouts, indexes,
    exits: new Uint8Array(dataSize),
    afterRepair: allowed ? new Uint8Array(dataSize) : null,
  };
}
function* spentStocks(level) {
  const first = Math.max(0, level - stock);
  const last = Math.min(mixedAStock, level);
  for (let aSpent = first; aSpent <= last; aSpent++) yield {aSpent, bSpent: level - aSpent};
}
for (let layer = 0; layer < maximumAdded; layer++) byLevel[layer] = allocate(layer);

const started = Date.now();
const fullExits = new Uint8Array(positionCount);
const repairedExits = new Uint8Array(positionCount);
function unpack(exits, index, target = fullExits, side = 1) {
  if (!exits) {
    for (let pair = 0; pair < pawnPairs; pair++) target[2 * pair + side] = 0;
    return target;
  }
  let offset = index * rowBytes;
  if (aWinsOnly) {
    const exitValue = side === 0 ? 1 : 4;
    for (let pair = 0; pair < pawnPairs; pair++) {
      target[2 * pair + side] = (exits[offset + (pair >> 3)] & (1 << (pair & 7))) ? exitValue : 0;
    }
    return target;
  }
  for (let pair = 0; pair < pawnPairs; pair++) target[2 * pair + side] = exits[offset++];
  return target;
}

function scatter({outcome, valid}, offsets, exits, actingSide = 1) {
  if (aWinsOnly) {
    const childSide = actingSide ^ 1;
    for (let pair = 0; pair < pawnPairs; pair++) {
      const child = 2 * pair + childSide;
      if (!valid[child] || (outcome[child] === 1) !== (actingSide === 0)) continue;
      const byte = pair >> 3;
      const decisive = 1 << (pair & 7);
      for (const offset of offsets) exits[offset + byte] |= decisive;
    }
    return;
  }
  for (let pair = 0; pair < pawnPairs; pair++) {
    const child = 2 * pair + (actingSide ^ 1);
    if (!valid[child]) continue;
    const label = outcome[child] || 4;
    for (const offset of offsets) exits[offset + pair] |= label;
  }
}
const rootIndex = encode(a, b, turn);
let rootValues;
function classifyRoot({outcome, valid}) {
  assert(valid[rootIndex]);
  const counts = emptyCounts();
  for (let index = 0; index < positionCount; index++) {
    if (valid[index]) counts[labelOf(outcome[index])]++;
  }
  return {outcome: labelOf(outcome[rootIndex]), counts};
}
for (let layer = maximumAdded; layer >= 0; layer--) {
  const current = byLevel[layer];
  const parent = byLevel[layer - 1];
  const layouts = current?.layouts ?? additions(layer);
  const levelStarted = Date.now();
  const splits = mixedAStock ? [...spentStocks(layer)] : [];
  let scanned = 0;
  for (const layout of layouts) {
    const placed = [...base, ...layout.map(index => candidates[index])];
    const offsets = !parent ? [] : layout.map((_, omitted) => {
      const parentLayout = layout.filter((_, i) => i !== omitted);
      const index = parent.indexes[indexLayout(parentLayout)];
      assert(index >= 0);
      return index * rowBytes;
    });
    const grid = gridOf(placed);
    if (mixedAStock) {
      // Past ownership does not affect the rules when the remaining
      // stock split and the set of installed walls are known.
      for (const {aSpent, bSpent} of splits) {
        if (current) {
          const [aExits, bExits] = current.split.get(aSpent);
          unpack(aExits, scanned, fullExits, 0);
          unpack(bExits, scanned, fullExits, 1);
        }
        const value = evaluate(grid, current ? fullExits : undefined);
        if (aSpent === 0 && queryPath) classifyQueries(layout, value);
        if (!parent) {
          rootValues = classifyRoot(value);
          continue;
        }
        if (aSpent) scatter(value, offsets, parent.split.get(aSpent - 1)[0], 0);
        if (bSpent) scatter(value, offsets, parent.split.get(aSpent)[1], 1);
      }
    } else {
      const currentExits = current ? unpack(current.exits, scanned) : undefined;
      // On the board where A already used the distinguished wall, only
      // B's remaining placements exist. An A placement in the first
      // arena joins that board at the same pawn pair with B to act.
      const supportsRepair = allowed && compatible(placed, allowed);
      if (supportsRepair) {
        const repaired = evaluate(gridOf([...placed, allowed]),
          current ? unpack(current.afterRepair, scanned, repairedExits) : undefined);
        if (parent) scatter(repaired, offsets, parent.afterRepair);
        if (!currentExits) fullExits.fill(0);
        for (let pair = 0; pair < pawnPairs; pair++) {
          const aTurn = 2 * pair;
          fullExits[aTurn] = repaired.valid[aTurn + 1] ? repaired.outcome[aTurn + 1] || 4 : 0;
        }
      } else if (allowed && currentExits) {
        for (let pair = 0; pair < pawnPairs; pair++) fullExits[2 * pair] = 0;
      }
      const value = evaluate(grid, currentExits ?? (supportsRepair ? fullExits : undefined));
      if (queryPath) classifyQueries(layout, value);
      if (parent) {
        scatter(value, offsets, parent.exits);
      } else {
        rootValues = classifyRoot(value);
      }
    }
    scanned++;
    if (scanned % 50000 === 0) {
      const progress = {phase: layer, scanned, elapsedMs: Date.now() - levelStarted};
      writeFileSync(progressFile, JSON.stringify({progress, completed: levelStats}) + '\n');
      console.log(JSON.stringify(progress));
    }
  }
  levelStats.push({added: layer, layouts: scanned, elapsedMs: Date.now() - levelStarted});
  console.log(JSON.stringify(levelStats.at(-1)));
  if (!makeCertificate) byLevel[layer] = null;
}
const output = {name: input.name, history: input.history, root: [square(a), square(b), 'AB'[turn]],
  actualStocks, analyzedStocks: [allowed ? 1 : mixedAStock, stock],
  ...(swapSides ? {originalRoot, outcomeLabelsSwapped: true} : {}),
  ...(allowed ? {restrictedAPlacements: [allowed.label]} : {}),
  ...rootValues, elapsedMs: Date.now() - started,
  evaluator: aWinsOnly ? 'implicit reverse transitions, A attractor'
    : compact ? 'implicit reverse pawn transitions' : 'explicit transition graph', levelStats};
writeFileSync(outputFile, JSON.stringify(output, null, 2) + '\n');
if (queryPath) {
  const counts = emptyCounts();
  const answered = queryList.map(({index, indices, ...query}) => {
    assert(query.outcome in counts);
    counts[query.outcome]++;
    return query;
  });
  writeFileSync(outputFile + '.queries.json',
    JSON.stringify({modeledStock: output.analyzedStocks, counts, queries: answered}) + '\n');
  console.log(JSON.stringify({queries: queryList.length, counts}));
}
writeFileSync(progressFile, JSON.stringify({complete: true, completed: levelStats}) + '\n');
console.log(JSON.stringify(output));
const h4Starts = vb5H4Family ? queryList.filter(query => query.outcome === 'A') : [];
const proofWinner = vb5H4Family ? (h4Starts.length ? 'A' : null) : rootValues.outcome;
if (makeCertificate && ['A', 'B'].includes(proofWinner)) {
  if (vb5H4Family) {
    assert(queryList.every(query => query.added.length === 1 &&
      query.position.join(',') === 'c7,h4,B'));
    assert(new Set(queryList.map(query => query.added[0])).size === queryList.length);
  }
  if (familyCertificate) {
    assert(rootValues.outcome === 'A' && queryList.length && queryList.every(q => q.outcome === 'A'));
  }
  const storedExits = (layout, remaining, onlyCheck = false) => {
    const level = byLevel[layout.length];
    if (layout.length === maximumAdded) {
      if (!onlyCheck) return undefined;
      return layout.every((index, i) => layout.slice(0, i).every(other => !collision[index][other]));
    }
    const index = level.indexes[indexLayout(layout)];
    if (index < 0) {
      assert(onlyCheck);
      return false;
    }
    if (onlyCheck) return true;
    if (!mixedAStock) return unpack(level.exits, index);
    const [aExits, bExits] = level.split.get(mixedAStock - remaining[0]);
    unpack(aExits, index, fullExits, 0);
    return unpack(bExits, index);
  };
  const certificate = streamBottomUpWin({outputFile: outputFile + '.proof.jsonl',
    stocks: [mixedAStock, stock], rootIndex, winner: proofWinner, base, candidates, storedExits,
    encodeLayout, starts: familyCertificate ? queryList : vb5H4Family ? h4Starts : null});
  const report = [{name: input.name, history: input.history, position: output.root,
    actualStock: actualStocks, certificate,
    ...(familyCertificate ? {family: 'V(b,5)-c4-reference', seedCount: queryList.length} : {}),
    ...(vb5H4Family ? {family: 'V(b,5)-c7-h4', seedCount: h4Starts.length,
      seedWalls: h4Starts.map(query => query.added[0]).sort()} : {})}];
  writeFileSync(outputFile + '.proof-summary.json', JSON.stringify(report, null, 2) + '\n');
  console.log(JSON.stringify(certificate));
}
