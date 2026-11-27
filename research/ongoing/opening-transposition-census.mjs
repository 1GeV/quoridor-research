import assert from 'node:assert/strict';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const root = process.argv[2];
if (!root) throw new Error('Pass the directory containing the web rules.js.');
const { State, N_MOVES } = await import(pathToFileURL(join(resolve(root), 'rules.js')).href);

const maxPly = 3;
const counts = Array.from({ length: maxPly + 1 }, () => ({
  histories: 0, exact: new Map(), mirrorFixed: 0,
}));

function mirrorPawn(square) {
  return square - square % 9 + (8 - square % 9);
}

function mirrorWall(code) {
  const column = (code - 1) % 8;
  return code - column + (7 - column);
}

function positionKey(state, walls, mirrored) {
  const [first, second] = mirrored ? state.pos.map(mirrorPawn) : state.pos;
  const wallCodes = mirrored ? walls.map(mirrorWall) : walls.slice();
  wallCodes.sort((a, b) => a - b);
  let key = ((((first * 81 + second) * 11 + state.walls[0]) * 11
    + state.walls[1]) * 2 + state.turn);
  // This bounded census can encode at most three 1–128 wall codes.
  for (let i = 0; i < maxPly; i++) key = key * 129 + (wallCodes[i] ?? 0);
  return key;
}

function visit(state, walls) {
  const tally = counts[state.ply];
  tally.histories++;
  const key = positionKey(state, walls, false);
  if (!tally.exact.has(key)) {
    const mirror = positionKey(state, walls, true);
    tally.exact.set(key, mirror);
    if (key === mirror) tally.mirrorFixed++;
  }
  if (state.ply === maxPly || state.terminal) return;
  for (const action of state.legal()) {
    const nextWalls = action < N_MOVES ? walls : [...walls, action - N_MOVES + 1];
    visit(state.doAction(action), nextWalls);
  }
}

visit(State.new(), []);
const opening = counts.map(({ histories, exact, mirrorFixed }, ply) => {
  for (const [key, mirror] of exact) assert.equal(exact.get(mirror), key);
  return {
    ply, histories, exactPositions: exact.size, mirrorFixed,
    positionsUpToLeftRightReflection: (exact.size + mirrorFixed) / 2,
  };
});
console.log(JSON.stringify({ maxPly, opening }, null, 2));
