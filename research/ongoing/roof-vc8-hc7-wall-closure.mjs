import {readFileSync,writeFileSync} from 'node:fs';
import {walls,compatible,gridOf,solve,encode,pawnChildren,pathMask,square,positionCount,winA,winB} from './02-small-studies.mjs';
const caseName='Vc8-first-cut-Hc7',layoutCap=4000,stateCap=60000;
const c=JSON.parse(readFileSync('roof-vc8-first-wall-cut-cases.json','utf8')).find(x=>x.name===caseName);
const st=JSON.parse(readFileSync('roof-vc8-first-wall-fixed-states.json','utf8')).find(x=>x.name===caseName);
const byWall=new Map(walls.map(w=>[w.label,w])),byIndex=new Map(walls.map(w=>[w.index,w]));
const cell=s=>(+s[1]-1)*9+s.charCodeAt(0)-97,dec=s=>({a:Math.floor(s/162),b:Math.floor(s/2)%81,t:s%2});
const tableCache=new Map(),memo=new Map(),policy=new Map();let states=0,firstFailure=null;
function key(a,b,t,k,ids){return `${a}/${b}/${t}/${k}/${ids.join(',')}`;}
function getTable(ids){const k=ids.join(',');if(!tableCache.has(k)){if(tableCache.size>=layoutCap)throw Object.assign(Error('layout cap'),{tag:'CAP'});tableCache.set(k,solve(gridOf(ids.map(i=>byIndex.get(i)))));}return tableCache.get(k);}
function routeLegal(ids,w,a,b){if(!compatible(ids.map(i=>byIndex.get(i)),w))return false;const after=[...ids,w.index].sort((x,y)=>x-y),g=gridOf(after.map(i=>byIndex.get(i)));return !!pathMask(g,8)[a]&&!!pathMask(g,0)[b];}
function visit(a,b,t,k,ids){
 const id=key(a,b,t,k,ids);if(memo.has(id))return memo.get(id);
 if(++states>stateCap)throw Object.assign(Error('state cap'),{tag:'CAP'});
 const tb=getTable(ids),s=encode(a,b,t),rank=tb.rank[s];
 if(tb.outcome[s]!==1||rank<=0){firstFailure={kind:'fixed-board-tablebase-not-A-win',state:[square(a),square(b),'AB'[t]],Bwalls:k,layout:ids.map(i=>byIndex.get(i).label),outcome:['draw','A','B'][tb.outcome[s]],tableRank:rank};memo.set(id,false);return false;}
 if(t===0){
  const ch=tb.winningMove[s];if(ch<0){firstFailure={kind:'missing-A-pawn-policy',state:[square(a),square(b),'A']};memo.set(id,false);return false;}
  const act=ch===winA?'A-wins':square(Math.floor(ch/162));policy.set(id,act);
  if(ch===winB||ch<positionCount&&(tb.outcome[ch]!==1||tb.rank[ch]>=rank)){firstFailure={kind:'bad-A-tablebase-rank',state:[square(a),square(b),'A'],tableRank:rank};memo.set(id,false);return false;}
  if(ch===winA){memo.set(id,true);return true;}
  const z=dec(ch),ok=visit(z.a,z.b,z.t,k,ids);memo.set(id,ok);return ok;
 }
 policy.set(id,null);
 const grid=gridOf(ids.map(i=>byIndex.get(i))),pawn=[];pawnChildren(grid,a,b,t,ch=>pawn.push(ch));
 for(const ch of pawn){
  if(ch===winB){firstFailure={kind:'B-pawn-wins',state:[square(a),square(b),'B']};memo.set(id,false);return false;}
  if(ch<positionCount){const z=dec(ch);if(!visit(z.a,z.b,z.t,k,ids)){memo.set(id,false);return false;}}
 }
 if(k>0){
  for(const w of walls){if(!routeLegal(ids,w,a,b))continue;const next=[...ids,w.index].sort((x,y)=>x-y),child=encode(a,b,0),nextTb=getTable(next);
   if(nextTb.outcome[child]!==1){firstFailure={kind:'wall-child-not-A-pawn-win',state:[square(a),square(b),'B'],wall:w.label,Bwalls:k,childOutcome:['draw','A','B'][nextTb.outcome[child]],childTableRank:nextTb.rank[child],layout:ids.map(i=>byIndex.get(i).label)};memo.set(id,false);return false;}
   if(!visit(a,b,0,k-1,next)){memo.set(id,false);return false;}
  }
 }
 memo.set(id,true);return true;
}
const ids=st.layout.map(x=>byWall.get(x).index).sort((a,b)=>a-b),root={a:cell(st.A),b:cell(st.B),t:0,k:4,ids};
let status,capError=null;try{status=visit(root.a,root.b,root.t,root.k,ids)?'closed':'open';}catch(e){if(e.tag==='CAP'){status='capped';capError=e.message;}else throw e;}
let proof=[];
if(status==='closed'){
 const seen=new Set(),todo=[root];let maxRank=0;
 while(todo.length){const z=todo.pop(),id=key(z.a,z.b,z.t,z.k,z.ids);if(seen.has(id))continue;seen.add(id);const tb=getTable(z.ids),s=encode(z.a,z.b,z.t),r=tb.rank[s];maxRank=Math.max(maxRank,r);
  proof.push([[square(z.a),square(z.b),'AB'[z.t]],[4,z.k],z.ids.map(i=>byIndex.get(i).label),0,policy.get(id)??null]);
  if(z.t===0){const ch=tb.winningMove[s];if(ch<positionCount){const q=dec(ch);todo.push({...q,k:z.k,ids:z.ids});}}
  else{const children=[];pawnChildren(gridOf(z.ids.map(i=>byIndex.get(i))),z.a,z.b,z.t,ch=>children.push(ch));for(const ch of children)if(ch<positionCount){const q=dec(ch);todo.push({...q,k:z.k,ids:z.ids});}
   if(z.k>0)for(const w of walls)if(routeLegal(z.ids,w,z.a,z.b))todo.push({a:z.a,b:z.b,t:0,k:z.k-1,ids:[...z.ids,w.index].sort((x,y)=>x-y)});
  }
 }
 const C=maxRank;
 proof=proof.map(row=>{const stock=row[1],state=row[0],lay=row[2],t=state[2]==='A'?0:1;const idsHere=lay.map(w=>byWall.get(w).index).sort((a,b)=>a-b);const tb=getTable(idsHere);const rank=tb.rank[encode(cell(state[0]),cell(state[1]),t)];return [state,stock,lay,rank+C*stock[1],row[4]];});
}
const output={case:caseName,initial:[10,10],history:c.history,position:[st.A,st.B,'A'],reservesAfterPrefix:[4,4],strategy:'A uses only the fixed-layout pawn-tablebase move. At every B node cover all pawn moves and every legal route-preserving wall. A wall child must remain A-winning in the new fixed-layout pawn-only tablebase; global certificate rank is tableRank + C*remainingBwalls.',status,layoutCap,stateCap,layouts:tableCache.size,expandedStates:states,firstFailure,cap:capError};
if(status==='closed'){output.tablebaseRankScale=C;output.rows=proof;output.certificateRank=proof[0][3];}
writeFileSync('roof-vc8-hc7-wall-closure-result.json',JSON.stringify(output,null,2)+'\n');console.log(JSON.stringify({...output,rows:status==='closed'?`<${proof.length} rows>`:undefined},null,2));


