import {readFileSync,writeFileSync} from 'node:fs';
import {walls,gridOf,solve,encode,square,pawnChildren,positionCount,winA,winB} from './02-small-studies.mjs';
const cases=JSON.parse(readFileSync('roof-vc8-first-wall-cut-cases.json','utf8'));
const states=JSON.parse(readFileSync('roof-vc8-first-wall-fixed-states.json','utf8'));
const byName=new Map(states.map(s=>[s.name,s])); const byWall=new Map(walls.map(w=>[w.label,w]));
const cell=s=>(+s[1]-1)*9+s.charCodeAt(0)-97;
const decode=s=>({a:Math.floor(s/162),b:Math.floor(s/2)%81,t:s%2});
const results=[];
for(const c of cases){
 const st=byName.get(c.name); if(!st)throw Error('missing state '+c.name);
 const grid=gridOf(st.layout.map(label=>{const w=byWall.get(label);if(!w)throw Error('bad wall '+label);return w;}));
 const tb=solve(grid),root=encode(cell(st.A),cell(st.B),0);
 if(tb.outcome[root]!==1)throw Error('base table does not prove A win '+c.name);
 const queue=[root],seen=new Set(),rows=[];let pawnEdges=0,passEdges=0;
 while(queue.length){
  const s=queue.shift(); if(s>=positionCount||seen.has(s))continue; seen.add(s);
  const {a,b,t}=decode(s),rank=tb.rank[s];
  if(tb.outcome[s]!==1||!rank)throw Error('not in A attractor '+c.name+'/'+s);
  let action=null,children=[];
  if(t===0){
   const ch=tb.winningMove[s]; if(ch<0)throw Error('missing A move');
   action=ch===winA?'A-wins':square(Math.floor(ch/162));
   if(ch===winB||ch<positionCount&&(tb.outcome[ch]!==1||tb.rank[ch]>=rank))throw Error('bad A rank');
   children=[ch];
  }else{
   pawnChildren(grid,a,b,t,ch=>children.push(ch)); pawnEdges+=children.length;
   const pass=encode(a,b,0); passEdges++;
   if(tb.outcome[pass]!==1||tb.rank[pass]>=rank)throw Error(`pass not rank-decreasing ${c.name}: ${s} -> ${pass}`);
   children.push(pass);
   for(const ch of children)if(ch===winB||ch<positionCount&&(tb.outcome[ch]!==1||tb.rank[ch]>=rank))throw Error('bad B/pass rank');
  }
  for(const ch of children)if(ch<positionCount)queue.push(ch);
  rows.push([[square(a),square(b),'AB'[t]],[0,0],st.layout,rank,action]);
 }
 results.push({name:c.name,initial:[10,10],history:c.history,position:[st.A,st.B,'A'],actualReservesAfterPrefix:[4,4],
   fixedLayout:st.layout,rootRank:tb.rank[root],rows,pawnEdges,passEdges,positions:rows.length});
}
writeFileSync('roof-vc8-hidden-wall-pass-certificates.json',JSON.stringify({model:'A uses only pawn moves. At every B turn, B may make any legal pawn move or pass without changing pawns/layout; this models a B wall only when its placement is outside the certified pawn-edge footprint.',results},null,2)+'\n');
console.log(JSON.stringify(results.map(x=>({name:x.name,rootRank:x.rootRank,positions:x.positions,pawnEdges:x.pawnEdges,passEdges:x.passEdges})),null,2));
