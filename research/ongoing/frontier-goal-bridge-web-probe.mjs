import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {performance} from 'node:perf_hooks';
import {State, A_H, A_V} from '../../vendor/rules.js';
import {protectedPawnRoute} from './frontier-goal-bridge.mjs';
import {walls} from './02-small-studies.mjs';

// The website numbers rows from Red's finish. The research board numbers
// rows from A's start, so reflect rows at the boundary.
const flipSquare = index => (8 - Math.floor(index / 9)) * 9 + index % 9;
function siteAction(label) {
  if (label.length === 2) return (9 - Number(label[1])) * 9 + label.charCodeAt(0) - 97;
  return (label[0] === 'H' ? A_H : A_V) + (8 - Number(label[2])) * 8 + label.charCodeAt(1) - 97;
}

function placed(state) {
  const result = [];
  for (let offset = 0; offset < 64; offset++) {
    const researchRow = 7 - (offset >> 3);
    const first = researchRow * 16 + (offset & 7) * 2;
    if (state.hw[offset]) result.push(walls[first]);
    if (state.vw[offset]) result.push(walls[first + 1]);
  }
  return result;
}

function bridgeProbe(state) {
  if (state.terminal || state.dist(state.turn) > 6) return null;
  const mover = state.turn;
  const positions = state.pos.map(flipSquare);
  const path = protectedPawnRoute(placed(state), positions, mover, mover);
  if (path) return {action: flipSquare(path[1]), depth: 2 * (path.length - 2) + 1, path};
  const wallActions = state.wallsLegal();
  for (const action of wallActions) {
    const child = state.doAction(action);
    const next = protectedPawnRoute(placed(child), positions, child.turn, mover);
    if (next) return {action, depth: 2 * (next.length - 1) + 1, path: next};
  }
  return null;
}

const source = JSON.parse(readFileSync(new URL('./frontier-vb7-c4-fourth-wall-ancestors-solve.json', import.meta.url)));
const prefix = source.results.find(result => result.name === 'trap ancestor minus 6').history;
const histories = [prefix, [...prefix.slice(0, 49), 'Hh1', ...prefix.slice(50)],
  [...prefix.slice(0, 49), 'Va8', ...prefix.slice(50)]];
const fixtures = new Map();
let checkedReplies = 0;

function replayFinish(board, winner, path, step = 0, seen = new Set()) {
  const key = [board.turn, ...board.pos, ...board.walls, board.hw.join(''), board.vw.join(''), step].join('/');
  if (seen.has(key)) return;
  seen.add(key);
  if (board.turn !== winner) {
    for (const action of board.legal()) {
      const next = board.doAction(action);
      assert(!next.terminal);
      checkedReplies++;
      replayFinish(next, winner, path, step, seen);
    }
    return;
  }
  const target = flipSquare(path[step + 1]);
  assert(board.moves().includes(target));
  const next = board.doAction(target);
  if (step + 2 === path.length) assert.equal(next.winner, winner);
  else {
    assert(!next.terminal);
    replayFinish(next, winner, path, step + 1, seen);
  }
}

for (const [id, history] of histories.entries()) {
  let state = State.new();
  for (const label of history) {
    const action = siteAction(label);
    assert(state.legal().includes(action), 'Illegal fixture action ' + label);
    state = state.doAction(action);
    fixtures.set(state.ply + ':' + state.hw.join('') + state.vw.join(''), state);
  }
  if (id < 2) {
    const expected = siteAction('Ha5');
    assert(state.legal().includes(expected));
    const witness = bridgeProbe(state);
    assert.equal(witness?.depth, 7);
    assert(state.legal().includes(witness.action));
    replayFinish(state.doAction(witness.action), state.turn, witness.path);
    const afterHa5 = state.doAction(expected);
    const route = protectedPawnRoute(placed(afterHa5), state.pos.map(flipSquare), afterHa5.turn, state.turn);
    assert(route?.length === 4);
    replayFinish(afterHa5, state.turn, route);
  } else assert(!state.legal().includes(siteAction('Ha5')));
}
const matches = [];
const times = [];
for (let pass = 0; pass < 5; pass++) {
  for (const state of fixtures.values()) {
    const started = performance.now();
    const answer = bridgeProbe(state);
    times.push(performance.now() - started);
    if (answer) {
      assert(state.legal().includes(answer.action));
      if (!pass) matches.push({halfTurn: state.ply, depth: answer.depth});
    }
  }
}
times.sort((a, b) => a - b);
console.log(JSON.stringify({
  fixtures: fixtures.size,
  matchingGames: matches.length,
  p95Ms: times[Math.floor(times.length * 0.95)],
  maxMs: times.at(-1),
  checkedReplies,
  matches,
}));
