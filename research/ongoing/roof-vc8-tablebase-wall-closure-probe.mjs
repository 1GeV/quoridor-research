import {readFileSync,writeFileSync} from 'node:fs';
import {walls,compatible,gridOf,solve,encode,pawnChildren,pathMask,square,positionCount,winA,winB} from './02-small-studies.mjs';
const name='Vc8-first-cut-Hc7';
const c=JSON.parse(readFileSync('roof-vc8-first-wall-cut-cases.json','utf8')).find(x=>x.name===name);
const st=JSON.parse(readFileSync('roof-vc8-first-wall-fixed-states.json','utf8')).find(x=>x.name===name);
const byWall=new Map(walls.map(w=>[w.label,w])),byIndex=new Map(walls.map(w=>[w.index,w]));
const cell=s=>(+s[1]-1)*9+s.charCodeAt(0)-97, dec=s=>({a:Math.floor(s/162),b:Math.floor(s/2)%81,t:s%2});
const layoutCap=500,nodeCap=20000,tables=new Map(),memo=new Map();let expanded=0,fail=null;
function table(ids){const key=ids.join(',');if(!tables.has(key)){if(tables.size>=layoutCap)throw Object.assign(Error('layout cap'),{tag:'CAP'});tables.set(key,solve(gridOf(ids.map(i=>byIndex.get(i)))));}return tables.get(key);}
function wallLabels(ids){return ids.map(i=>byIndex.get(i).label);}
function legalWall(ids,w,a,b){
 const placed=ids.map(i=>byIndex.get(i));if(!compatible(placed,w))return false;
 const trial=[...ids,w.index].sort((x,y)=>x-y);const g=gridOf(trial.map(i=>byIndex.get(i)));
 return !!pathMask(g,8)[a]&&!!pathMask(g,0)[b];
}
function visit(a,b,t,bStock,ids){
 if(fail)return false;
 const tb=table(ids),s=encode(a,b,t),rank=tb.rank[s];
 if(tb.outcome[s]!==1||rank<=0){fail={kind:'fixed-board-not-A-win',state:[square(a),square(b),'AB'[t]],bStock,walls:wallLabels(ids),outcome:['draw','A','B'][tb.outcome[s]],rank};return false;}
 const key=[a,b,t,bStock,ids.join(',')].join(':');if(memo.has(key))return memo.get(key);
 if(++expanded>nodeCap)throw Object.assign(Error('state cap'),{tag:'CAP'});
 if(t===0){
   const child=tb.winningMove[s];if(child<0){fail={kind:'missing-tablebase-policy',state:[square(a),square(b),'A'],walls:wallLabels(ids)};return false;}
   if(child===winA){memo.set(key,true);return true;}
   if(child>=positionCount||tb.outcome[child]!==1||tb.rank[child]>=rank){fail={kind:'A-rank-not-decreasing',state:[square(a),square(b),'A'],rank};return false;}
   const {a:na,b:nb,t:nt}=dec(child);const ok=visit(na,nb,nt,bStock,ids);if(ok)memo.set(key,true);return ok;
 }
 const children=[];pawnChildren(gridOf(ids.map(i=>byIndex.get(i))),a,b,t,ch=>children.push(ch));
 for(const ch of children){
   if(ch===winB||ch<positionCount&&(tb.outcome[ch]!==1||tb.rank[ch]>=rank)){fail={kind:'B-pawn-branch-not-decreasing',state:[square(a),square(b),'B'],rank,child:ch};return false;}
   if(ch<positionCount){const z=dec(ch);if(!visit(z.a,z.b,z.t,bStock,ids))return false;}
 }
 if(bStock>0){
   const placed=ids.map(i=>byIndex.get(i));
   for(const w of walls){if(!legalWall(ids,w,a,b))continue;
     const next=[...ids,w.index].sort((x,y)=>x-y),childTb=table(next),child=encode(a,b,0),childRank=childTb.rank[child];
     if(childTb.outcome[child]!==1||childRank>=rank){fail={kind:'wall-breaks-tablebase-rank',state:[square(a),square(b),'B'],rank,wall:w.label,childOutcome:['draw','A','B'][childTb.outcome[child]],childRank,bStock,walls:wallLabels(ids)};return false;}
     if(!visit(a,b,0,bStock-1,next))return false;
   }
 }
 memo.set(key,true);return true;
}
const ids=st.layout.map(x=>byWall.get(x).index).sort((a,b)=>a-b);
let status,err=null;try{status=visit(cell(st.A),cell(st.B),0,4,ids)?'closed':'open';}catch(e){if(e.tag==='CAP'){status='capped';err=e.message;}else throw e;}
const out={case:name,history:c.history,root:[st.A,st.B,'A'],actualReserves:[4,4],testedPolicy:'A follows a fixed-board pawn-tablebase winning move; B may make every pawn move or legal route-preserving wall; a wall branch is accepted only if the post-wall A-turn tablebase win has strictly smaller rank.',status,expanded,layouts:tables.size,layoutCap,nodeCap,firstFailure:fail,cap:err};
writeFileSync('roof-vc8-hc7-tablebase-wall-closure-probe.json',JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(out,null,2));

