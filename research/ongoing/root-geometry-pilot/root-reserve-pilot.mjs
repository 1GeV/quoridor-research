import assert from 'node:assert/strict';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const rules = process.argv[2];
if (!rules) throw new Error('Pass the path to the vendored rules.js.');
const { A_H, A_V, State, actionStr } = await import(pathToFileURL(resolve(rules)).href);

const root = State.new();
const rootWalls = root.wallsLegal();
assert.equal(rootWalls.length, 128);

function play(state, action) {
  assert((action < A_H ? state.moves() : state.wallsLegal()).includes(action));
  return state.doAction(action);
}

function mirrorWall(action) {
  const column = (action - A_H) % 8;
  return action + 7 - 2 * column;
}

function mirrorPairs(left, right) {
  const reflected = [mirrorWall(left), mirrorWall(right)].sort((a,b) => a-b);
  return left === reflected[0] && right === reflected[1] ? 1 : 0;
}

// Two wall orders are legal at the initial squares by monotonicity of
// compatibility and preservation of paths as walls are added.
let legalPairs = 0;
let mirrorFixedPairs = 0;
for (const first of rootWalls) {
  const firstState = root.doAction(first);
  for (const second of firstState.wallsLegal()) {
    if (second <= first) continue;
    legalPairs++;
    mirrorFixedPairs += mirrorPairs(first, second);

    // Bounce on an edge that stays open under both walls. Check two actual
    // four-ply histories, one with each player placing both walls.
    const both = firstState.doAction(second);
    for (const wallPlayer of [0, 1]) {
      const walker = 1 - wallPlayer;
      const bounce = both.moves(walker)[0];
      assert.notEqual(bounce, undefined);
      const history = wallPlayer === 0
        ? [first, bounce, second, root.pos[walker]]
        : [bounce, first, root.pos[walker], second];
      const end = history.reduce(play, root);
      assert.deepEqual(end.pos, root.pos);
      assert.deepEqual(end.walls, wallPlayer === 0 ? [8, 10] : [10, 8]);
      assert.deepEqual(end.hw, both.hw);
      assert.deepEqual(end.vw, both.vw);
    }
  }
}

// These walls leave the entire central vertical path open for both pawns.
const safe = rootWalls.filter(a => {
  const column = (a - A_H) % 8;
  return a >= A_V || (column !== 3 && column !== 4);
});
assert.equal(safe.length, 112);
const adjacency = safe.map((wall, i) => {
  const neighbors = new Set(root.doAction(wall).wallSlots());
  return safe.map((a, j) => j > i && neighbors.has(a));
});
let fourWallBoards = 0;
let mirrorFixedFour = 0;
for (let a = 0; a < safe.length; a++) {
  const afterA = adjacency[a];
  for (let b = a + 1; b < safe.length; b++) {
    if (!afterA[b]) continue;
    const afterB = adjacency[b];
    for (let c = b + 1; c < safe.length; c++) {
      if (!afterA[c] || !afterB[c]) continue;
      const afterC = adjacency[c];
      for (let d = c + 1; d < safe.length; d++) {
        if (!afterA[d] || !afterB[d] || !afterC[d]) continue;
        fourWallBoards++;
      }
    }
  }
}
const pairs = safe.filter(a => a < mirrorWall(a)).map(a => [a, mirrorWall(a)]);
const index = new Map(safe.map((a, i) => [a, i]));
for (let i = 0; i < pairs.length; i++) {
  for (let j = i + 1; j < pairs.length; j++) {
    const group = [...pairs[i], ...pairs[j]].map(a => index.get(a)).sort((a,b) => a-b);
    if (group.every((a, p) => group.slice(p + 1).every(b => adjacency[a][b]))) {
      mirrorFixedFour++;
    }
  }
}

const states = safe.map(wall => {
  const state = root.doAction(wall);
  assert.deepEqual([state.dist(0), state.dist(1)], [8, 8]);
  return { wall: actionStr(wall), pawnReplies: state.moves().sort((a,b) => a-b).map(actionStr),
    completeReplies: state.legal().sort((a,b) => a-b).join(',') };
});
const witness = [states[0], states.find(s => s.pawnReplies.join(',') !== states[0].pawnReplies.join(','))];
assert(witness[1]);
const duplicateOrbits = (legalPairs + mirrorFixedPairs) / 2;
const fourWallOrbits = (fourWallBoards + mirrorFixedFour) / 2;
console.log(JSON.stringify({
  legalPairs, mirrorFixedPairs, duplicateOrbits, fourWallBoards, mirrorFixedFour, fourWallOrbits,
  // Only these two-stock pairs qualify at depth four. Some may still need
  // both outcomes checked. Other geometry cohorts only enlarge the base.
  maximumDepthFourFractionSaved: duplicateOrbits / (fourWallOrbits + 2 * duplicateOrbits),
  equalShortestRouteBoards: states.length,
  distinctCompleteReplySets: new Set(states.map(s => s.completeReplies)).size,
  distinctPawnReplySets: new Set(states.map(s => s.pawnReplies.join(','))).size,
  witness: witness.map(({wall, pawnReplies}) => ({wall, pawnReplies})),
}, null, 2));
