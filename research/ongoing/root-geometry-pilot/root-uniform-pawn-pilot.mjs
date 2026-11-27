import assert from 'node:assert/strict';

// Zero-based rows. A starts on row 8 and aims for row 0.
const walls = [
  ...[0, 2, 4, 6].flatMap(y => Array.from({ length: 8 }, (_, x) => ['V', x, y])),
  ...[1, 3, 5, 7].flatMap(y => [0, 2, 5, 7].map(x => ['H', x, y])),
];
const edge = (a, b) => 81 * Math.min(a,b) + Math.max(a,b);
const optional = new Set();
for (const [kind, x, y] of walls) {
  const square = y * 9 + x;
  const edges = kind === 'H' ? [[square,square + 9], [square + 1,square + 10]]
    : [[square,square + 1], [square + 9,square + 10]];
  for (const [a,b] of edges) {
    assert(!optional.has(edge(a,b)));
    assert(!(a % 9 === 4 && b % 9 === 4));
    optional.add(edge(a,b));
  }
}
assert.equal(walls.length, 48);
assert.equal(optional.size, 96);

const dirs = [[-1,0], [1,0], [0,-1], [0,1]];
function offset(square, [dx,dy]) {
  const x = square % 9 + dx;
  const y = (square / 9 | 0) + dy;
  return x < 0 || x > 8 || y < 0 || y > 8 ? -1 : 9 * y + x;
}
function moves(from, other, guaranteed) {
  const out = [];
  const allows = (a,b) => !guaranteed || !optional.has(edge(a,b));
  for (const dir of dirs) {
    const near = offset(from, dir);
    if (near < 0 || !allows(from,near)) continue;
    if (near !== other) {
      out.push(near);
      continue;
    }
    const straight = offset(near, dir);
    if (straight >= 0 && allows(near,straight)) out.push(straight);
    if (!guaranteed || straight < 0) {
      for (const side of dirs) {
        if (dir[0] * side[0] + dir[1] * side[1] !== 0) continue;
        const diagonal = offset(near, side);
        if (diagonal >= 0 && allows(near,diagonal)) out.push(diagonal);
      }
    }
  }
  return [...new Set(out)];
}

const encode = (a,b,turn) => 2 * (81 * a + b) + turn;
const win = 2 * 81 * 81, loss = win + 1;
const start = encode(76,4,0);
function classify(favored) {
  const previous = Array.from({length: loss + 1}, () => []);
  const choices = new Uint8Array(loss + 1);
  for (let a = 9; a < 81; a++) {
    for (let b = 0; b < 72; b++) {
      if (a === b) continue;
      for (let turn = 0; turn < 2; turn++) {
        const state = encode(a,b,turn);
        const own = turn === favored;
        for (const target of moves(turn === 0 ? a : b, turn === 0 ? b : a, own)) {
          const goal = turn === 0 ? target < 9 : target >= 72;
          const next = goal ? (own ? win : loss) : (
            turn === 0 ? encode(target,b,1) : encode(a,target,0)
          );
          previous[next].push(state);
          choices[state]++;
        }
      }
    }
  }
  const proved = new Set([win]);
  const queue = [win];
  for (let i = 0; i < queue.length; i++) {
    for (const parent of previous[queue[i]]) {
      if (proved.has(parent)) continue;
      if (parent % 2 !== favored && --choices[parent] !== 0) continue;
      proved.add(parent);
      queue.push(parent);
    }
  }
  return {provedPawnStates: proved.size - 1, provesStartingPawnPositions: proved.has(start)};
}
function choose(n,k) {
  let value = 1n;
  for (let i = 1; i <= k; i++) value = value * BigInt(n - i + 1) / BigInt(i);
  return value;
}
console.log(JSON.stringify({
  reachableZeroStockLayouts: choose(48,20).toString(),
  reachableZeroStockReflectionClasses: ((choose(48,20)+choose(24,10))/2n).toString(),
  commonWinForA: classify(0),
  commonWinForB: classify(1),
}, null, 2));
