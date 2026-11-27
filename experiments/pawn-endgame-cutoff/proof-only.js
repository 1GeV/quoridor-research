import { exactEndgame } from "./endgame.js";

export function provePawnOnlyWin(state) {
  if (state.terminal || state.walls[state.turn] < 2 || state.walls[1 - state.turn] !== 0) return null;
  const fixed = state.clone();
  fixed.walls[state.turn] = 0;
  const solution = exactEndgame(fixed);
  // The opponent cannot change the board. The attacker can follow the
  // fixed-board winning policy without spending the remaining walls.
  return solution?.outcome === 1 ? solution : null;
}
