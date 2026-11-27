import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {walls, compatible} from './02-small-studies.mjs';
import {guaranteedMask} from './research-root-delay-14.mjs';

const sixWalls = 6;
const matches = new Map();
const stats = [];
const popcount = bits => {
  let count = 0;
  for (let mask = bits; mask; mask &= mask - 1) count++;
  return count;
};

function obstructsTriple(wall, rank, firstFile) {
  if (wall.horizontal) {
    return wall.row + 1 === rank && wall.col <= firstFile + 2 && wall.col + 1 >= firstFile;
  }
  return Math.abs(wall.row + 1 - rank) <= 1 && wall.col >= firstFile && wall.col < firstFile + 2;
}

for (const direction of [-1, 1]) {
  const laterFile = 4 + direction;
  for (let pivot = 1; pivot <= 8; pivot++) {
    const needs = [];
    for (let rank = 2; rank <= 7; rank++) {
      if (rank === pivot) continue;
      const file = rank < pivot ? 4 : laterFile;
      needs.push([rank, file - 2], [rank, file]);
    }
    const slots = needs.map(([rank, firstFile]) =>
      walls.filter(wall => obstructsTriple(wall, rank, firstFile)));
    const cover = new Uint16Array(walls.length);
    slots.forEach((items, constraint) => {
      for (const wall of items) cover[wall.index] |= 1 << constraint;
    });
    const needAll = (1 << needs.length) - 1;
    const forbidden = new Uint8Array(walls.length);
    const chosen = [];
    let nodes = 0;
    let complete = 0;
    function record() {
      const indices = chosen.map(wall => wall.index).sort((a, b) => a - b);
      for (let rank = 2; rank <= 8; rank++) {
        if (rank === pivot) continue;
        const file = rank < pivot ? 4 : laterFile;
        if (guaranteedMask(indices, rank) & (1 << file)) return;
      }
      complete++;
      const key = indices.join(',');
      if (!matches.has(key)) matches.set(key, indices);
    }
    function fill(first) {
      if (chosen.length === sixWalls) {
        record();
        return;
      }
      for (let index = first; index < walls.length; index++) {
        if (forbidden[index] || !compatible(chosen, walls[index])) continue;
        chosen.push(walls[index]);
        fill(index + 1);
        chosen.pop();
      }
    }
    function search(covered) {
      nodes++;
      const pending = needAll & ~covered;
      if (!pending) {
        fill(0);
        return;
      }
      const remaining = sixWalls - chosen.length;
      if (!remaining) return;
      const legal = walls.filter(wall => !forbidden[wall.index] && compatible(chosen, wall));
      let floor = 0;
      let possible = 0;
      for (const wall of legal) {
        const bits = cover[wall.index] & pending;
        possible |= bits;
        floor = Math.max(floor, popcount(bits));
      }
      if (possible !== pending || floor * remaining < popcount(pending)) return;
      let best = null;
      for (let bit = 0; bit < slots.length; bit++) {
        if (!(pending & (1 << bit))) continue;
        const choices = legal.filter(wall => cover[wall.index] & (1 << bit));
        if (best === null || choices.length < best.length) best = choices;
      }
      assert(best?.length);
      // Every completion contains a first available wall covering this bit.
      // Each branch claims completions whose earliest such wall is its choice.
      for (const wall of best) {
        chosen.push(wall);
        search(covered | cover[wall.index]);
        assert(chosen.pop() === wall);
        forbidden[wall.index] = 1;
      }
      for (const wall of best) forbidden[wall.index] = 0;
    }
    search(0);
    stats.push({direction, pivot, nodes, complete});
    console.log(direction, pivot, nodes, complete, matches.size);
  }
}

const candidates = [...matches.values()].sort((left, right) => {
  for (let index = 0; index < sixWalls; index++) {
    if (left[index] !== right[index]) return left[index] - right[index];
  }
  return 0;
}).map(indices => indices.map(index => walls[index].label));
const result = {k: sixWalls, budget: 1, survivors: candidates.length, stats, candidates};
writeFileSync(new URL('./research-root-delay-15-k6-corridor.json', import.meta.url),
  JSON.stringify(result) + '\n');
