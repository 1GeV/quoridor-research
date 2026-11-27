// A bounded reachability check for a cooperative relaxation of Quoridor.
// The snapshot never loses edges. Both players may stay; if adjacent to
// the other pawn they may land on any other open neighbour of that pawn.
// A real wall turn is a stay, and a real jump (including a diagonal enabled
// by a later wall) uses two edges of the snapshot. Thus false is a sound
// reachability cutoff; true or null is not a claim about the real game.
export function makeRelaxedRace(positionCount, nodeCap = 2048) {
  const epochAt = new Uint32Array(positionCount);
  const failed = new Uint8Array(positionCount);
  const passed = new Uint8Array(positionCount);
  const separation = new Uint8Array(81 * 81);
  for (let a = 0; a < 81; a++) {
    for (let b = 0; b < 81; b++) {
      separation[81 * a + b] = Math.abs(Math.floor(a / 9) - Math.floor(b / 9))
        + Math.abs(a % 9 - b % 9);
    }
  }
  let epoch = 0;
  const stats = {queries: 0, cuts: 0, capped: 0, expanded: 0};

  function reaches(grid, routes, a, b, turn, winner, horizon) {
    epoch = (epoch + 1) >>> 0;
    if (epoch === 0) {
      epochAt.fill(0);
      epoch = 1;
    }
    stats.queries++;
    const distance = routes[winner];
    const rivalDistance = routes[winner ^ 1];
    let nodes = 0;

    function walk(a, b, turn, ply) {
      const owned = turn === winner;
      // The target can only finish on its own turn.
      if ((ply % 2 === 1) !== owned) ply--;
      if (ply <= 0) return false;

      const pair = 81 * a + b;
      const own = turn === 0 ? a : b;
      const other = turn === 0 ? b : a;
      const turns = Math.floor((ply + Number(owned)) / 2);
      const noJumpPly = Math.min(ply, separation[pair] - 1);
      const ordinary = Math.floor((noJumpPly + Number(owned)) / 2);
      const d = distance[winner === 0 ? a : b];
      if (d < 0 || 2 * turns - ordinary < d) return false;
      const key = 2 * pair + turn;
      if (epochAt[key] === epoch) {
        if (failed[key] >= ply) return false;
        if (passed[key] <= ply) return true;
      } else {
        epochAt[key] = epoch;
        failed[key] = 0;
        passed[key] = 255;
      }
      if (nodes >= nodeCap) return null;
      nodes++;

      const destinations = [own];
      for (let dir = 0; dir < 4; dir++) {
        const adjacent = grid[4 * own + dir];
        if (adjacent < 0) continue;
        if (adjacent !== other) {
          destinations.push(adjacent);
          continue;
        }
        for (let jump = 0; jump < 4; jump++) {
          const dest = grid[4 * other + jump];
          if (dest >= 0 && dest !== own) destinations.push(dest);
        }
      }
      const priority = owned ? dest => distance[dest] : dest => separation[81 * dest + other];
      destinations.sort((x, y) => priority(x) - priority(y));
      for (const dest of destinations) {
        if (owned && distance[dest] === 0) {
          passed[key] = Math.min(passed[key], ply);
          return true;
        }
        // Every real success trace avoids the rival goal until the target wins.
        if (!owned && rivalDistance[dest] === 0) continue;
        const result = turn === 0
          ? walk(dest, b, 1, ply - 1)
          : walk(a, dest, 0, ply - 1);
        if (result === null) return null;
        if (result) {
          passed[key] = Math.min(passed[key], ply);
          return true;
        }
      }
      failed[key] = Math.max(failed[key], ply);
      return false;
    }

    const result = walk(a, b, turn, horizon);
    stats.expanded += nodes;
    if (result === false) stats.cuts++;
    if (result === null) stats.capped++;
    return result;
  }

  return {reaches, stats: () => ({...stats})};
}
