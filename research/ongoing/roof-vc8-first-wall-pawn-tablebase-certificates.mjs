import {readFileSync, writeFileSync} from 'node:fs';
import {walls, gridOf, solve, encode, square, pawnChildren, positionCount, winA, winB} from './02-small-studies.mjs';
const cases = JSON.parse(readFileSync('roof-vc8-first-wall-cut-cases.json','utf8'));
const states = JSON.parse(readFileSync('roof-vc8-first-wall-fixed-states.json','utf8'));
const byName = new Map(states.map(s => [s.name,s]));
const byWall = new Map(walls.map(w => [w.label,w]));
const cell = s => (Number(s[1])-1)*9+s.charCodeAt(0)-97;
function decode(s) {
  return {a:Math.floor(s/(2*81)), b:Math.floor(s/2)%81, turn:s%2};
}
const results=[];
for (const c of cases) {
  const st=byName.get(c.name); if(!st) throw Error('missing board '+c.name);
  const placed=st.layout.map(n=>{const w=byWall.get(n);if(!w)throw Error('unknown wall '+n);return w;});
  const grid=gridOf(placed), tb=solve(grid), root=encode(cell(st.A),cell(st.B),0);
  if(tb.outcome[root]!==1) throw Error('A is not tablebase winner in '+c.name);
  const rows=[], seen=new Set(), queue=[root];
  while(queue.length) {
    const s=queue.shift(); if(s>=positionCount||seen.has(s))continue; seen.add(s);
    const {a,b,turn}=decode(s), rank=tb.rank[s];
    if(!rank) throw Error('missing positive rank '+c.name+'/'+s);
    let action=null, children=[];
    if(turn===0) {
      const child=tb.winningMove[s]; if(child<0)throw Error('missing A table move');
      action=child===winA?'A-wins':square(Math.floor(child/(2*81)));
      if(child!==winA && tb.outcome[child]!==1)throw Error('wrong A child');
      children=[child];
    } else {
      pawnChildren(grid,a,b,turn,child=>children.push(child));
      if(children.some(child=>child===winB))throw Error('B immediate win in A attractor');
    }
    for(const child of children) if(child<positionCount) queue.push(child);
    rows.push([[square(a),square(b),'AB'[turn]],[0,0],st.layout,rank,action]);
  }
  results.push({name:c.name,initial:[10,10],history:c.history,
    position:[st.A,st.B,'A'],actual_reserves_after_prefix:[4,4],
    restricted_game:'same fixed wall layout, both sides restricted to pawn moves (equivalently no usable wall actions)',
    answer:{winner:'A',rank:tb.rank[root],rows}});
}
writeFileSync('roof-vc8-first-wall-pawn-tablebase-certificates.json',JSON.stringify({model:'Pawn-only game on the exact fixed board after each named first B route-cutting wall. A and B wall actions are both disabled; actual full-game reserves at each prefix are recorded separately.',results},null,2)+'\n');
console.log(JSON.stringify(results.map(x=>({name:x.name,rank:x.answer.rank,certificateRows:x.answer.rows.length})),null,2));
