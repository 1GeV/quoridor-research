import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import {walls, compatible, gridOf, solve, pathMask, encode, square,
  pawnChildren, positionCount, forEachPosition} from './02-small-studies.mjs';

const wallByName = new Map(walls.map(wall => [wall.label, wall]));
const cell = label => 9 * (Number(label[1]) - 1) + label.charCodeAt(0) - 97;
const json = filename => JSON.parse(readFileSync(new URL(filename, import.meta.url), 'utf8')
  .replace(/^\uFEFF/, ''));
const winnerName = outcome => ['draw', 'A', 'B'][outcome];

function replay(history) {
  let a = cell('e1'), b = cell('e9'), turn = 0;
  const stock = [10, 10], layout = [];
  for (const action of history) {
    const wall = wallByName.get(action);
    if (wall) {
      assert(stock[turn] > 0 && compatible(layout, wall), action);
      layout.push(wall);
      const newGrid = gridOf(layout);
      assert(pathMask(newGrid, 8)[a] && pathMask(newGrid, 0)[b], action);
      stock[turn]--;
    } else {
      const target = cell(action);
      const next = turn ? encode(a, target, 0) : encode(target, b, 1);
      let legal = false;
      pawnChildren(gridOf(layout), a, b, turn, destination => { legal ||= destination === next; });
      assert(legal, action);
      if (turn) b = target;
      else a = target;
    }
    turn ^= 1;
  }
  return {a, b, turn, stock, layout, index: encode(a, b, turn)};
}

function runCase({name, history}, wallOwner) {
  const root = replay(history);
  const grid = gridOf(root.layout);
  const positions = [];
  forEachPosition(grid, (a, b, turn, index) => positions.push({a, b, turn, index}));
  const exitStates = positions.filter(position => position.turn === wallOwner);
  const known = new Uint8Array(positionCount);
  const unknown = new Uint8Array(positionCount);
  const exits = walls.filter(wall => compatible(root.layout, wall)).map(wall => {
    const after = gridOf([...root.layout, wall]);
    const aRoute = pathMask(after, 8);
    const bRoute = pathMask(after, 0);
    const legal = exitStates.filter(({a, b}) => aRoute[a] && bRoute[b]);
    for (const {index} of legal) unknown[index]++;
    return {wall, after, legal};
  }).sort((x, y) => y.legal.length - x.legal.length || x.wall.index - y.wall.index);

  const reports = [];
  const knownOnce = new Uint8Array(positionCount);
  const cannotWin = new Uint8Array(positionCount);
  const exact = solve(grid);
  const numberOfExits = exits.reduce((count, exit) => count + exit.legal.length, 0);
  for (let solved = 0; solved <= exits.length; solved++) {
    if (solved > 0) {
      const {after, legal} = exits[solved - 1];
      const child = solve(after);
      for (const {a, b, index} of legal) {
        const destination = encode(a, b, wallOwner ^ 1);
        assert(child.valid[destination]);
        known[index] |= child.outcome[destination] || 4;
        unknown[index]--;
      }
    }
    if (![0, 1, 4, 8, 16, 32, 48, 64, exits.length].includes(solved)) continue;
    const aFavoredExits = known.map((mask, i) => mask | (unknown[i] ? 1 : 0));
    const bFavoredExits = known.map((mask, i) => mask | (unknown[i] ? 2 : 0));
    const forA = solve(grid, aFavoredExits);
    const forB = solve(grid, bFavoredExits);
    const result = {A: 0, B: 0, draw: 0, unresolved: 0};
    for (const {index} of positions) {
      const aWin = forB.outcome[index] === 1;
      const bWin = forA.outcome[index] === 2;
      assert(!aWin || forA.outcome[index] === 1);
      assert(!bWin || forB.outcome[index] === 2);
      const aExcluded = forA.outcome[index] !== 1;
      const bExcluded = forB.outcome[index] !== 2;
      const classified = aWin || bWin || (aExcluded && bExcluded);
      assert(!knownOnce[index] || classified);
      assert(!(cannotWin[index] & 1) || aExcluded);
      assert(!(cannotWin[index] & 2) || bExcluded);
      cannotWin[index] = Number(aExcluded) | (Number(bExcluded) << 1);
      knownOnce[index] = Number(classified);
      if (aWin) result.A++;
      else if (bWin) result.B++;
      else if (classified) result.draw++;
      else result.unresolved++;
    }
    reports.push({solvedLayouts: solved, ...result, rootAImpact: winnerName(forA.outcome[root.index]),
      rootBImpact: winnerName(forB.outcome[root.index])});
    if (solved === exits.length) assert(result.unresolved === 0);
  }
  return {case: name, root: [square(root.a), square(root.b), 'AB'[root.turn]],
    history, fullStocks: root.stock, modeledStocks: wallOwner ? [0, 1] : [1, 0],
    validPositions: positions.length, compatibleWalls: exits.length, numberOfExits,
    zeroWallRoot: winnerName(exact.outcome[root.index]), reports};
}

const first = json('./frontier-vb7-c6-contact-policy.json').history;
const second = json('./frontier-vb7-c4-completed-arrivals.json').history;
const cases = [
  {name: 'c6-reference', history: first},
  {name: 'c4-d4-contact', history: [...second, 'e4', 'c5', 'd4', 'c4']},
  {name: 'c4-f4-completed-fixture', history: [...second, 'Ha1', 'c5', 'Hf6', 'c4']},
  {name: 'c6-double-cut-exit', history: [...first, 'Vb5', 'Vc4', 'Hc5']},
  {name: 'standard-open-board', history: []},
];
const results = cases.flatMap(test => [runCase(test, 0), runCase(test, 1)]);
writeFileSync(new URL('./slice-one-wall-bounds.json', import.meta.url), JSON.stringify(results, null, 2) + '\n');
for (const result of results) {
  const complete = result.reports.at(-1);
  const determined = result.reports.find(row => row.rootAImpact === row.rootBImpact);
  console.log(result.case, result.modeledStocks.join('/'),
    complete.rootAImpact, determined.solvedLayouts + '/' + complete.solvedLayouts,
    'root settled');
}
