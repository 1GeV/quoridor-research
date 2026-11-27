import assert from 'node:assert/strict';
import {compatible, gridOf, pawnChildren, walls, winA, winB} from './02-small-studies.mjs';
import {finishingCuts} from './frontier-finish-cuts.mjs';

const cell = sq => (+sq[1] - 1) * 9 + sq.charCodeAt(0) - 97;
const byLabel = new Map(walls.map(w => [w.label, w]));
const hasFinish = (grid, a, b, winner) => {
  let finish = false;
  pawnChildren(grid, a, b, winner, child => { if (child === [winA, winB][winner]) finish = true; });
  return finish;
};
let tested = 0, witnesses = 0, omitted = 0, disruptions = 0;
function verifyLayout(layout, pairs) {
  const grid = gridOf(layout);
  const options = walls.filter(w => compatible(layout, w));
  const children = options.map(w => [w.index, gridOf([...layout, w])]);
  for (const [a, b, winner] of pairs) {
    const cuts = finishingCuts(grid, winner === 0 ? a : b, winner === 0 ? b : a,
      winner === 0 ? 8 : 0, options);
    assert.equal(cuts !== null, hasFinish(grid, a, b, winner));
    tested++;
    if (!cuts) continue;
    witnesses++;
    assert(cuts.size <= 4);
    for (const [i, child] of children) if (!cuts.has(i)) {
      assert(hasFinish(child, a, b, winner),
        JSON.stringify({a, b, winner, wall: walls[i].label, placed: layout.map(w => w.label)}));
      omitted++;
    } else if (!hasFinish(child, a, b, winner)) disruptions++;
  }
}

// Ordinary, straight jump, and forced diagonal through e8, plus a mirror.
verifyLayout([], [['e8','c4',0],['e7','e8',0],['c6','e2',1]]
  .map(([a,b,winner]) => [cell(a),cell(b),winner]));
verifyLayout([byLabel.get('Hc8'), byLabel.get('Ve7')], [[cell('d8'),cell('e8'),0]]);
verifyLayout([byLabel.get('Hc1'), byLabel.get('Ve1')], [[cell('e2'),cell('d2'),1]]);
let seed = 201;
const rnd = n => {
  seed = (Math.imul(1664525,seed) + 1013904223) >>> 0;
  return Math.floor(n * seed / 2 ** 32);
};
for (let i = 0; i < 52; i++) {
  const layout = [];
  for (let j = 0; j < i % 21; j++) {
    const options = walls.filter(w => compatible(layout, w));
    layout.push(options[rnd(options.length)]);
  }
  const pairs = [];
  for (let j = 0; j < 72; j++) {
    const winner = j % 2;
    const own = 9 * (winner === 0 ? 6 + rnd(2) : 1 + rnd(2)) + rnd(9);
    const other = winner === 0 ? 9 + rnd(72) : rnd(72);
    if (own !== other) pairs.push(winner === 0 ? [own,other,winner] : [other,own,winner]);
  }
  verifyLayout(layout, pairs);
}
assert(disruptions > 0);
console.log(JSON.stringify({tested, witnesses, omitted, disruptions}));
