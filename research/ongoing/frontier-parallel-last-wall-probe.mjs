import {readFileSync, writeFileSync} from 'node:fs';
import {makeParallelLastWall} from './frontier-parallel-last-wall.mjs';
import {walls} from './02-small-studies.mjs';

const read = s => JSON.parse(readFileSync(new URL(s, import.meta.url), 'utf8').replace(/^\uFEFF/, ''));
const entries = read('frontier-race-experiment.json').results;
const byLabel = new Map(walls.map(w => [w.label, w]));
const index = sq => (+sq[1] - 1) * 9 + sq.charCodeAt(0) - 97;
const cases = [], attempts = [];
const stockOptions = [1, 0];

for (const entry of entries) {
  if (entry.initial.some(n => n !== 10) || entry.name.includes('mirrored') ||
      entry.name.includes('draw')) continue;
  const [a, b] = entry.position.slice(0, 2).map(index);
  const turn = 'AB'.indexOf(entry.position[2]);
  const layout = entry.history.filter(s => byLabel.has(s)).map(s => byLabel.get(s));
  for (let attacker = 0; attacker < 2; attacker++) {
    const solver = makeParallelLastWall(layout, attacker, {nodeLimit: 12000});
    let rank = null, capped = false, through = 0;
    for (let ply = attacker === turn ? 1 : 2; ply <= 20; ply += 2) {
      const positive = solver.force(a, b, turn, ply);
      if (positive === null) { capped = true; break; }
      if (positive) { rank = ply; break; }
      through = ply;
    }
    const used = entry.initial.map((n, p) => n - entry.reserves[p]);
    const initial = used.map((n, p) => n + Number(p !== attacker));
    const name = entry.name + ' with pawn-only ' + 'AB'[attacker] + ' and one defender wall';
    if (rank !== null && initial.every(n => n <= 10)) {
      cases.push({name, initial, history: entry.history, expected: 'AB'[attacker], rank});
    }
    attempts.push({name, rank, boundedThrough: through, capped, nodes: solver.nodes(), layouts: solver.layoutCount});
  }
}
const dest = process.argv[2];
if (dest) writeFileSync(dest, JSON.stringify(cases, null, 2) + '\n', {flag: 'wx'});
console.log(JSON.stringify(attempts, null, 2));
