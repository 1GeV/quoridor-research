import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {compatible, walls} from './02-small-studies.mjs';
import {tryAttack} from './research-root-delay-14-exact.mjs';

const stock = Number(process.argv[2] ?? 2);
assert(Number.isInteger(stock) && stock >= 0 && stock <= 3);
const stats = {stock, compatibleSets: 0, examinedMoveOrders: 0, searchVisits: 0, witness: null};

function scan(picked, start) {
  if (picked.length < stock) {
    const remaining = stock - picked.length;
    for (let index = start; index <= walls.length - remaining; index++) {
      const wall = walls[index];
      if (!compatible(picked, wall)) continue;
      if (scan([...picked, wall], index + 1)) return true;
    }
    return false;
  }
  stats.compatibleSets++;
  const labels = picked.map(wall => wall.label);
  for (const attackerFirst of [true, false]) {
    const search = tryAttack(labels, attackerFirst, 16, 2);
    stats.examinedMoveOrders++;
    stats.searchVisits += search.expanded;
    if (search.answer) {
      stats.witness = {attackerFirst, walls: labels, moves: search.answer};
      return true;
    }
  }
  return false;
}

scan([], 0);
writeFileSync(new URL('./research-root-delay-16-small-stock-' + stock + '.json', import.meta.url),
  JSON.stringify(stats, null, 2) + '\n');
console.log(JSON.stringify(stats));
