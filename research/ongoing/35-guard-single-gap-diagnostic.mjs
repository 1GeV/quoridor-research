// Determine whether two paired replies suffice to protect e1–e2.

import { walls, compatible, gridOf, pathMask, square } from './02-small-studies.mjs';

const at = label => walls.find(w => w.label === label);
function sweep(gap, neutralOnly) {
const attacks = ['Hd', 'He'].map(prefix => at(prefix + gap));
const replyMoves = ['Vd', 'Hc', 'Ve', 'Hf'].map(prefix => at(prefix + gap));
const neutral = walls.filter(w => !w.horizontal || (w.col !== 3 && w.col !== 4));
const safePool = neutralOnly ? neutral : walls.filter(w => !attacks.includes(w));
const legalMask = layout => pathMask(gridOf(layout), 8);
const protects = (layout, attack) => !compatible(layout, attack);
const allProtected = layout => attacks.every(attack => protects(layout, attack));

function afterFirstReply(layout) {
  let checkedSecondLayouts = 0;
  for (const secondA of safePool) {
    if (!compatible(layout, secondA)) continue;
    const replyTo = [...layout, secondA];
    if (allProtected(replyTo)) continue;
    const before = legalMask(replyTo);
    const choices = replyMoves.filter(w =>
      compatible(replyTo, w) && allProtected([...replyTo, w]));
    const after = choices.map(w => legalMask([...replyTo, w]));
    checkedSecondLayouts++;
    for (let pawn = 0; pawn < 72; pawn++) {
      if (before[pawn] && !after.some(mask => mask[pawn])) {
        return { secondA: secondA.label, pawn: square(pawn) };
      }
    }
  }
  return { checkedSecondLayouts };
}

const fails = [];
const policy = [];
let secondLayouts = 0;
for (const firstA of safePool) {
  const layout = [firstA];
  const before = legalMask(layout);
  const choices = [];
  for (const firstB of replyMoves) {
    if (!compatible(layout, firstB)) continue;
    const installed = [...layout, firstB];
    const result = afterFirstReply(installed);
    if (!('pawn' in result)) {
      choices.push({ wall: firstB.label, mask: legalMask(installed) });
      secondLayouts += result.checkedSecondLayouts;
    }
  }
  for (let pawn = 0; pawn < 72; pawn++) {
    if (before[pawn] && !choices.some(({mask}) => mask[pawn])) {
      fails.push({ firstA: firstA.label, pawn: square(pawn) });
    }
  }
  const universal = choices.find(({mask}) =>
    Array.from({length: 72}, (_, pawn) => !before[pawn] || mask[pawn]).every(Boolean));
  policy.push({ firstA: firstA.label,
    chosenFirstReply: universal?.wall ?? null, viableFirstReplies: choices.map(choice => choice.wall) });
}
return { gap, neutralOnly, firstASlots: safePool.length, secondLayouts, fails, policy };
}

const results = [];
for (let gap = 1; gap <= 8; gap++) {
  for (const neutralOnly of [true, false]) results.push(sweep(gap, neutralOnly));
}
console.log(JSON.stringify(results, null, 2));
