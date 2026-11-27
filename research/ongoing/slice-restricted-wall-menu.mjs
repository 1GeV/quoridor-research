// Exact A-winning region with a small menu of A placements and unrestricted B placements.
import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import {compatible, encode, gridOf, pathMask, pawnChildren, positionCount, square, walls} from './02-small-studies.mjs';
import {makePawnAttractor} from './slice-pawn-attractor.mjs';

const [inputFile, outputFile, bText, aText, ...menuLabels] = process.argv.slice(2);
const bStock = Number(bText);
const aStock = Number(aText);
assert(inputFile && outputFile && [0, 1, 2, 3].includes(bStock));
assert([0, 1, 2].includes(aStock) && menuLabels.length >= aStock && menuLabels.length <= 5);
assert(new Set(menuLabels).size === menuLabels.length);
const [input] = JSON.parse(readFileSync(inputFile, 'utf8').replace(/^\uFEFF/, ''));
const byLabel = new Map(walls.map(wall => [wall.label, wall]));
const base = [];
const actual = [10, 10];
const cell = label => 9 * (Number(label[1]) - 1) + label.charCodeAt(0) - 97;
const positions = [cell('e1'), cell('e9')];
let turn = 0;
for (const action of input.history) {
  const wall = byLabel.get(action);
  if (wall) {
    assert(actual[turn] > 0 && compatible(base, wall));
    actual[turn]--;
    base.push(wall);
    const grid = gridOf(base);
    assert(pathMask(grid, 8)[positions[0]] && pathMask(grid, 0)[positions[1]]);
  } else {
    assert(/^[a-i][1-9]$/.test(action));
    const target = cell(action);
    const next = [...positions];
    next[turn] = target;
    const expected = encode(...next, turn ^ 1);
    let found = false;
    pawnChildren(gridOf(base), ...positions, turn, child => { if (child === expected) found = true; });
    assert(found, action);
    positions[turn] = target;
  }
  turn ^= 1;
}
assert(aStock <= actual[0] && bStock <= actual[1]);
const menu = menuLabels.map(label => byLabel.get(label));
assert(menu.every(wall => wall && compatible(base, wall)));
const candidates = walls.filter(wall => compatible(base, wall));
const pairs = positionCount / 2;
const bytesPerRow = Math.ceil(pairs / 8);
const fullExits = new Uint8Array(positionCount);
const evaluate = makePawnAttractor(true);
const selectionOf = mask => menu.filter((_, bit) => mask & (1 << bit));
const masks = Array.from({length: 1 << menu.length}, (_, mask) => mask)
  .filter(mask => selectionOf(mask).length <= aStock)
  .filter(mask => selectionOf(mask).every((wall, i, group) => compatible(group.slice(0, i), wall)))
  .sort((left, right) => selectionOf(right).length - selectionOf(left).length);
const arena = new Map(masks.map(mask => {
  const selected = selectionOf(mask);
  const parents = menu.flatMap((_, bit) => mask & (1 << bit) ? [mask ^ (1 << bit)] : []);
  return [mask, {selected, aSeeds: new Uint8Array(pairs), parents}];
}));

function* additions(count, first = 0, soFar = []) {
  if (!count) {
    yield soFar;
    return;
  }
  for (let index = first; index <= candidates.length - count; index++) {
    const next = candidates[index];
    if (compatible(soFar, next)) yield* additions(count - 1, index + 1, [...soFar, next]);
  }
}
const key = layout => layout.reduce((result, wall) => result * 128 + wall.index, 0);
const levels = Array.from({length: bStock}, (_, spent) => {
  const layouts = [...additions(spent)];
  return {
    layouts,
    index: new Map(layouts.map((layout, index) => [key(layout), index])),
    packed: new Map(masks.map(mask => [mask, new Uint8Array(layouts.length * bytesPerRow)])),
  };
});
const root = encode(...positions, turn);
const started = performance.now();
const stages = [];
let rootResult;
for (let spent = bStock; spent >= 0; spent--) {
  const layer = levels[spent];
  const parentLayer = levels[spent - 1];
  let index = 0;
  let analyzed = 0;
  for (const defenderPlacement of layer?.layouts ?? additions(spent)) {
    const parentOffsets = parentLayer ? defenderPlacement.map((_, i) => {
      const parent = defenderPlacement.filter((_, j) => j !== i);
      const id = parentLayer.index.get(key(parent));
      assert(id !== undefined);
      return id * bytesPerRow;
    }) : [];
    for (const config of arena.values()) config.aSeeds.fill(0);
    for (const mask of masks) {
      const config = arena.get(mask);
      if (!config.selected.every(wall => compatible(defenderPlacement, wall))) continue;
      const packed = layer?.packed.get(mask);
      const startIndex = index * bytesPerRow;
      for (let pair = 0; pair < pairs; pair++) {
        fullExits[2 * pair] = config.aSeeds[pair];
        fullExits[2 * pair + 1] = packed?.[startIndex + (pair >> 3)] & (1 << (pair & 7)) ? 4 : 0;
      }
      const {valid, outcome} = evaluate(gridOf([...base, ...defenderPlacement, ...config.selected]), fullExits);
      analyzed++;
      for (const previous of config.parents) {
        const seeds = arena.get(previous).aSeeds;
        for (let pair = 0; pair < pairs; pair++) {
          if (outcome[2 * pair + 1] === 1) seeds[pair] = 1;
        }
      }
      if (parentLayer) {
        const parentPacked = parentLayer.packed.get(mask);
        for (let pair = 0; pair < pairs; pair++) {
          if (!valid[2 * pair] || outcome[2 * pair] === 1) continue;
          const byte = pair >> 3;
          const flag = 1 << (pair & 7);
          for (const offset of parentOffsets) parentPacked[offset + byte] |= flag;
        }
      }
      if (!spent && !mask) {
        assert(valid[root]);
        const counts = {A: 0, other: 0};
        for (let p = 0; p < positionCount; p++) {
          if (valid[p]) counts[outcome[p] === 1 ? 'A' : 'other']++;
        }
        rootResult = {winner: outcome[root] === 1 ? 'A' : null, counts};
      }
    }
    index++;
    if (index % 20000 === 0) console.log(JSON.stringify({spent, index, analyzed}));
  }
  stages.push({spent, layouts: index, analyzed});
  console.log(JSON.stringify(stages.at(-1)));
}
assert(rootResult);
const result = {history: input.history, root: [...positions.map(square), 'AB'[turn]], actual,
  testedStocks: [aStock, bStock], menu: menuLabels, ...rootResult, stages, elapsedMs: Math.round(performance.now() - started)};
writeFileSync(outputFile, JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify(result));
