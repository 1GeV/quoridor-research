import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {compatible, encode, gridOf, pathMask, pawnChildren, positionCount, square, walls, winA, winB}
  from './02-small-studies.mjs';
import {protectedPawnRoute} from './frontier-goal-bridge.mjs';

const source = JSON.parse(readFileSync(new URL('./frontier-vb7-c4-fourth-wall-ancestors-solve.json', import.meta.url)));
const history = source.results.find(result => result.name === 'trap ancestor minus 6').history;
const byName = new Map(walls.map(wall => [wall.label, wall]));
const cell = label => (Number(label[1]) - 1) * 9 + label.charCodeAt(0) - 97;
const near = history.flatMap(action => byName.has(action) ? [byName.get(action)] : []);
const repair = byName.get('Ha5');
const afterRepair = [...near, repair];
const pawnSites = [cell('b7'), cell('b5')];
const routesAfterRepair = protectedPawnRoute(afterRepair, pawnSites, 1, 0);
assert.deepEqual(routesAfterRepair?.map(square), ['b7', 'b8', 'a8', 'a9']);
assert.equal(protectedPawnRoute(near, pawnSites, 0, 0), null);
assert.equal(protectedPawnRoute(
  afterRepair.map(wall => wall.label === 'Ha1' ? byName.get('Va8') : wall), pawnSites, 1, 0), null);
const rotateCell = position => 80 - position;
const rotateWalls = applied => applied.map(wall =>
  walls[(7 - wall.row) * 16 + (7 - wall.col) * 2 + Number(!wall.horizontal)]);
assert.deepEqual(protectedPawnRoute(rotateWalls(afterRepair),
  pawnSites.map(rotateCell).reverse(), 0, 1), routesAfterRepair.map(rotateCell));

function verifyAlongRoute(placed, startA, startB, player, reserves, route) {
  let checked = 0;
  const memo = new Set();
  function verify(layout, a, b, turn, reserve, routeIndex) {
    const key = [a, b, turn, reserve, routeIndex, ...layout.map(wall => wall.index)].join(',');
    if (memo.has(key)) return;
    memo.add(key);
    const board = gridOf(layout);
    const children = new Set();
    pawnChildren(board, a, b, turn, child => children.add(child));
    if (turn !== player) {
      assert(!children.has(turn === 0 ? winA : winB));
      for (const child of children) {
        assert(child < positionCount);
        checked++;
        verify(layout, Math.floor(child / 162), Math.floor(child / 2) % 81, player, reserve, routeIndex);
      }
      if (reserve) for (const wall of walls) {
        if (!compatible(layout, wall)) continue;
        const next = [...layout, wall].sort((left, right) => left.index - right.index);
        const boardAfter = gridOf(next);
        if (!pathMask(boardAfter, 8)[a] || !pathMask(boardAfter, 0)[b]) continue;
        checked++;
        verify(next, a, b, player, reserve - 1, routeIndex);
      }
      return;
    }
    const destination = route[routeIndex + 1];
    const last = routeIndex + 2 === route.length;
    if (last) assert(children.has(player === 0 ? winA : winB));
    else {
      const updated = player === 0 ? [destination, b] : [a, destination];
      assert(children.has(encode(...updated, player ^ 1)));
      verify(layout, ...updated, player ^ 1, reserve, routeIndex + 1);
    }
    checked++;
  }
  verify(placed, startA, startB, 1 - player, reserves, 0);
  return {positions: memo.size, checked};
}

const result = verifyAlongRoute(afterRepair.sort((left, right) => left.index - right.index),
  ...pawnSites, 0, 2, routesAfterRepair);
console.log(JSON.stringify(result));
