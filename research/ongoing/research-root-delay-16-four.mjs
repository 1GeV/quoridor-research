// Enumerate exactly four attacker walls and relax their pawn paths at the first
// crossing of each rank gap. Replay every surviving layout in both move orders.
import assert from 'node:assert/strict';
import {renameSync, writeFileSync} from 'node:fs';
import {compatible, walls} from './02-small-studies.mjs';
import {guaranteedMask} from './research-root-delay-14.mjs';
import {tryAttack} from './research-root-delay-14-exact.mjs';
import {stopsStraightCrossing} from './research-root-timed-stops.mjs';

const rankSpan = 0b111111111;
const budget = 4;
const timed = process.argv.includes('--timed-stops');
const probe = process.argv.includes('--count-only');
const interior = process.argv.includes('--interior');
const forbiddenFiles = interior ? 0b100000001 : 0;
const liveFiles = rankSpan & ~forbiddenFiles;
const anchorRange = process.argv.find(arg => arg.startsWith('--first='));
const [start, end] = anchorRange ? anchorRange.slice('--first='.length).split(':').map(Number) : [0, 125];
assert(Number.isInteger(start) && Number.isInteger(end) && 0 <= start && start < end && end <= 125);
const stats = {
  firstWallRange: [start, end], timed, countOnly: probe, interior, compatible: 0,
  horizontalOnly: 0, insufficientTouchedGaps: 0, stripRejected: 0,
  timedRejected: 0, replayed: 0, visits: 0, witness: null,
};
const indices = [];
const conflicts = walls.map(wall => Uint8Array.from(walls, other => Number(!compatible([wall], other))));
const gapTouches = walls.map(wall => {
  let mask = 0;
  for (let gap = 2; gap <= 8; gap++) {
    if (wall.horizontal ? wall.row + 1 === gap : Math.abs(wall.row + 1 - gap) <= 1) {
      mask |= 1 << (gap - 2);
    }
  }
  return mask;
});
const gapCounts = Uint8Array.from({length: 128}, (_, mask) => mask.toString(2).replaceAll('0', '').length);
const masks = new Uint16Array(7);
let from = new Uint16Array(budget + 1);
let to = new Uint16Array(budget + 1);

function permits(maskAtGap) {
  for (let spent = 0; spent <= budget; spent++) {
    // The gap 1 rung is left entirely unrestricted.
    from[spent] = (((1 << (2 * spent + 1)) - 1) << (4 - spent)) & liveFiles;
  }
  for (let gap = 2; gap <= 8; gap++) {
    const stopped = maskAtGap(gap);
    for (let spent = 0; spent <= budget; spent++) {
      let reachable = from[spent] & ~stopped;
      for (let lateral = 1; lateral <= spent; lateral++) {
        const earlier = from[spent - lateral];
        reachable |= (earlier << lateral) | (earlier >>> lateral);
      }
      to[spent] = reachable & liveFiles;
    }
    if (!to[budget]) return false;
    [from, to] = [to, from];
  }
  return true;
}

// Untouched strips require a lateral move, including the guard strip.
for (let gap = 2; gap <= 8; gap++) assert.equal(guaranteedMask([], gap), rankSpan);

function inspect(touched, vertical) {
  stats.compatible++;
  if (!vertical) {
    stats.horizontalOnly++;
    return;
  }
  if (7 - gapCounts[touched] > budget) {
    stats.insufficientTouchedGaps++;
    return;
  }
  for (let gap = 2; gap <= 8; gap++) {
    masks[gap - 2] = touched & (1 << (gap - 2)) ? guaranteedMask(indices, gap) : rankSpan;
  }
  if (!permits(gap => masks[gap - 2])) {
    stats.stripRejected++;
    return;
  }
  const layout = indices.map(index => walls[index]);
  if (timed && !permits(gap => {
    let blocked = masks[gap - 2];
    for (let file = 0; file < 9; file++) {
      if (!(blocked & (1 << file)) && stopsStraightCrossing(layout, gap, file)) {
        blocked |= 1 << file;
      }
    }
    return blocked;
  })) {
    stats.timedRejected++;
    return;
  }
  stats.replayed++;
  if (probe) return;
  const labels = layout.map(wall => wall.label);
  for (const attackerFirst of [true, false]) {
    const result = tryAttack(labels, attackerFirst, 16, 2, null, forbiddenFiles);
    stats.visits += result.expanded;
    if (result.answer) {
      stats.witness = {attackerFirst, labels, reply: result.answer};
      break;
    }
  }
}

function scan(next, touched, vertical) {
  const slots = 4 - indices.length;
  if (!slots) {
    inspect(touched, vertical);
    return;
  }
  for (let index = next; index <= walls.length - slots && !stats.witness; index++) {
    if (indices.some(earlier => conflicts[index][earlier])) continue;
    indices.push(index);
    scan(index + 1, touched | gapTouches[index], vertical || !walls[index].horizontal);
    indices.pop();
  }
}

const started = Date.now();
for (let index = start; index < end && !stats.witness; index++) {
  indices.push(index);
  scan(index + 1, gapTouches[index], !walls[index].horizontal);
  indices.pop();
  if ((index + 1) % 8 === 0) console.log(JSON.stringify({lastAnchor: index, ...stats}));
}
const output = new URL('./research-root-delay-16-four-' + start + '-' + end
  + (timed ? '-timed' : '') + (interior ? '-interior' : '')
  + (probe ? '-count' : '') + '.json', import.meta.url);
const temporary = new URL(output.href + '.tmp');
stats.elapsedSeconds = (Date.now() - started) / 1000;
writeFileSync(temporary, JSON.stringify(stats, null, 2) + '\n');
renameSync(temporary, output);
console.log(JSON.stringify(stats));
