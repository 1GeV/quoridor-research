import { readFileSync, writeFileSync } from 'node:fs';
import { walls, solve, gridOf, encode, positionCount, square } from './02-small-studies.mjs';

const witness = JSON.parse(readFileSync(new URL('./13-draw-certificate.json', import.meta.url), 'utf8'));
const rootWalls = witness.walls.map(label => walls.find(w => w.label === label));
const csv = ids => ids.map(w => w.label);
const state = encode(3 * 9 + 4, 9 + 3, 0);
const seedBase = 756555931;
let seed = seedBase;
const attemptCount = 24;
const cap = 640;
const seen = new Map();
let evaluations = 0;

function next(n) {
  seed ^= seed << 13;
  seed ^= seed >>> 17;
  seed ^= seed << 5;
  return (seed >>> 0) % n;
}

function info(layout) {
  const key = layout.map(w => w.index).sort((a, b) => a - b).join(',');
  if (seen.has(key)) return seen.get(key);
  if (evaluations >= cap) return null;
  evaluations++;
  const { valid, outcome } = solve(gridOf(layout));
  const drawn = [];
  for (let s = 0; s < positionCount; s++) {
    if (valid[s] && outcome[s] === 0) drawn.push(s);
  }
  const info = { atOriginal: drawn.includes(state), drawn };
  seen.set(key, info);
  return info;
}

function minimize(requireOriginal) {
  let best = rootWalls;
  for (let attempt = 0; attempt < attemptCount && evaluations < cap; attempt++) {
    let current = rootWalls;
    let candidates = rootWalls.slice();
    for (let i = candidates.length - 1; i >= 1; i--) {
      const j = next(i + 1);
      [candidates[i], candidates[j]] = [candidates[j], candidates[i]];
    }
    let changed = false;
    do {
      changed = false;
      for (const w of candidates) {
        if (!current.includes(w)) continue;
        const reduced = current.filter(v => v !== w);
        const result = info(reduced);
        if (result && (requireOriginal ? result.atOriginal : result.drawn.length > 0)) {
          current = reduced;
          changed = true;
        }
      }
    } while (changed);
    if (current.length < best.length) best = current;
  }
  const data = info(best);
  return { walls: csv(best), draws: data.drawn.map(s =>
    [square(Math.floor(s / 162)), square(Math.floor(s / 2) % 81), (s & 1) ? 'B' : 'A']) };
}

const report = { scope: 'Diagnostic with zero wall reserves even after removing fixed walls',
  cap, seedBase, atOriginal: minimize(true), atAnyState: minimize(false) };
report.evaluations = evaluations;
writeFileSync(new URL('./15-draw-core.json', import.meta.url), JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify(report));

