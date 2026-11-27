import {readFileSync, writeFileSync} from 'node:fs';
import {compatible, encode, gridOf, pawnChildren, positionCount,
  solve, square, walls, winA, winB} from './02-small-studies.mjs';

import {makeRelaxedRace} from './frontier-relaxed-race.mjs';

import {finishingCuts} from './frontier-finish-cuts.mjs';

const namedWalls = new Map(walls.map(wall => [wall.label, wall]));
const cell = label => (Number(label[1]) - 1) * 9 + label.charCodeAt(0) - 97;
const mirrorWall = walls.map(({row, col, index}) => 16 * row + 2 * (7 - col) + (index & 1));
const mirrorCell = pos => pos + 8 - 2 * (pos % 9);
const goal = [winA, winB];
const terminal = ['A-wins', 'B-wins'];
const compare = (a, b) => a < b ? -1 : Number(a > b);

function goalDistances(grid, goalRow) {
  const distance = new Int8Array(81).fill(-1);
  const queue = [];
  for (let col = 0; col < 9; col++) {
    const pos = 9 * goalRow + col;
    distance[pos] = 0;
    queue.push(pos);
  }
  for (const pos of queue) {
    for (let dir = 0; dir < 4; dir++) {
      const next = grid[4 * pos + dir];
      if (next >= 0 && distance[next] < 0) {
        distance[next] = distance[pos] + 1;
        queue.push(next);
      }
    }
  }
  return distance;
}

function makeSearch(nodeLimit, layoutLimit, raceCutoff, finishCutoff, defenseFirst = false,
    stockDominance = false, routeOrder = false, endgameLift = false) {
  const stockStats = {queries: 0, alternatives: 0, dominated: 0};
  const endgameStats = {eligible: 0, tableQueries: 0, tables: 0, wins: 0, exactFailures: 0};
  const finishStats = {queries: 0, witnesses: 0, skippedOptions: 0};
  const race = raceCutoff ? makeRelaxedRace(positionCount) : null;
  const geometryCache = new Map();
  const memo = new Map();
  let visits = 0;
  const priorityDefense = new Set(
    ['Vc7', 'Vc8', 'Hb8', 'Ha7', 'Hb7', 'Hc7', 'Hc5', 'Hb5', 'Va7', 'Va8']
      .flatMap(label => {
        const {index} = namedWalls.get(label);
        return [index, mirrorWall[index]];
      })
  );

  function geometry(indices) {
    const key = indices.join(',');
    if (!geometryCache.has(key)) {
      if (geometryCache.size >= layoutLimit) throw new Error("layout budget");
      const placed = indices.map(i => walls[i]);
      const grid = gridOf(placed);
      geometryCache.set(key, {
        indices, grid,
        routes: [goalDistances(grid, 8), goalDistances(grid, 0)],
        options: null,
      });
    }
    return geometryCache.get(key);
  }

  function makeState(a, b, turn, reserves, indices) {
    const direct = encode(a, b, turn);
    const flipped = encode(mirrorCell(a), mirrorCell(b), turn);
    const reflected = indices.map(i => mirrorWall[i]).sort((x, y) => x - y);
    const mirror = flipped < direct ||
      (flipped === direct && compare(reflected.join(','), indices.join(',')) < 0);
    if (mirror) {
      a = mirrorCell(a);
      b = mirrorCell(b);
      indices = reflected;
    }
    // A canonical position owns its action labels. The independent checker
    // canonicalizes after every move, including moves in a proof.
    return {a, b, turn, reserves, layer: geometry(indices),
      key: stateKey(Math.min(direct, flipped), reserves, indices)};
  }

  function stateKey(encoded, reserves, indices) {
    return [encoded, ...reserves, ...indices].join(',');
  }

  function stockFailedDepth(state, contender, horizon) {
    stockStats.queries++;
    const encoded = encode(state.a, state.b, state.turn);
    const stock = [...state.reserves];
    const opponent = contender ^ 1;
    // With a fixed set of walls, the sum of the stocks is fixed across
    // reachable states. Failure in a stronger state implies failure here.
    for (let transfer = 1; transfer <= Math.min(10 - stock[contender], stock[opponent]); transfer++) {
      const improved = [...stock];
      improved[contender] += transfer;
      improved[opponent] -= transfer;
      stockStats.alternatives++;
      const prior = memo.get(contender + '/' + stateKey(encoded, improved, state.layer.indices));
      if (prior && prior.failedDepth >= horizon) {
        stockStats.dominated++;
        return prior.failedDepth;
      }
    }
    return 0;
  }

  function pawnMoves(state) {
    const {a, b, turn, reserves, layer} = state;
    const moves = [];
    pawnChildren(layer.grid, a, b, turn, dest => {
      if (dest >= positionCount) {
        moves.push({action: terminal[turn], next: dest, progress: 9});
      } else {
        const na = Math.floor(dest / 162);
        const nb = Math.floor(dest / 2) % 81;
        moves.push({action: square(turn ? nb : na),
          next: makeState(na, nb, turn ^ 1, reserves, layer.indices),
          progress: turn ? 8 - Math.floor(nb / 9) : Math.floor(na / 9)});
      }
    });
    return moves.sort((x, y) => y.progress - x.progress);
  }

  function* movesAfterPawns(state, only = null, skip = null, ordered = false) {
    const {a, b, turn, reserves, layer} = state;
    if (reserves[turn] === 0) return;
    layer.options ??= walls.filter(wall => compatible(layer.indices.map(i => walls[i]), wall));
    const stock = [...reserves];
    stock[turn]--;
    let options = layer.options;
    if (ordered) {
      const position = [a, b];
      const forwardEdges = new Int16Array(81).fill(-1);
      const enemy = turn ^ 1;
      let cursor = position[enemy];
      // A shortest route is used only to order wall moves.
      while (layer.routes[enemy][cursor] > 0) {
        let next = -1;
        for (let direction = 0; direction < 4; direction++) {
          const other = layer.grid[cursor * 4 + direction];
          if (other >= 0 && layer.routes[enemy][other] === layer.routes[enemy][cursor] - 1) {
            next = other;
            break;
          }
        }
        if (next < 0) break;
        forwardEdges[cursor] = next;
        cursor = next;
      }
      const cutsSuggestedRoute = wall => wall.cells.some(from => {
        const to = from + (wall.horizontal ? 9 : 1);
        return forwardEdges[from] === to || forwardEdges[to] === from;
      });
      options = [...options].sort((left, right) =>
        Number(cutsSuggestedRoute(right)) - Number(cutsSuggestedRoute(left)));
    }
    for (const {index, label} of options) {
      if ((only !== null && !only.has(index)) || skip?.has(index)) continue;
      const indices = [...layer.indices, index].sort((x, y) => x - y);
      const after = geometry(indices);
      if (after.routes[0][a] < 0 || after.routes[1][b] < 0) continue;
      yield {action: label, next: makeState(a, b, turn ^ 1, stock, indices)};
    }
  }

  function* allMoves(state) {
    yield* pawnMoves(state);
    yield* movesAfterPawns(state);
  }

  function replay(initial, history) {
    let a = cell('e1'), b = cell('e9'), turn = 0;
    const reserves = [...initial];
    let indices = [];
    for (const action of history) {
      const wall = namedWalls.get(action);
      const layer = geometry(indices);
      if (wall) {
        if (reserves[turn] <= 0 || !compatible(indices.map(i => walls[i]), wall)) {
          throw new Error('Illegal wall in prefix: ' + action);
        }
        const updated = [...indices, wall.index].sort((x, y) => x - y);
        const next = geometry(updated);
        if (next.routes[0][a] < 0 || next.routes[1][b] < 0) throw new Error('Blocked route in prefix');
        reserves[turn]--;
        indices = updated;
      } else {
        if (!/^[a-i][1-9]$/.test(action)) throw new Error('Unknown action: ' + action);
        const target = cell(action);
        const expected = turn ? encode(a, target, 0) : encode(target, b, 1);
        let legal = false;
        pawnChildren(layer.grid, a, b, turn, child => { if (child === expected) legal = true; });
        if (!legal) throw new Error('Illegal or terminal pawn move in prefix: ' + action);
        if (turn) b = target;
        else a = target;
      }
      turn ^= 1;
    }
    return {root: makeState(a, b, turn, reserves, indices),
      position: [square(a), square(b), 'AB'[turn]], reserves};
  }

  // Positive proof lengths strictly decrease along chosen and defended edges.
  // A negative result means the horizon was exhausted, or gives only a bound.
  function prove(state, winner, ply) {
    if (typeof state === 'number') return state === goal[winner];
    const turns = Math.floor((ply + Number(state.turn === winner)) / 2);
    const distance = state.layer.routes[winner][winner ? state.b : state.a];
    const separation = Math.abs(Math.floor(state.a / 9) - Math.floor(state.b / 9))
      + Math.abs(state.a % 9 - state.b % 9);
    // Each move before the first possible jump changes pawn separation by at most one.
    // A jump always traverses two edges, including a diagonal around the other pawn.
    const noJumpPly = Math.min(ply, separation - 1);
    const ordinaryTurns = Math.floor((noJumpPly + Number(state.turn === winner)) / 2);
    if (2 * turns - ordinaryTurns < distance) return false;
    const key = winner + '/' + state.key;
    const entry = memo.get(key) ?? {failedDepth: 0, rank: Infinity, action: null};
    if (entry.rank <= ply) return true;
    if (entry.failedDepth >= ply) return false;
    if (stockDominance) {
      const previousFailure = stockFailedDepth(state, winner, ply);
      if (previousFailure) {
        entry.failedDepth = previousFailure;
        memo.set(key, entry);
        return false;
      }
    }
    // Only spend time on the stronger bound if at least one jump is needed.
    if (race && turns < distance && race.reaches(state.layer.grid, state.layer.routes,
        state.a, state.b, state.turn, winner, ply) === false) {
      entry.failedDepth = Math.max(entry.failedDepth, ply);
      memo.set(key, entry);
      return false;
    }
    if (++visits > nodeLimit) throw new Error('node budget');
    memo.set(key, entry);
    const owned = state.turn === winner;
    const pawns = pawnMoves(state);
    if (routeOrder) {
      const distanceToGoal = move => {
        if (typeof move.next === 'number') return 0;
        const {a, b, layer} = move.next;
        return layer.routes[state.turn][state.turn ? b : a];
      };
      pawns.sort((left, right) => distanceToGoal(left) - distanceToGoal(right));
    }
    const finish = pawns.find(move => move.next === goal[state.turn]);
    if (finish) {
      if (!owned) {
        entry.failedDepth = Infinity;
        memo.set(key, entry);
        return false;
      }
      entry.rank = 1;
      entry.action = finish.action;
      entry.lifted = false;
      memo.set(key, entry);
      return true;
    }
    if (endgameLift && state.reserves[winner ^ 1] === 0 && ply >= 5) {
      endgameStats.eligible++;
      state.layer.endgameQueries = (state.layer.endgameQueries ?? 0) + 1;
      if (state.layer.table || state.layer.endgameQueries >= 32) {
        endgameStats.tableQueries++;
        const candidate = fixedRecord(state, winner);
        if (candidate && candidate.rank <= ply) {
          memo.set(key, {...entry, ...candidate, lifted: true});
          endgameStats.wins++;
          return true;
        }
        // A pawn-only failure is conclusive only when both sides are out of walls.
        if (state.reserves[winner] === 0) {
          entry.failedDepth = Math.max(entry.failedDepth, ply);
          endgameStats.exactFailures++;
          return false;
        }
      }
    }
    if (owned && ply < 3) {
      entry.failedDepth = Math.max(entry.failedDepth, ply);
      return false;
    }
    let rank = 1;
    const firstWalls = defenseFirst && !owned && ply > 2 ? priorityDefense : null;
    const paths = owned && 2 * (turns - 1) < distance ? [pawns]
      : firstWalls ? [movesAfterPawns(state, firstWalls), pawns, defendingOrAttackingWalls()]
      : [pawns, defendingOrAttackingWalls()];
    function* defendingOrAttackingWalls() {
      let cuts = null;
      // This generator runs only after all pawn replies have passed.
      if (finishCutoff && !owned && ply === 2 && state.reserves[state.turn] > 0) {
        const {a, b, layer} = state;
        layer.options ??= walls.filter(wall => compatible(layer.indices.map(i => walls[i]), wall));
        finishStats.queries++;
        cuts = finishingCuts(layer.grid, winner ? b : a, winner ? a : b, winner ? 0 : 8, layer.options);
        if (cuts !== null) {
          finishStats.witnesses++;
          finishStats.skippedOptions += layer.options.length - cuts.size;
          // Every skipped legal placement admits a terminal pawn move.
          if (cuts.size < layer.options.length) rank = Math.max(rank, 2);
        }
      }
      yield* movesAfterPawns(state, cuts, firstWalls, routeOrder && ply > 2);
    }
    for (const path of paths) {
      for (const move of path) {
        const wins = prove(move.next, winner, ply - 1);
        if (owned && wins) {
          const candidateRank = 1 + childRank(move.next, winner);
          if (candidateRank < entry.rank) {
            entry.rank = candidateRank;
            entry.action = move.action;
            entry.lifted = false;
          }
          return true;
        }
        if (!owned && !wins) {
          entry.failedDepth = Math.max(entry.failedDepth, ply);
          memo.set(key, entry);
          return false;
        }
        if (!owned) rank = Math.max(rank, 1 + childRank(move.next, winner));
      }
    }
    if (!owned) {
      if (rank < entry.rank) {
        entry.rank = rank;
        entry.lifted = false;
      }
    } else {
      entry.failedDepth = Math.max(entry.failedDepth, ply);
    }
    return !owned;
  }

  function childRank(state, winner) {
    return typeof state === 'number' ? 0 : memo.get(winner + '/' + state.key).rank;
  }

  function extract(root, winner, fixed = false) {
    const record = fixed ? state => fixedRecord(state, winner) : state => memo.get(winner + "/" + state.key);
    const rows = new Map(), queue = [root];
    for (const state of queue) {
      if (typeof state === 'number') {
        if (state !== goal[winner]) throw new Error('Wrong terminal');
        continue;
      }
      const entry = record(state);
      const owned = state.turn === winner;
      if (!Number.isFinite(entry?.rank)) throw new Error('Missing proven state');
      // A second parent can install a smaller tablebase witness for a state
      // already visited. Rebuild that row before emitting the certificate.
      if (rows.get(state.key)?.row[3] <= entry.rank) continue;
      const {a, b, turn, reserves, layer} = state;
      const row = [[square(a), square(b), 'AB'[turn]], reserves,
        layer.indices.map(i => walls[i].label), entry.rank, owned ? entry.action : null];
      let count = 0;
      const children = [];
      if (entry.lifted && reserves[winner ^ 1] !== 0) throw new Error('Invalid defender stock for lift');
      const expansion = entry.lifted ? pawnMoves(state) : allMoves(state);
      for (const {action, next} of expansion) {
        if (owned && action !== entry.action) continue;
        let nextRank = typeof next === "number" ? 0 : record(next)?.rank;
        if (entry.lifted && typeof next !== 'number' && !(nextRank < entry.rank)) {
          const proof = fixedRecord(next, winner);
          if (!proof || proof.rank >= entry.rank) throw Error('Invalid pawn-tablebase lift');
          memo.set(winner + '/' + next.key, {...proof, failedDepth: 0, lifted: true});
          nextRank = proof.rank;
        }
        if (!fixed && finishCutoff && !owned && entry.rank === 2 &&
            typeof next !== "number" && nextRank !== 1) {
          // Expand even the skipped placements in the explicit certificate.
          let instant = false;
          pawnChildren(next.layer.grid, next.a, next.b, winner,
            child => { if (child === goal[winner]) instant = true; });
          if (!instant) throw new Error('Missing terminal witness for a skipped wall reply');
          memo.set(winner + '/' + next.key, {rank: 1, action: terminal[winner], failedDepth: 0});
          nextRank = 1;
        }
        if (nextRank === undefined || nextRank >= entry.rank) throw new Error("Invalid proof rank");
        if (typeof next !== 'number') children.push(next.key);
        queue.push(next);
        count++;
        if (owned) break;
      }
      if (!count) throw new Error('Missing proof action');
      rows.set(state.key, {row, children});
    }
    // A replacement witness can leave the previous continuation unreachable.
    const reachable = new Set([root.key]);
    const certificate = [];
    for (const key of reachable) {
      const {row, children} = rows.get(key);
      certificate.push(row);
      for (const child of children) reachable.add(child);
    }
    return certificate;
  }

  function fixedCell(state) {
    const {a, b, turn, layer} = state;
    if (!layer.table) {
      layer.table = solve(layer.grid);
      endgameStats.tables++;
    }
    return {table: layer.table, index: encode(a, b, turn)};
  }

  function fixedOutcome(state) {
    if (typeof state !== 'number' && state.reserves.some(Boolean)) {
      throw Error('Expected both players to be out of walls');
    }
    if (typeof state === 'number') return state === winA ? 1 : 2;
    const {table, index} = fixedCell(state);
    return table.outcome[index];
  }

  function fixedRecord(state, winner) {
    const {table, index} = fixedCell(state);
    if (table.outcome[index] !== winner + 1) return null;
    const rank = table.rank[index];
    let action = null;
    if (state.turn === winner) {
      action = pawnMoves(state).find(({next}) => {
        if (typeof next === 'number') return next === goal[winner];
        const child = fixedCell(next);
        return child.table.outcome[child.index] === winner + 1 && child.table.rank[child.index] < rank;
      })?.action;
      if (!action) throw new Error('Missing tablebase move');
    }
    return {rank, action};
  }

  function extractSafety(root, defender) {
    const threat = 2 - defender;
    const seen = new Set(), rows = [], queue = [root];
    for (const state of queue) {
      if (typeof state === 'number') {
        if (state !== goal[defender]) throw new Error('Unsafe terminal');
        continue;
      }
      if (seen.has(state.key)) continue;
      seen.add(state.key);
      if (fixedOutcome(state) === threat) throw new Error('Unsafe position');
      const {a, b, turn, reserves, layer} = state;
      const legal = pawnMoves(state);
      const reply = turn === defender
        ? legal.find(move => fixedOutcome(move.next) === 0)
          ?? legal.find(move => fixedOutcome(move.next) !== threat)
        : null;
      if (turn === defender && !reply) throw new Error('Missing safety move');
      rows.push([[square(a), square(b), 'AB'[turn]], reserves,
        layer.indices.map(i => walls[i].label), reply?.action ?? null]);
      for (const move of reply ? [reply] : legal) queue.push(move.next);
    }
    return {defender: 'AB'[defender], rows};
  }

  return {replay, prove, extract, fixedOutcome, extractSafety, stats: () => ({
    visits: Math.min(visits, nodeLimit), layouts: geometryCache.size, memoEntries: memo.size,
    ...(race ? {race: race.stats()} : {}), ...(finishCutoff ? {finish: {...finishStats}} : {}),
    ...(stockDominance ? {stockDominance: {...stockStats}} : {}),
    ...(endgameLift ? {endgameLift: {...endgameStats}} : {})})};
}

const [inputFile, outputFile, rawPly = '9', rawLimit = '8000', rawLayouts = '25000', ...options] = process.argv.slice(2);
if (!inputFile || !outputFile || !/^\d+$/.test(rawPly) || !/^\d+$/.test(rawLimit) ||
    +rawPly < 1 || +rawPly > 40 || +rawLimit < 1 || !/^\d+$/.test(rawLayouts) || +rawLayouts < 1 ||
    options.some(option => !['race', 'finish', 'defense-first', 'stock-dominance', 'route-order', 'direct-horizon', 'endgame-lift'].includes(option))) {
  throw new Error('Usage: node frontier-solve.mjs INPUT.json OUTPUT.json [MAX_PLY=9] [NODES_PER_CASE_PER_SIDE=8000] [LAYOUTS=25000] [race] [finish] [defense-first] [stock-dominance] [route-order] [direct-horizon] [endgame-lift]');
}
const cases = JSON.parse(readFileSync(inputFile, 'utf8').replace(/^\uFEFF/, ''));
const results = [];
for (const {name, initial = [10, 10], history} of cases) {
  if (!name || !Array.isArray(history) || initial.length !== 2 ||
      initial.some(n => !Number.isInteger(n) || n < 0 || n > 10)) throw new Error('Invalid case');
  const attempts = {};
  let answer = null;
  let position, reserves;
  for (const winner of [history.length % 2, 1 - (history.length % 2)]) {
    const search = makeSearch(+rawLimit, +rawLayouts, options.includes('race'), options.includes('finish'),
      options.includes('defense-first'), options.includes('stock-dominance'), options.includes('route-order'), options.includes('endgame-lift'));
    const replay = search.replay(initial, history);
    ({position, reserves} = replay);
    if (reserves.every(n => n === 0)) {
      const fixed = search.fixedOutcome(replay.root);
      answer = fixed === 0
        ? {draw: true, safety: [0, 1].map(player => search.extractSafety(replay.root, player))}
        : {winner: "AB"[fixed - 1], rows: search.extract(replay.root, fixed - 1, true)};
      break;
    }
    let ruledOutThrough = 0;
    let capped = false;
    try {
      const parity = replay.root.turn === winner ? 1 : 0;
      const start = options.includes('direct-horizon')
        ? +rawPly - ((+rawPly - parity) & 1) : (parity || 2);
      for (let ply = start; ply >= 1 && ply <= +rawPly; ply += 2) {
        if (search.prove(replay.root, winner, ply)) {
          answer = {winner: 'AB'[winner], rows: search.extract(replay.root, winner)};
          break;
        }
        ruledOutThrough = ply;
      }
    } catch (error) {
      if (!['node budget', 'layout budget'].includes(error.message)) throw error;
      capped = true;
    }
    attempts['AB'[winner]] = {ruledOutThrough, capped, ...search.stats()};
    if (answer) break;
  }
  results.push({name, initial, history, position, reserves, attempts, answer});
  console.log(JSON.stringify({name, position, reserves, attempts,
    outcome: answer?.draw ? 'draw' : answer?.winner ?? 'unknown',
    rank: answer?.rows?.[0][3], rows: answer?.rows?.length, safetyRows: answer?.safety?.map(p => p.rows.length)}));
}
writeFileSync(outputFile, JSON.stringify({maxPly: +rawPly, nodeLimitPerSide: +rawLimit, layoutLimitPerSide: +rawLayouts, ...(options.includes('race') ? {raceCutoff: true} : {}), ...(options.includes('finish') ? {finishCutoff: true} : {}), ...(options.includes('defense-first') ? {defenseFirst: true} : {}), ...(options.includes('stock-dominance') ? {stockDominance: true} : {}), ...(options.includes('route-order') ? {routeOrder: true} : {}), ...(options.includes('direct-horizon') ? {directHorizon: true} : {}), ...(options.includes('endgame-lift') ? {endgameLift: true} : {}), results}) + '\n');
