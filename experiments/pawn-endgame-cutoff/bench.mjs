import { State } from "./rules.js";
import { provePawnOnlyWin } from "./proof-only.js";

// Record legal, distinct layouts reached by seeded play with more than one
// wall on the mover's side and an exhausted opponent. The policy used to
// obtain these fixtures is intentionally biased toward using walls.
let seed = 0x37101f4;
function check(condition, message) {
  if (!condition) throw new Error(message);
}

function random() {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
  return seed / 0x100000000;
}
const pick = xs => xs[Math.floor(random() * xs.length)];
function fixtureSet() {
  const fixtures = [];
  for (let game = 0; game < 48; game++) {
    let state = State.new();
    const wallUser = game % 2;
    for (let turn = 0; turn < 80 && !state.terminal; turn++) {
      if (state.walls[state.turn] >= 2 && !state.walls[1 - state.turn]) {
        fixtures.push(state);
        break;
      }
      const moves = state.moves();
      const walls = state.wallsLegal();
      const playWall = walls.length && random() < (state.turn === wallUser ? 0.91 : 0.28);
      state = state.doAction(pick(playWall ? walls : moves));
    }
  }
  return fixtures;
}

function checkPolicy(entry, pickMove) {
  const attacker = entry.turn;
  const initial = pickMove(entry);
  if (!initial) return null;
  const pending = [[entry, initial.distance]];
  const visited = new Set();
  for (const [state, remaining] of pending) {
    if (state.terminal) {
      check(state.winner === attacker, "The opponent reached their goal");
      continue;
    }
    check(remaining > 0, "The policy exceeded its claimed bound");
    const key = [state.turn, ...state.pos, remaining].join(",");
    if (visited.has(key)) continue;
    visited.add(key);
    const legal = state.moves();
    let actions = legal;
    if (state.turn === attacker) {
      const policy = pickMove(state);
      check(policy && legal.includes(policy.action), "The policy selected an illegal move");
      check(policy.distance <= remaining, "The rank did not decrease");
      actions = [policy.action];
    } else {
      check(state.walls[state.turn] === 0, "A defender wall reply was not checked");
    }
    check(actions.length, "The live position has no legal move");
    for (const action of actions) pending.push([state.doAction(action), remaining - 1]);
  }
  return visited.size;
}

export function runBench(environment) {
  seed = 0x37101f4;
  check(provePawnOnlyWin(State.new()) === null, "Unexpected opening proof");
  const fixtures = fixtureSet();
  const runs = [];
  for (const state of fixtures) {
    const started = performance.now();
    const next = provePawnOnlyWin(state);
    runs.push({ ms: performance.now() - started, proof: next });
  }
  let replayed = 0;
  let counter = 0;
  for (let i = 0; i < fixtures.length; i++) {
    if (!runs[i].proof) continue;
    replayed++;
    counter += checkPolicy(fixtures[i], provePawnOnlyWin);
  }
  check(replayed > 0, "No winning policies were exercised");
  const times = runs.map(r => r.ms).sort((a, b) => a - b);
  const quantile = q => times[Math.ceil(q * times.length) - 1];
  return {
    environment,
    positions: fixtures.length,
    winningPolicies: replayed,
    policyStatesReplayed: counter,
    p50Ms: quantile(0.5),
    p95Ms: quantile(0.95),
    maximumMs: times.at(-1),
  };
}
