import assert from 'node:assert/strict';
import {byLabel} from './frontier-adaptive-wall-envelope-attacker.mjs';
import {pessimisticBoard, robustWallRule} from './frontier-robust-hidden-wall.mjs';

const H = labels => labels.map(label => byLabel.get(label));

// Hd1 is harmless to Hb1, but Ha1 overlaps Hb1. A wall must be legal for
// every possible hidden history, not merely one favorable representative.
{
  const possible = H(['Ha1', 'Hd1']);
  const state = pessimisticBoard([], possible);
  assert.equal(robustWallRule(state.grid, state.possible, byLabel.get('Hb1'), 4, 40), null);
}

// A distant wall remains route-preserving in the pessimistic union graph.
{
  const possible = H(['Ha1', 'Hd1']);
  const state = pessimisticBoard([], possible);
  assert.ok(robustWallRule(state.grid, state.possible, byLabel.get('Hh8'), 40, 4));
}

console.log('robust hidden-wall legality checks passed: conflict-universal rejection; route-safe acceptance');
