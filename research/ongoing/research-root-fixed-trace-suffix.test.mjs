import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {tryAttack} from './research-root-delay-14-exact.mjs';

const source = new URL('./research-root-delay-16-four-edge-counterexample-check.json', import.meta.url);
const {witnesses} = JSON.parse(readFileSync(source, 'utf8'));
const labels = move => move.length === 2;
const cell = move => (Number(move[1]) - 1) * 9 + move.charCodeAt(0) - 97;
let cases = 0;
let positive = 0;
let originalVisits = 0;
let suffixVisits = 0;

for (const witness of witnesses) {
  const moves = witness.attack.filter(labels);
  const trace = ['e1', ...moves].map(cell);
  const walls = witness.attack.filter(move => /^[HV]/.test(move));
  const layouts = [
    [walls, true], [walls.slice(1), false], [walls.slice(0, -1), false],
    [[...walls, trace.at(-1) % 9 === 0 ? 'Ha8' : 'Hh8'], false],
  ];
  for (const [layout, wins] of layouts) {
    const args = [layout, witness.attacker_first, 16, 2, trace, 0, null];
    const original = tryAttack(...args, false);
    const optimized = tryAttack(...args, true);
    assert.equal(Boolean(original.answer), wins);
    assert.deepEqual(optimized.answer, original.answer);
    assert(optimized.expanded <= original.expanded);
    cases++;
    positive += Number(wins);
    originalVisits += original.expanded;
    suffixVisits += optimized.expanded;
  }
}
assert(positive >= 4);
console.log(JSON.stringify({cases, positive, originalVisits, suffixVisits}));
