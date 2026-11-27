import { writeFileSync } from 'node:fs';
import { walls, compatible, gridOf, solve, root } from './02-small-studies.mjs';

const responses = [];
const mixed = [];
const openingW = [];
for (const w of walls) {
  const mirrored = walls.find(v => v.horizontal === w.horizontal && v.col === 7 - w.col && v.row === 7 - w.row);
  if (!mirrored || !compatible([w], mirrored)) throw Error('Unexpected half-turn wall incompatibility.');
  const answer = solve(gridOf([w, mirrored]));
  if (!answer.valid[root]) throw Error('Unexpected invalid mirror wall.');
  responses.push({ first: w.label, second: mirrored.label, sign: answer.outcome[root], rank: answer.rank[root] });
  if (answer.outcome[root] !== 2) mixed.push(w.label);
  if (w.horizontal && (w.col === 3 || w.col === 4)) openingW.push([w.label, answer.outcome[root], answer.rank[root]]);
}
const report = { mirrorResponses: responses, notWinningForB: mixed, centralHorizontal: openingW };
writeFileSync(new URL('./07-mirrored-first-walls.json', import.meta.url), JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ notWinningForB: mixed, centralHorizontal: openingW }, null, 2));

