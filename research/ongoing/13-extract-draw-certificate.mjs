import { readFileSync, writeFileSync } from 'node:fs';
import { walls, gridOf, solve, square, encode, pawnChildren, positionCount,
  winA, winB } from './02-small-studies.mjs';

const data = JSON.parse(readFileSync(new URL('./13-draw-diagnostic.json', import.meta.url), 'utf8')).witness;
const grid = gridOf(data.walls.map(label => walls.find(w => w.label === label)));
const { outcome, rank, valid } = solve(grid);
const toCell = s => (s.charCodeAt(0) - 97) + 9 * (Number(s[1]) - 1);
const decode = state => state >= positionCount ? ['A-wins', 'B-wins'][state - positionCount] :
  [square(Math.floor(state / 162)), square(Math.floor(state / 2) % 81), (state & 1) ? 'B' : 'A'];
const state = (a, b, player) => encode(toCell(a), toCell(b), Number(player === 'B'));

function successors(s) {
  const options = [];
  pawnChildren(grid, Math.floor(s / 162), Math.floor(s / 2) % 81, s & 1, child => options.push(child));
  return options;
}

const drawState = state(...data.trace.at(-1));
const draws = [];
for (let s = 0; s < positionCount; s++) {
  if (!valid[s] || outcome[s] !== 0) continue;
  draws.push({
    state: decode(s),
    options: successors(s).map(child => [decode(child), outcome[child], rank[child]]),
  });
}

function certificate(player) {
  const safeTerminal = player === 1 ? winA : winB;
  const rows = new Map();
  const queue = [drawState];
  const seen = new Set(queue);
  for (const s of queue) {
    if (s === safeTerminal) continue;
    if (s >= positionCount || outcome[s] === 3 - player) throw Error('Unsafe node');
    let children = successors(s);
    let choice = null;
    if ((s & 1) + 1 === player) {
      if (outcome[s] === player) {
        children = children.filter(t => outcome[t] === player && rank[t] < rank[s]);
        children.sort((a, b) => rank[a] - rank[b]);
      } else {
        children = children.filter(t => outcome[t] === 0);
      }
      if (!children.length) throw Error('Missing witness');
      choice = children[0];
      children = [choice];
    }
    rows.set(s, choice === null ? null : decode(choice));
    for (const t of children) {
      if (seen.has(t)) continue;
      seen.add(t);
      queue.push(t);
    }
  }
  return Array.from(rows, ([s, choice]) => [decode(s), choice]);
}

const record = { ...data, draws, start: decode(drawState), safeA: certificate(1), safeB: certificate(2) };
writeFileSync(new URL('./13-draw-certificate.json', import.meta.url), JSON.stringify(record, null, 2) + '\n');
console.log(JSON.stringify({ start: record.start, safeA: record.safeA.length, safeB: record.safeB.length,
  draws: record.draws }));

