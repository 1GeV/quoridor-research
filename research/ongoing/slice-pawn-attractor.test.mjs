import assert from 'node:assert/strict';
import {performance} from 'node:perf_hooks';
import {compatible, gridOf, pawnChildren, positionCount, solve, walls, winA, winB}
  from './02-small-studies.mjs';
import {makePawnAttractor} from './slice-pawn-attractor.mjs';

const fast = makePawnAttractor();
const aOnly = makePawnAttractor(true);
const ranked = makePawnAttractor(false, true);
const byName = new Map(walls.map(wall => [wall.label, wall]));
const layouts = [
  [],
  ['Ha1', 'Vc1', 'Hb2', 'Hd2', 'Hf2', 'Hh2', 'Va3', 'Vb5', 'Vc5', 'Va6', 'Vb7', 'Vc7',
    'Va8', 'Hb8', 'Hd8', 'Hf8', 'Hh8'].map(name => byName.get(name)),
];
let random = 123456789;
const sample = max => {
  random = (Math.imul(random, 1664525) + 1013904223) >>> 0;
  return Math.floor(random / 0x100000000 * max);
};
for (let i = 0; i < 200; i++) {
  const layout = [];
  const target = i % 21;
  while (layout.length < target) {
    const options = walls.filter(wall => compatible(layout, wall));
    if (!options.length) break;
    layout.push(options[sample(options.length)]);
  }
  layouts.push(layout);
}

let oldMs = 0;
let newMs = 0;
for (const layout of layouts) {
  const graph = gridOf(layout);
  const exits = new Uint8Array(positionCount);
  for (let s = 0; s < exits.length; s++) exits[s] = sample(6) === 0 ? sample(8) : 0;
  for (const source of [undefined, exits]) {
    const start = performance.now();
    const reference = solve(graph, source);
    const intermediate = performance.now();
    const candidate = fast(graph, source);
    const end = performance.now();
    assert.deepEqual(candidate.valid, reference.valid, 'Validity: ' + layout.map(wall => wall.label));
    assert.deepEqual(candidate.outcome, reference.outcome.subarray(0, positionCount),
      'Outcomes: ' + layout.map(wall => wall.label));
    const aAttractor = aOnly(graph, source);
    assert.deepEqual(aAttractor.valid, reference.valid);
    for (let state = 0; state < positionCount; state++) {
      if ((aAttractor.outcome[state] === 1) !== (reference.outcome[state] === 1)) {
        assert.fail('A attractor mismatch at ' + state + ' on ' + layout.map(wall => wall.label));
      }
    }
    const rankedCandidate = ranked(graph, source);
    assert.deepEqual(rankedCandidate.rank, reference.rank.subarray(0, positionCount));
    assert.deepEqual(rankedCandidate.outcome, candidate.outcome);
    if (source === undefined) {
      for (let state = 0; state < positionCount; state++) {
        const side = state % 2;
        if (!rankedCandidate.valid[state] || rankedCandidate.outcome[state] !== side + 1) continue;
        const choice = rankedCandidate.winningMove[state];
        const terminal = side ? winB : winA;
        let matched = false;
        pawnChildren(graph, Math.floor(state / 162), Math.floor(state / 2) % 81, side, child => {
          if (child !== choice) return;
          matched = child === terminal || rankedCandidate.rank[child] < rankedCandidate.rank[state];
        });
        assert(matched, 'Unusable winning pawn choice at ' + state);
      }
    }
    oldMs += intermediate - start;
    newMs += end - intermediate;
  }
}
console.log(JSON.stringify({layouts: layouts.length, comparisons: 2 * layouts.length, oldMs, newMs}));
