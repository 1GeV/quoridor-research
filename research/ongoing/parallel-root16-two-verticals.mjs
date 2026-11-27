// Enumerate equality cases for two verticals. Coordinates use files 0..8 and gaps 1..8.
import assert from 'node:assert/strict';
import {compatible, gridOf, pathMask, walls} from './02-small-studies.mjs';
import {tryAttack} from './research-root-delay-14-exact.mjs';

const horizontal = walls.filter(w => w.horizontal);
const vertical = walls.filter(w => !w.horizontal);
const gapOf = w => w.row + 1;
const hits = (w, first, gap) => w.horizontal
  ? gapOf(w) === gap && w.col <= first+2 && w.col+1 >= first
  : Math.abs(gapOf(w)-gap) <= 1 && first <= w.col && w.col < first+2;

function permitsStop(gap, x, present) {
  // A candidate certified by replacement paths on both deleted rungs is always legal.
  for (const h of horizontal.filter(w => gapOf(w) === gap && (w.col === x || w.col+1 === x))) {
    if (!compatible(present, h)) continue;
    const placed = [...present, h];
    const parent = Array.from({length:18}, (_,i) => i);
    function root(i) { while (parent[i] !== i) i = parent[i]; return i; }
    function join(a,b) { parent[root(a)] = root(b); }
    for (let row=0; row<2; row++) for (let col=0; col<8; col++) {
      if (!placed.some(w => !w.horizontal && w.col === col &&
          (gapOf(w) === gap+row || gapOf(w)+1 === gap+row))) {
        join(9*row+col,9*row+col+1);
      }
    }
    for (let col=0; col<9; col++) {
      if (!placed.some(w => w.horizontal && gapOf(w) === gap &&
          (w.col === col || w.col+1 === col))) join(col,9+col);
    }
    if ([h.col,h.col+1].every(col => root(col) === root(col+9))) return true;
  }
  return false;
}

// Set --replay to use the existing exact pawn/wall engine on each surviving trace.
const replay = process.argv.includes('--replay');
const counts = {verticalPairsWithGuard:0, filteredTraceLayouts:0, fullBoardStops:0, exactCalls:0, visits:0};
const stopHistogram = new Map();
for (const direction of [-1,1]) for (let pivot=2; pivot<=7; pivot++) {
  const last = 4+direction;
  const guard = horizontal.find(w => gapOf(w) === 8 && w.col === (direction === -1 ? 4 : 3));
  const gaps = [];
  for (let j=2; j<=8; j++) if (j !== pivot) gaps.push({j,x:j<pivot?4:last});
  const trace = [4];
  let col=4;
  for (let j=1; j<=8; j++) {
    if (j === pivot) { col=last; trace.push(9*(j-1)+col); }
    if (j < 8) trace.push(9*j+col);
  }
  const eligible = vertical.filter(w => compatible([guard], w) &&
    gaps.filter(({j,x}) => hits(w,x-2,j) || hits(w,x,j)).length === 3);
  for (const [i,v] of eligible.entries()) for (const u of eligible.slice(i+1)) {
    if (!compatible([v],u)) continue;
    const base = [guard,v,u];
    if (gaps.some(({j,x}) => [x-2,x].some(first => base.filter(w => hits(w,first,j)).length>1))) continue;
    counts.verticalPairsWithGuard++;
    const byGap = gaps.map(({j,x}) => {
      const needed = [x-2,x].filter(first => !base.some(w => hits(w,first,j)));
      let lists = [[]];
      for (const first of needed) {
        const next = [];
        for (const h of horizontal) {
          if (gapOf(h) !== j || h.col === x || h.col+1 === x || !hits(h,first,j)) continue;
          for (const list of lists) if (compatible([...base,...list],h)) next.push([...list,h]);
        }
        lists = next;
      }
      return lists.filter(list => !permitsStop(j,x,[...base,...list]));
    });
    function combine(n, chosen) {
      if (n === gaps.length) {
        assert.equal(chosen.length,7);
        counts.filteredTraceLayouts++;
        // The only optional successful defensive stop is at the pivot on arrival
        // on e. A stop spanning the exit file would kill the trace immediately.
        const pivotStop = horizontal.find(w => gapOf(w) === pivot &&
          w.col === (direction === -1 ? 4 : 3));
        const stronger = [...chosen,guard,pivotStop];
        assert(compatible([guard,...chosen],pivotStop));
        const closed = gaps.find(({j,x}) => horizontal.some(h => {
          if (gapOf(h) !== j || (h.col !== x && h.col+1 !== x) || !compatible(stronger,h)) return false;
          const grid = gridOf([...stronger,h]);
          const back = pathMask(grid,0);
          return pathMask(grid,8)[9*(j-1)+x] && back[72+guard.col] && back[73+guard.col];
        }));
        assert(closed, 'No global stop for ' + chosen.map(w=>w.label));
        const key = [direction,pivot,closed.j].join(',');
        stopHistogram.set(key,(stopHistogram.get(key) ?? 0)+1);
        counts.fullBoardStops++;
        if (replay) for (const first of [true,false]) {
          const result=tryAttack(chosen.map(w=>w.label), first, 16, 2, trace);
          counts.visits+=result.expanded;
          counts.exactCalls++;
          if (result.answer) throw Error(JSON.stringify({first,pivot,chosen:chosen.map(w=>w.label),history:result.answer}));
        }
        return;
      }
      for (const list of byGap[n]) combine(n+1,[...chosen,...list]);
    }
    combine(0,[v,u]);
  }
}
if (process.argv.includes('--json')) {
  console.log(JSON.stringify(counts));
} else {
  console.log(counts);
  console.log('Counts by (direction, lateral rank, first certified stop gap)', Object.fromEntries(stopHistogram));
}
