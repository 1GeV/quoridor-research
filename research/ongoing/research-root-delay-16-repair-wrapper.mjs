// Adapt the exact opening engine to the verified bounded shuttling policy.
import {chooseOuterRepair} from './parallel-root16-outer-policy.mjs';
import {tryAttack} from './research-root-delay-14-exact.mjs';

function maySwitch(a, b, layer, guard, turn, attackerWalls) {
  if (!guard) return false;
  return Boolean(chooseOuterRepair(a, {
    b,
    guard,
    g: {key: layer.key, placed: layer.layout, grid: layer.grid,
      dist: layer.distance, bGoal: layer.bRoute},
  }, turn, attackerWalls));
}

export function tryAttackWithRepair(labels, first, trace = null) {
  const canonical = tryAttack(labels, first, 16, 2, trace);
  if (!canonical.answer) return {canonical, repaired: null};
  return {canonical, repaired: tryAttack(labels, first, 16, 2, trace, 0, maySwitch)};
}
