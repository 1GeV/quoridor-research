import { writeFileSync } from 'node:fs';
import { walls, compatible, gridOf, solve, pathMask, square,
  startA, startB, root, pawnChildren, positionCount } from './02-small-studies.mjs';

let seed = 215082;
function nextWall() {
  seed ^= seed << 13;
  seed ^= seed >>> 17;
  seed ^= seed << 5;
  return walls[seed & 127];
}

function sample() {
  const sequence = [];
  for (let tries = 0; sequence.length < 20 && tries < 1024; tries++) {
    const wall = nextWall();
    if (!compatible(sequence, wall)) continue;
    const trial = gridOf([...sequence, wall]);
    if (!pathMask(trial, 8)[startA] || !pathMask(trial, 0)[startB]) continue;
    sequence.push(wall);
  }
  if (sequence.length !== 20) throw Error('Cannot construct sample.');
  return sequence;
}

function summarize(sequence) {
  const grid = gridOf(sequence);
  const solved = solve(grid);
  let draws = 0;
  let maxRank = 0;
  for (let s = 0; s < positionCount; s++) {
    if (!solved.valid[s]) continue;
    maxRank = Math.max(maxRank, solved.rank[s]);
    if (solved.outcome[s] === 0) draws++;
  }
  const pending = [root];
  const seen = new Uint8Array(positionCount);
  seen[root] = 1;
  const predecessor = new Int16Array(positionCount).fill(-1);
  let reachableDraw;
  for (let i = 0; i < pending.length && draws; i++) {
    const s = pending[i];
    const turn = s & 1;
    const a = Math.floor(s / 162);
    const b = Math.floor(s / 2) % 81;
    if (!solved.outcome[s]) {
      const toState = id => ({ a: square(Math.floor(id / 162)),
        b: square(Math.floor(id / 2) % 81), next: (id & 1) ? 'B' : 'A' });
      const trace = [toState(s)];
      for (let before = predecessor[s]; before >= 0; before = predecessor[before]) {
        trace.push(toState(before));
      }
      reachableDraw = trace.reverse();
      break;
    }
    pawnChildren(grid, a, b, turn, child => {
      if (child < positionCount && !seen[child]) {
        seen[child] = 1;
        predecessor[child] = s;
        pending.push(child);
      }
    });
  }
  return { draws, maxRank, reachableDraw: reachableDraw ?? null,
    root: { sign: solved.outcome[root], rank: solved.rank[root] } };
}

const sampleLimit = 160;
const configurations = new Set();
let totalDraws = 0;
let largestRank = 0;
let evidence = null;
for (let i = 0; i < sampleLimit; i++) {
  const sequence = sample();
  const labels = sequence.map(w => w.label);
  configurations.add([...labels].sort().join(','));
  const result = summarize(sequence);
  totalDraws += result.draws;
  largestRank = Math.max(largestRank, result.maxRank);
  if (result.reachableDraw !== null) {
    evidence = { i, labels, ...result };
    break;
  }
}
const summary = { sampleLimit, distinctExamined: configurations.size, totalDraws, largestRank, evidence };
writeFileSync(new URL('./04-pawn-draw-sample.json', import.meta.url), JSON.stringify(summary, null, 2) + '\n');
console.log(JSON.stringify(summary, null, 2));

