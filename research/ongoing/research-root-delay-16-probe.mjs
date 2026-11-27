import {readFileSync, writeFileSync} from 'node:fs';
import {tryAttack} from './research-root-delay-14-exact.mjs';

const capPerStock = 3000;
const selected = [1, 2, 3, 4, 5, 6];
const summarize = [];
const output = new URL('./research-root-delay-16-policy-probe.json', import.meta.url);
const single = tryAttack([], true, 16, 2);
if (single.answer) summarize.push({stock: 0, walls: [], attackerFirst: true, ...single});
for (const stock of selected) {
  if (summarize.length) break;
  const suffix = stock === 6 ? '-corridor' : '';
  const source = new URL('./research-root-delay-15-k' + stock + suffix + '.json', import.meta.url);
  const rows = JSON.parse(readFileSync(source, 'utf8')).candidates;
  const visited = new Set();
  let seed = (20261127 + stock) >>> 0;
  let examined = 0;
  while (visited.size < Math.min(capPerStock, rows.length)) {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const at = seed % rows.length;
    if (visited.has(at)) continue;
    visited.add(at);
    for (const attackerFirst of [true, false]) {
      const result = tryAttack(rows[at], attackerFirst, 16, 2);
      examined += result.expanded;
      if (result.answer) summarize.push({stock, walls: rows[at], attackerFirst, ...result});
    }
    if (summarize.length) break;
  }
  console.log(stock, visited.size, examined, summarize.length);
}
writeFileSync(output, JSON.stringify(summarize, null, 2) + '\n');
