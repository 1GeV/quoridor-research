import assert from 'node:assert/strict';
import {readFileSync, writeFileSync, openSync, writeSync, closeSync} from 'node:fs';
import {walls, compatible, gridOf, solve, encode, square, pawnChildren,
  pathMask, forEachPosition, positionCount, winA, winB} from './02-small-studies.mjs';

const names = new Map(walls.map(wall => [wall.label, wall]));
const loadJSON = path => JSON.parse(readFileSync(new URL(path, import.meta.url), 'utf8'));
const cell = text => 9 * (Number(text[1]) - 1) + text.charCodeAt(0) - 97;
const resultName = outcome => ['draw', 'A', 'B'][outcome];
const invalid = 3;
const packedLabel = (table, index) => (table[index >>> 2] >>> ((index & 3) * 2)) & 3;

function replay(history) {
  let a = cell('e1');
  let b = cell('e9');
  let turn = 0;
  const layout = [];
  const stock = [10, 10];
  for (const action of history) {
    const wall = names.get(action);
    if (wall) {
      assert(stock[turn] > 0 && compatible(layout, wall), action);
      layout.push(wall);
      const graph = gridOf(layout);
      assert(pathMask(graph, 8)[a] && pathMask(graph, 0)[b], action);
      stock[turn]--;
    } else {
      const target = cell(action);
      const expected = turn ? encode(a, target, 0) : encode(target, b, 1);
      let seen = false;
      pawnChildren(gridOf(layout), a, b, turn, child => { seen ||= child === expected; });
      assert(seen, action);
      if (turn) b = target;
      else a = target;
    }
    turn ^= 1;
  }
  return {a, b, turn, stock, layout, index: encode(a, b, turn)};
}

function solveByLayout(root, stockPairs, maxLayouts, certificateStock = 0, streamFile = null,
    certificateWinner = 0) {
  const memo = new Map();
  const proofRanks = new Map();
  const stats = {layoutSlices: 0, callsByStock: {}, cacheHits: 0, modeledExitStates: 0};
  function layer(additions, stock, withRank = false) {
    const key = stock.join(',') + '/' + additions.map(wall => wall.index).join(',');
    if (withRank && proofRanks.has(key)) return proofRanks.get(key);
    const alreadyKnown = memo.has(key);
    if (!withRank && alreadyKnown) {
      stats.cacheHits++;
      return memo.get(key);
    }
    if (!alreadyKnown && ++stats.layoutSlices > maxLayouts) throw Error('Layout cap exceeded');
    const stockKey = stock.join(',');
    if (!alreadyKnown) stats.callsByStock[stockKey] = (stats.callsByStock[stockKey] ?? 0) + 1;
    const layout = [...root.layout, ...additions];
    const grid = gridOf(layout);
    const exits = new Uint8Array(positionCount);
    if (stock[0] || stock[1]) {
      const parents = [[], []];
      forEachPosition(grid, (a, b, turn, index) => {
        if (stock[turn]) parents[turn].push({a, b, index});
      });
      for (const wall of walls) {
        if (!compatible(layout, wall)) continue;
        const added = [...additions, wall].sort((x, y) => x.index - y.index);
        for (let player = 0; player < 2; player++) {
          if (!stock[player]) continue;
          const childStocks = stock.slice();
          childStocks[player]--;
          const child = layer(added, childStocks);
          for (const {a, b, index} of parents[player]) {
            const destination = encode(a, b, player ^ 1);
            const label = packedLabel(child, destination);
            if (label === invalid) continue;
            exits[index] |= label || 4;
            stats.modeledExitStates++;
          }
        }
      }
    }
    const {valid, outcome, rank, winningMove} = solve(grid, exits);
    const labels = new Uint8Array(Math.ceil(positionCount / 4));
    for (let index = 0; index < positionCount; index++) {
      const label = valid[index] ? outcome[index] : invalid;
      labels[index >>> 2] |= label << ((index & 3) * 2);
    }
    memo.set(key, labels);
    if (withRank) {
      const ranked = {labels, rank, winningMove};
      proofRanks.set(key, ranked);
      return ranked;
    }
    return labels;
  }
  const solved = stockPairs.map(stock => {
    const labels = layer([], stock);
    const rootLabel = packedLabel(labels, root.index);
    assert.notEqual(rootLabel, invalid);
    const counts = {A: 0, B: 0, draw: 0};
    for (let index = 0; index < positionCount; index++) {
      const label = packedLabel(labels, index);
      if (label !== invalid) counts[resultName(label)]++;
    }
    return {stock, outcome: resultName(rootLabel), counts};
  });
  const stockDominates = (left, right) => left[0] >= right[0] && left[1] <= right[1];
  const value = result => result.outcome === 'A' ? 1 : result.outcome === 'B' ? -1 : 0;
  for (const larger of solved) for (const smaller of solved) {
    if (stockDominates(larger.stock, smaller.stock)) assert(value(larger) >= value(smaller));
  }
  const certificate = streamFile ? streamPawnWin(certificateStock, streamFile)
    : certificateStock ? extractPawnWin(certificateStock) : undefined;
  return {solved, stats, certificate};

  function streamPawnWin(stockAtRoot, destination) {
    const winner = certificateWinner;
    const defender = winner ^ 1;
    const goal = winner === 0 ? winA : winB;
    const winningLabel = winner + 1;
    const withStock = stock => defender === 0 ? [stock, 0] : [0, stock];
    const groupLayers = Array.from({length: stockAtRoot + 1}, () => new Map());
    const maxRows = 5500000;
    function seed(index, stock, placed) {
      const key = placed.map(wall => wall.index).join(',');
      const next = groupLayers[stock].get(key) ?? {placed, seeds: new Set()};
      next.seeds.add(index);
      groupLayers[stock].set(key, next);
    }
    seed(root.index, stockAtRoot, []);
    let rowCount = 0;
    let groups = 0;
    let terminalEdges = 0;
    const output = openSync(destination, 'w');
    try {
      for (let stock = stockAtRoot; stock >= 0; stock--) {
        for (const {placed, seeds} of groupLayers[stock].values()) {
          const actualLayout = [...root.layout, ...placed];
          const graph = gridOf(actualLayout);
          const {labels, rank, winningMove} = layer(placed, withStock(stock), true);
          proofRanks.clear();
          const records = [];
          const todo = Array.from(seeds);
          function visit(child) {
            if (child === goal) {
              terminalEdges++;
              return;
            }
            assert(child < positionCount, 'Opponent wins in certificate');
            if (!seeds.has(child)) {
              seeds.add(child);
              todo.push(child);
            }
          }
          const nextWalls = [];
          if (stock) for (const wall of walls) {
            if (!compatible(actualLayout, wall)) continue;
            const added = [...placed, wall].sort((x, y) => x.index - y.index);
            nextWalls.push({added, after: layer(added, withStock(stock - 1))});
          }
          for (const index of todo) {
            assert(packedLabel(labels, index) === winningLabel && rank[index] > 0);
            const [a, b, turn] = [Math.floor(index / 162), Math.floor(index / 2) % 81, index & 1];
            const action = turn === winner ? winningMove[index] : -1;
            const descend = next => {
              if (next < positionCount) assert(rank[next] < rank[index]);
              visit(next);
            };
            records.push(index, rank[index], action);
            if (turn === winner) {
              assert(action >= 0);
              descend(action);
            } else {
              pawnChildren(graph, a, b, defender, descend);
              for (const {added, after} of nextWalls) {
                const next = encode(a, b, winner);
                const childLabel = packedLabel(after, next);
                if (childLabel === invalid) continue;
                assert(childLabel === winningLabel);
                seed(next, stock - 1, added);
              }
            }
          }
          rowCount += records.length / 3;
          if (rowCount > maxRows) throw Error('Streaming certificate row cap exceeded');
          groups++;
          const line = JSON.stringify([stock, placed.map(wall => wall.index), records]);
          writeSync(output, line + '\n');
        }
        console.log('proof stock', stock, 'completed with', rowCount, 'cumulative rows');
        groupLayers[stock].clear();
      }
    } finally {
      closeSync(output);
    }
    return {rootStock: stockAtRoot, winner: 'AB'[winner], rows: rowCount, groups, terminalEdges};
  }

  function extractPawnWin(stockAtRoot) {
    const rankScale = positionCount + 4;
    const maxRows = 650000;
    const saved = new Set();
    const rows = [];
    const queue = [];
    let expectedTerminal = 0;
    function enqueue(index, stock, additions) {
      if (index === winA) {
        expectedTerminal++;
        return;
      }
      assert(index !== winB, 'Wrong terminal in pawn win.');
      const key = [stock, index, ...additions.map(wall => wall.index)].join(',');
      if (saved.has(key)) return;
      saved.add(key);
      assert(saved.size <= maxRows, 'Pawn proof exceeds the row cap.');
      queue.push({index, stock, additions});
    }
    enqueue(root.index, stockAtRoot, []);
    for (const {index, stock, additions} of queue) {
      const pawnA = Math.floor(index / 162);
      const pawnB = Math.floor(index / 2) % 81;
      const turn = index & 1;
      const table = layer(additions, [0, stock], true);
      assert(packedLabel(table.labels, index) === 1);
      assert(table.rank[index] > 0 && table.rank[index] < rankScale);
      const rank = table.rank[index] + stock * rankScale;
      const chosen = turn ? null : table.winningMove[index];
      rows.push([index, stock, additions.map(wall => wall.index), rank, chosen]);
      if (!turn) {
        assert(chosen >= 0);
        enqueue(chosen, stock, additions);
        continue;
      }
      const layout = [...root.layout, ...additions];
      pawnChildren(gridOf(layout), pawnA, pawnB, turn, child => enqueue(child, stock, additions));
      if (!stock) continue;
      for (const wall of walls) {
        if (!compatible(layout, wall)) continue;
        const added = [...additions, wall].sort((x, y) => x.index - y.index);
        const next = encode(pawnA, pawnB, 0);
        const after = layer(added, [0, stock - 1]);
        if (packedLabel(after, next) !== invalid) enqueue(next, stock - 1, added);
      }
    }
    assert(expectedTerminal > 0);
    return {rootStock: stockAtRoot, rankScale, rows};
  }
}

const contact = loadJSON('./frontier-vb7-c4-contact-certificate.json').history;
const caseFile = loadJSON('./frontier-vb7-c6-contact-policy.json').history;
const cases = [
  {name: 'c4 contact', history: contact},
  {name: 'c4 contact after B:b4', history: [...contact, 'b4']},
  {name: 'c6 double cut', history: [...caseFile, 'Vb5', 'Vc4', 'Hc5']},
];
const [command, inputFile, outputFile, ...argumentsAfterOutput] = process.argv.slice(2);
const standalone = command === '--analyze';
const stockArguments = argumentsAfterOutput.filter(argument => !argument.startsWith('--stream='));
const streamArgument = standalone && argumentsAfterOutput.find(argument => argument.startsWith('--stream='));
const standaloneStream = streamArgument ? streamArgument.slice('--stream='.length) : null;
if (standalone) {
  assert(inputFile && outputFile && stockArguments.length, 'Expected input, output, and stock pairs');
  assert(stockArguments.every(pair => /^(?:[0-3],0|0,[0-3]|1,[12])$/.test(pair)),
    'Standalone mode supports one-sided stocks up to three, or (1,1) and (1,2)');
}
const streamThree = process.argv.includes('--certificate-three');
const highStock = process.argv.includes('--three-defender-walls') || streamThree;
const wantCertificate = process.argv.includes('--certificate-two');
const selectedCases = standalone ? JSON.parse(readFileSync(inputFile, 'utf8').replace(/^\uFEFF/, ''))
  : highStock || wantCertificate ? [cases[1]] : cases;
const pairs = standalone ? stockArguments.map(pair => pair.split(',').map(Number))
  : wantCertificate ? [[0, 2]] : highStock ? [[0, 2], [0, 3]] : [[0, 0], [1, 0], [0, 1], [1, 1], [2, 0], [0, 2]];
const results = [];
if (standaloneStream !== null) {
  assert(standaloneStream && selectedCases.length === 1 && pairs.length === 1
    && pairs[0].filter(Boolean).length === 1,
    'Streaming requires one case with one positive wall stock');
}
for (const entry of selectedCases) {
  const root = replay(entry.history);
  assert(pairs.every(pair => pair.every((amount, player) => amount <= root.stock[player])),
    'Requested stock exceeds inventory of the replayed position');
  const certificateStock = standaloneStream ? Math.max(...pairs[0]) : streamThree ? 3 : wantCertificate ? 2 : 0;
  const stream = standaloneStream ?? (streamThree ? new URL('./slice-c4-three-wall-proof.jsonl', import.meta.url) : null);
  const winner = standaloneStream && pairs[0][0] > 0 ? 1 : 0;
  const result = { ...entry, position: [square(root.a), square(root.b), 'AB'[root.turn]],
    actualStock: root.stock, ...solveByLayout(root, pairs, highStock || standalone ? 130000 : 8500,
      certificateStock, stream, winner) };
  results.push(result);
  console.log(result.name, result.solved.map(row => row.stock.join('/') + '=' + row.outcome).join(' '),
    result.stats.layoutSlices + ' slices');
}
writeFileSync(standalone ? outputFile : new URL(wantCertificate ? './slice-c4-two-wall-certificate.json'
  : streamThree ? './slice-c4-three-wall-proof-summary.json'
  : highStock ? './slice-three-wall-exact.json' : './slice-two-wall-exact.json', import.meta.url), JSON.stringify(results, null, 2) + '\n');
