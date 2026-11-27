import assert from 'node:assert/strict';
import {closeSync, openSync, writeSync} from 'node:fs';
import {
  encode, gridOf, pathMask, pawnChildren, positionCount, solve, winA, winB,
} from './02-small-studies.mjs';
import {finalPartition, makeFinalSpool} from './slice-proof-spool.mjs';
import {makePawnAttractor} from './slice-pawn-attractor.mjs';

export function streamBottomUpWin({
  outputFile, stocks, rootIndex, winner, base, candidates, storedExits, encodeLayout,
  starts = null,
}) {
  assert(winner === 'A' || winner === 'B');
  const stock = stocks[0] + stocks[1];
  const mixed = stocks[0] > 0;
  const side = Number(winner === 'B');
  const goal = side ? winB : winA;
  const wallActionBase = positionCount + 3;
  const pending = Array.from({length: stock + 1}, () => new Map());
  const spool = makeFinalSpool(outputFile + '.spool');
  let rowCount = 0;
  let groups = 0;
  let terminalEdges = 0;
  const finalOffsets = new Map();

  function enqueue(indices, remaining, index) {
    const key = encodeLayout(indices);
    if (indices.length === stock) {
      let partition = finalOffsets.get(key);
      if (partition === undefined) {
        partition = finalPartition(indices.map(i => candidates[i].index));
        // The spool keeps the full wall-layout inventory off the heap.
        if (finalOffsets.size >= 8192) finalOffsets.clear();
        finalOffsets.set(key, partition);
      }
      spool.push(partition, key, index);
      return;
    }
    const level = pending[indices.length];
    const allocation = key * 5 + remaining[0];
    const item = level.get(allocation) ?? {indices, remaining, seeds: new Set()};
    item.seeds.add(index);
    level.set(allocation, item);
  }

  const boardFor = indices => gridOf([...base, ...indices.map(i => candidates[i])]);
  const rankPawnOnly = makePawnAttractor(false, true);
  const readTable = (indices, remaining, board) => solve(board, storedExits(indices, remaining), false);
  function* proofGroups(used, emit) {
    if (used < stock) {
      yield* pending[used].values();
      return;
    }
    for (const {lane, rows} of spool.consume()) {
      emit({partition: lane});
      const layouts = new Map();
      for (let offset = 0; offset < rows.length; offset += 8) {
        const key = rows.readUInt32LE(offset);
        let item = layouts.get(key);
        if (!item) {
          const indices = Array.from({length: stock}, (_, i) =>
            (key >>> (7 * (stock - 1 - i))) & 127);
          item = {indices, remaining: [0, 0], seeds: new Set()};
          layouts.set(key, item);
        }
        item.seeds.add(rows.readUInt32LE(offset + 4));
      }
      yield* layouts.values();
    }
  }
  if (starts) {
    for (const {indices, index} of starts) {
      const remaining = [0, stocks[1] - indices.length];
      assert(!mixed && remaining[1] >= 0);
      enqueue(indices, remaining, index);
    }
  } else {
    enqueue([], stocks, rootIndex);
  }
  const fd = openSync(outputFile, 'w');
  let lines = [];
  const flush = () => {
    if (lines.length) writeSync(fd, lines.join('\n') + '\n');
    lines = [];
  };
  const emit = row => {
    lines.push(JSON.stringify(row));
    if (lines.length === 2048) flush();
  };
  try {
    for (let used = 0; used <= stock; used++) {
      for (const {indices, remaining, seeds} of proofGroups(used, emit)) {
        const board = boardFor(indices);
        const table = used === stock ? rankPawnOnly(board) : readTable(indices, remaining, board);
        const possibleWalls = [];
        if (used < stock) {
          for (const [newIndex, wall] of candidates.entries()) {
            if (indices.includes(newIndex)) continue;
            const next = [...indices, newIndex].sort((a, b) => a - b);
            // Every non-final slice has a table. Final slices only need
            // geometric compatibility, checked against the current indices.
            if (storedExits(next, null, true) === false) continue;
            const after = boardFor(next);
            possibleWalls.push({
              next, wall, aRoute: pathMask(after, 8), bRoute: pathMask(after, 0), after, tables: [],
            });
          }
        }
        const todo = [...seeds];
        const records = [];
        for (const index of todo) {
          assert(table.outcome[index] === side + 1 && table.rank[index] > 0);
          const a = Math.floor(index / 162);
          const b = (index >> 1) % 81;
          const turn = index & 1;
          const rank = table.rank[index];
          let chosen = turn === side ? table.winningMove[index] : -1;
          let found = false;
          pawnChildren(board, a, b, turn, child => {
            if (turn === side && child !== chosen) return;
            if (turn === side && found) return;
            found = true;
            if (child === goal) {
              terminalEdges++;
              return;
            }
            assert(child < positionCount && table.rank[child] < rank);
            if (!seeds.has(child)) {
              seeds.add(child);
              todo.push(child);
            }
          });
          if (remaining[turn]) {
            const spent = [...remaining];
            spent[turn]--;
            if (turn !== side) {
              for (const option of possibleWalls) {
                if (option.aRoute[a] && option.bRoute[b]) enqueue(option.next, spent, index ^ 1);
              }
            } else if (!found) {
              assert(chosen === goal);
              for (const option of possibleWalls) {
                if (!option.aRoute[a] || !option.bRoute[b]) continue;
                option.tables[turn] ??= readTable(option.next, spent, option.after);
                const nextPosition = encode(a, b, turn ^ 1);
                if (option.tables[turn].outcome[nextPosition] !== side + 1) continue;
                enqueue(option.next, spent, nextPosition);
                chosen = wallActionBase + option.wall.index;
                found = true;
                break;
              }
            }
          }
          assert(found);
          records.push(index, rank, chosen);
        }
        rowCount += records.length / 3;
        groups++;
        const addedLabels = indices.map(i => candidates[i].index);
        const row = [stock - used, addedLabels, records];
        if (mixed) row.push(remaining[0]);
        emit(row);
        if (groups % 100000 === 0) {
          console.log(JSON.stringify({certificate: {groups, rows: rowCount, remainingStock: stock - used}}));
        }
      }
      pending[used].clear();
    }
  } finally {
    flush();
    closeSync(fd);
  }
  return {rootStock: stock, winner, ...(mixed ? {stocks} : {wallOwner: 'B'}), partitioned: true,
    rows: rowCount, groups, terminalEdges};
}
