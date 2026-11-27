import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {makeParallelLastWall} from './frontier-parallel-last-wall.mjs';
import {walls} from './02-small-studies.mjs';

const index = sq => (+sq[1] - 1) * 9 + sq.charCodeAt(0) - 97;
const byLabel = new Map(walls.map(wall => [wall.label, wall]));
const cases = JSON.parse(readFileSync(new URL('frontier-parallel-last-wall-fixtures.json', import.meta.url),
  'utf8').replace(/^\uFEFF/, ''));
let tests = 0, lanes = 0, rejectedWallLanes = 0, maxNodes = 0, forceWins = 0;
for (const {name, pawn, attacker, placed, legal, routeIllegal, queries} of cases) {
  const [a, b] = pawn.map(index);
  const solver = makeParallelLastWall(placed.map(label => byLabel.get(label)), attacker,
    {nodeLimit: 20000});
  assert.deepEqual(solver.legalLastWalls(a,b).sort(), legal, name);
  assert.equal(solver.layoutCount, legal.length + routeIllegal, name);
  const legalSet = new Set(legal);
  for (const {turn, ply, force, wins} of queries) {
    const label = JSON.stringify({name, attacker, turn, ply});
    assert.equal(solver.force(a, b, turn, ply), force, label);
    const post = solver.postWallWins(a, b, turn, ply);
    assert.notEqual(post, null, label);
    assert.deepEqual(post.sort(), wins, label);
    if (name === 'Wall-enabled A goal' && turn === 0 && attacker === 0 && ply === 1) {
      assert(wins.includes('Ve7'), 'A wall can make the goal diagonal legal');
    }
    if (name === 'Wall-enabled B goal' && turn === 1 && attacker === 1 && ply === 1) {
      assert(wins.includes('Ve1'), 'The mirrored diagonal must also be allowed');
    }
    tests++;
    lanes += legalSet.size;
    rejectedWallLanes += routeIllegal;
    forceWins += Number(force);
  }
  maxNodes = Math.max(maxNodes, solver.nodes());
}
const capped = makeParallelLastWall([], 0, {nodeLimit: 0});
assert.equal(capped.force(index('e1'), index('e9'), 0, 1), null);
assert.equal(capped.postWallWins(index('e1'), index('e9'), 1, 1), null);
console.log(JSON.stringify({attackerCases: cases.length, boardCases: cases.length / 2, tests,
  forceWins, comparedLegalLaneValues: lanes, rejectedIllegalLaneValues: rejectedWallLanes,
  maxNodes, budgetSemantics: 'pass'}));
