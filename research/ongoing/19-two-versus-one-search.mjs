import { writeFileSync } from 'node:fs';
import { walls, compatible, gridOf, solve, forEachPosition, positionCount, root,
  pawnChildren, square, winA, winB } from './02-small-studies.mjs';

const library = new Map(walls.map(wall => [wall.label, wall]));
const cap = 3300;
const evaluations = [0, 0, 0, 0];
const zeroCache = new Map();


function key(forced, reserves) {
  return forced.map(wall => wall.index).sort((a, b) => a - b).join(',') + ':' + reserves.join(',');
}

function instance(labels) {
  const allowedA = labels.map(label => library.get(label));
  if (allowedA.some(wall => !wall)) throw Error('Unknown slot');
  const cache = new Map();

  function evaluate(layout, reserves) {
    const depth = reserves[0] + reserves[1];
    const store = depth ? cache : zeroCache;
    const current = key(layout, reserves);
    if (store.has(current)) return store.get(current);
    if (evaluations.reduce((a, b) => a + b, 0) >= cap) throw Error('Evaluation cap');
    const graph = gridOf(layout);
    const exits = depth ? new Uint8Array(positionCount) : undefined;
    if (exits) {
      for (let mover = 0; mover <= 1; mover++) {
        if (!reserves[mover]) continue;
        const nextCount = reserves.slice();
        nextCount[mover]--;
        for (const wall of mover === 0 ? allowedA : walls) {
          if (!compatible(layout, wall)) continue;
          const child = evaluate([...layout, wall], nextCount);
          forEachPosition(graph, (_a, _b, turn, pos) => {
            if (turn === mover && child.valid[pos ^ 1]) exits[pos] |= child.outcome[pos ^ 1] || 4;
          });
        }
      }
    }
    evaluations[depth]++;
    const { outcome, rank, valid } = solve(graph, exits);
    const table = { outcome, rank, valid };
    if (!depth && store.size >= 512) store.delete(store.keys().next().value);
    store.set(current, table);
    return table;
  }

  return { allowedA, evaluate };
}

const pools = [
  ['Hd8', 'Hf8', 'Hc8', 'He8'],
  ['Hd8', 'He8', 'Hd7', 'He7', 'Hd6'],
  ['Hd8', 'Hf8', 'Vd7', 'Ve7', 'He7'],
  ['Hd8', 'Hf8', 'Hd2', 'He2', 'Ve2'],
  ['Hd8', 'Ve8', 'He8', 'Vd8', 'Ha1'],
  ['Hd8', 'Ve8', 'Hd1', 'He1', 'Vd1'],
];
const poolIndex = process.argv.length < 3 ? 0 : Number(process.argv[2]);
const reports = [];
let winnerPlan;
try {
  for (const labels of pools.slice(poolIndex, poolIndex + 1)) {
    const game = instance(labels);
    const table = game.evaluate([], [2, 1]);
    reports.push({ allowedA: labels, outcome: table.outcome[root], rankToExit: table.rank[root] });
    if (table.outcome[root] === 1) {
      winnerPlan = { labels, game };
      break;
    }
  }
} catch (err) {
  if (err.message !== 'Evaluation cap') throw err;
}

function decode(state) {
  if (state === winA || state === winB) return state === winA ? 'A-wins' : 'B-wins';
  return [square(Math.floor(state / 162)), square(Math.floor(state / 2) % 81), (state & 1) ? 'B' : 'A'];
}

if (winnerPlan) {
  const { labels, game } = winnerPlan;
  const halfTurnBudget = 200;
  const memo = new Map();
  const boards = new Map();
  const asLabels = layout => layout.map(wall => wall.label).sort();
  function legalChoices(layout, inv, state) {
    const mover = state & 1;
    const boardKey = key(layout, [0, 0]);
    if (!boards.has(boardKey)) boards.set(boardKey, gridOf(layout));
    const grid = boards.get(boardKey);
    const candidates = [];
    pawnChildren(grid, Math.floor(state / 162), Math.floor(state / 2) % 81, mover,
      child => candidates.push({ layout, inv, state: child }));
    if (inv[mover]) {
      for (const wall of mover === 0 ? game.allowedA : walls) {
        if (!compatible(layout, wall)) continue;
        const nextInv = inv.slice();
        nextInv[mover]--;
        const nextLayout = [...layout, wall];
        if (game.evaluate(nextLayout, nextInv).valid[state ^ 1]) {
          candidates.push({ layout: nextLayout, inv: nextInv, state: state ^ 1 });
        }
      }
    }
    return candidates;
  }

  function inspect(node, budget) {
    const { layout, inv, state } = node;
    if (state === winA) return 0;
    if (!budget || state === winB) throw Error('Broken winner certificate');
    const id = key(layout, inv) + ':' + state;
    if (memo.has(id)) return memo.get(id).bound;
    const current = game.evaluate(layout, inv);
    if (current.outcome[state] !== 1) throw Error('Invalid winning label');
    const branches = legalChoices(layout, inv, state);
    let possible = branches.filter(child => {
      if (child.state === winA) return true;
      if (child.state === winB) return false;
      const table = game.evaluate(child.layout, child.inv);
      return table.outcome[child.state] === 1 &&
        (layout.length < child.layout.length || table.rank[child.state] < current.rank[state]);
    });
    if (state & 1) {
      if (possible.length !== branches.length) throw Error('Missing universal reply');
    } else {
      possible.sort((a, b) => {
        if (a.state === winA) return -1;
        if (b.state === winA) return 1;
        const av = game.evaluate(a.layout, a.inv).rank[a.state];
        const bv = game.evaluate(b.layout, b.inv).rank[b.state];
        return av - bv;
      });
      possible = possible.slice(0, 1);
    }
    if (!possible.length) throw Error('Winning certificate has no move');
    const bound = 1 + Math.max(...possible.map(child => inspect(child, budget - 1)));
    const child = state & 1 ? null : possible[0];
    const row = [decode(state), asLabels(layout), inv, bound,
      child && [decode(child.state), asLabels(child.layout), child.inv]];
    memo.set(id, { bound, row });
    return bound;
  }
  const rootBound = inspect({ layout: [], inv: [2, 1], state: root }, halfTurnBudget);
  const certificate = { reserves: [2, 1], policyWallVocabulary: labels, winningPlayer: 'A',
    rootBound, rows: [...memo.values()].map(entry => entry.row) };
  writeFileSync(new URL('./19-two-versus-one-certificate.json', import.meta.url),
    JSON.stringify(certificate) + '\n');
  console.log(JSON.stringify({ rootBound, certificateRows: certificate.rows.length }));
}
const summary = { budgets: [2, 1], evaluationsByWallsRemaining: evaluations, cap, reports,
  AWinFound: Boolean(winnerPlan) };
writeFileSync(new URL('./19-two-versus-one-search-' + poolIndex + '.json', import.meta.url), JSON.stringify(summary, null, 2) + '\n');
console.log(JSON.stringify(summary));

