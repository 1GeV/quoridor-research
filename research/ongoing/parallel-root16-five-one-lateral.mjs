// One-lateral traces, including a possible retreat. No large layout table.
import assert from 'node:assert/strict';
import {compatible, gridOf, pathMask, walls} from './02-small-studies.mjs';
import {tryAttack} from './research-root-delay-14-exact.mjs';

const GAP = w => w.row + 1;
const hAt = (j,col) => walls[16*(j-1)+2*col];
function hits(w,j,first) {
  return w.horizontal ? GAP(w)===j && w.col<=first+2 && w.col+1>=first :
    Math.abs(GAP(w)-j)<=1 && first<=w.col && w.col<first+2;
}
function cuts(w,j,x) {
  return w.horizontal && GAP(w)===j && w.col<=x && x<=w.col+1;
}
const bits=n=>{let c=0;while(n){n&=n-1;c++;}return c;};
const steps=process.argv.includes('--three-on-one-rank')?3:1;
const replay=process.argv.includes('--replay');
assert(!replay || steps===3);
const traces=[];
for(let code=0;code<2**steps;code++) {
  const files=[4];
  for(let i=0;i<steps;i++) files.push(files.at(-1)+((code&(1<<i))?1:-1));
  for(let pivot=1;pivot<=8;pivot++) for(const guard of [hAt(8,3),hAt(8,4)]) {
    if(!cuts(guard,8,files.at(-1))) traces.push({files,pivot,guard});
  }
}
for(const nv of [4,5]) {
  const stats={steps,verticals:nv,traceGuards:traces.length,nodes:0,traceLayouts:0,globallyStopped:0,survivors:0,calls:0,visits:0,wins:0,witness:null};
  for(const {files,pivot,guard} of traces) {
    const last=files.at(-1);
    const pawnTrace=[4];
    let x=4;
    for(let rank=1;rank<=8;rank++) {
      if(rank===pivot) for(const col of files.slice(1)) {
        x=col;pawnTrace.push(9*(rank-1)+x);
      }
      if(rank<8) pawnTrace.push(9*rank+x);
    }
    const straight=[],constraints=[];
    for(let j=2;j<=8;j++) if(j!==pivot) {
      const x=j<pivot?4:last;
      straight.push([j,x]);
      for(const f of [x-2,x]) if(f>=0 && f+2<9 && !hits(guard,j,f)) constraints.push([j,x,f]);
    }
    const slots=walls.filter(w=>(nv===4 || !w.horizontal) && (w===guard || compatible([guard],w)));
    const cover=walls.map(w=>w===guard?0:constraints.reduce((m,[j,x,f],i)=>
      (hits(w,j,f) && !cuts(w,j,x)) ? m|(1<<i):m,0));
    const blocked=new Uint8Array(128), selected=[];
    function inspect() {
      stats.traceLayouts++;
      const upper=selected.includes(guard)?[...selected]:[...selected,guard];
      // Superimpose every individually possible earlier defender stop at the pivot.
      // They need not be compatible with one another for a route lower bound.
      if(pivot>=2) {
        const possible=walls.filter(w=>w.horizontal && GAP(w)===pivot && !cuts(w,pivot,last)
          && files.some(x=>cuts(w,pivot,x)) && compatible(upper,w));
        upper.push(...possible);
      }
      const stopped=straight.some(([j,x])=>{
        // A horizontal across the required rung could only arrive after this crossing.
        const board=upper.filter(w=>!cuts(w,j,x));
        return [x-1,x].some(c=>{
          const h=hAt(j,c);
          if(!compatible(board,h)) return false;
          const g=gridOf([...board,h]);
          const down=pathMask(g,0);
          return down[72+guard.col] && down[73+guard.col] && pathMask(g,8)[9*(j-1)+x];
        });
      });
      if(stopped) stats.globallyStopped++;
      else {
        stats.survivors++;
        if(replay) for(const first of [true,false]) {
          const labels=selected.map(w=>w.label);
          const result=tryAttack(labels,first,16,2,pawnTrace);
          stats.calls++;stats.visits+=result.expanded;
          if(result.answer) {
            stats.wins++;
            stats.witness??={files,pivot,first,labels,answer:result.answer};
          }
        }
      }
    }
    function available(w,vleft,hleft) {
      return !blocked[w.index] && (w.horizontal?hleft:vleft)>0 && compatible(selected,w);
    }
    function fill(start,vleft,hleft) {
      if(!vleft && !hleft) {inspect();return;}
      for(let i=start;i<slots.length;i++) {
        const w=slots[i];
        if(!available(w,vleft,hleft)) continue;
        selected.push(w);fill(i+1,vleft-Number(!w.horizontal),hleft-Number(w.horizontal));selected.pop();
      }
    }
    function search(pending,vleft,hleft) {
      stats.nodes++;
      if(!pending){fill(0,vleft,hleft);return;}
      if(bits(pending)>3*vleft+hleft) return;
      const choices=slots.filter(w=>(pending&cover[w.index]) && available(w,vleft,hleft));
      let best;
      for(let i=0;i<constraints.length;i++) if(pending&(1<<i)) {
        const group=choices.filter(w=>cover[w.index]&(1<<i));
        if(!group.length)return;
        if(!best || group.length<best.length)best=group;
      }
      for(const w of best) {
        selected.push(w);
        search(pending&~cover[w.index],vleft-Number(!w.horizontal),hleft-Number(w.horizontal));
        selected.pop();blocked[w.index]=1;
      }
      for(const w of best)blocked[w.index]=0;
    }
    search((1<<constraints.length)-1,nv,5-nv);
  }
  assert.equal(stats.traceLayouts,stats.globallyStopped+stats.survivors);
  console.log(JSON.stringify(stats));
}
