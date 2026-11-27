import assert from 'node:assert/strict';
import {compatible, gridOf, pawnChildren, positionCount, walls, winA} from './02-small-studies.mjs';
import {makeRelaxedRace} from './frontier-relaxed-race.mjs';

const goal = (cell, player) => Math.floor(cell / 9) === (player ? 0 : 8);
const neighbours = (grid, cell) => Array.from(grid.subarray(4 * cell, 4 * cell + 4)).filter(x => x >= 0);
const goals = (grid, player) => {
  const distance = new Int8Array(81).fill(-1);
  let layer = Array.from({length: 81}, (_, i) => i).filter(i => goal(i, player));
  for (let depth = 0; layer.length; depth++) {
    for (const cell of layer) distance[cell] = depth;
    layer = [...new Set(layer.flatMap(cell => neighbours(grid, cell)))].filter(cell => distance[cell] < 0);
  }
  return distance;
};

// Explicit breadth search: no distance bound, depth memo or parity shortcut.
function reference(grid, [a, b], turn, winner, horizon) {
  const adjacency = Array.from({length: 81}, (_, i) => neighbours(grid, i));
  let layer = new Set([81 * a + b]);
  for (let time = 0; time < horizon; time++, turn ^= 1) {
    const next = new Set();
    for (const key of layer) {
      const pair = [Math.floor(key / 81), key % 81];
      const start = pair[turn], occupied = pair[turn ^ 1];
      const steps = new Set([start, ...adjacency[start].filter(x => x !== occupied)]);
      if (adjacency[start].includes(occupied)) {
        for (const jump of adjacency[occupied]) if (jump !== start) steps.add(jump);
      }
      for (const dest of steps) {
        if (goal(dest, turn)) {
          if (turn === winner) return true;
          continue;
        }
        next.add(turn ? 81 * pair[0] + dest : 81 * dest + pair[1]);
      }
    }
    layer = next;
  }
  return false;
}

const race = makeRelaxedRace(positionCount, 100000);
let rng = 20261126;
function pick(count) {
  rng = (Math.imul(1664525, rng) + 1013904223) >>> 0;
  return Math.floor(rng * count / 2 ** 32);
}

let queries = 0, reachable = 0;
for (let trial = 0; trial < 28; trial++) {
  const placed = [];
  for (let stock = trial % 21; stock > 0; stock--) {
    const options = walls.filter(wall => compatible(placed, wall));
    placed.push(options[pick(options.length)]);
  }
  const grid = gridOf(placed);
  const routes = [goals(grid, 0), goals(grid, 1)];
  for (let i = 0; i < 24; i++) {
    const a = pick(72), b = 9 + pick(72);
    if (a === b) continue;
    const turn = pick(2), winner = pick(2), horizon = pick(15);
    const expected = reference(grid, [a, b], turn, winner, horizon);
    assert.equal(race.reaches(grid, routes, a, b, turn, winner, horizon), expected,
      JSON.stringify([placed.map(w => w.label), a, b, turn, winner, horizon]));
    queries++;
    reachable += Number(expected);
  }
}

const byLabel = label => walls.find(wall => wall.label === label);
const before = gridOf([byLabel('Hc8')]);
const after = gridOf([byLabel('Hc8'), byLabel('Ve7')]);
const a = 7 * 9 + 3, b = 7 * 9 + 4; // d8 and e8
let instantFinish = false;
pawnChildren(before, a, b, 0, child => { instantFinish ||= child === winA; });
assert.equal(instantFinish, false, 'Before the deletion straight jump priority prevents the goal');
pawnChildren(after, a, b, 0, child => { instantFinish ||= child === winA; });
assert.equal(instantFinish, true, 'The new wall enables a diagonal jump to e9');
const routes = [goals(before, 0), goals(before, 1)];
assert.equal(race.reaches(before, routes, a, b, 0, 0, 1), true,
  'The pre-wall relaxation must include the newly legal diagonal');
const capped = makeRelaxedRace(positionCount, 0);
assert.equal(capped.reaches(before, routes, a, b, 0, 0, 1), null,
  'Exhausting the auxiliary budget must not reject a candidate');

console.log(JSON.stringify({referenceQueries: queries, referenceReachable: reachable,
  referenceUnreachable: queries - reachable, wallEnabledDiagonal: 'pass', auxiliaryCap: 'pass'}));
