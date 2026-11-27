// Search for a bounded obstruction to protecting two adjoining e-file gaps.
import { walls, compatible } from './02-small-studies.mjs';

const at = label => walls.find(wall => wall.label === label);
const neutral = walls.filter(wall => !wall.horizontal || (wall.col !== 3 && wall.col !== 4));
const targets = ['Hd1', 'He1', 'Hd2', 'He2'].map(at).map(attack => ({
  attack,
  guards: neutral.filter(wall => !compatible([wall], attack)),
}));
const conflicts = walls.map(wall => walls.map(other => !compatible([wall], other)));
const allowed = (wall, layout) => layout.every(other => !conflicts[wall.index][other.index]);

function obstruction(layout) {
  for (const {attack, guards} of targets) {
    if (allowed(attack, layout) && guards.every(wall => !allowed(wall, layout))) {
      return attack.label;
    }
  }
  return null;
}

function findSecond(layout) {
  for (const wall of neutral) {
    if (!allowed(wall, layout)) continue;
    const attack = obstruction([...layout, wall]);
    if (attack) return { wall: wall.label, attack };
  }
  return null;
}

let best = [];
for (const firstA of neutral) {
  const cover = [];
  const escapes = [];
  for (const firstB of neutral) {
    if (!allowed(firstB, [firstA])) continue;
    const layout = [firstA, firstB];
    const blocked = obstruction(layout);
    const response = blocked ? { wall: null, attack: blocked } : findSecond(layout);
    if (response) cover.push({ firstB: firstB.label, ...response });
    else escapes.push(firstB.label);
  }
  if (best.length === 0 || escapes.length < best[0].escapes.length) best = [];
  if (best.length === 0 || escapes.length === best[0].escapes.length) {
    best.push({ firstA: firstA.label, escapes, cover });
  }
}
console.log(JSON.stringify({ targets: targets.map(({attack, guards}) =>
  [attack.label, guards.map(wall => wall.label)]), best }, null, 2));
