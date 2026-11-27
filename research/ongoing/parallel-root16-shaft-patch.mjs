// Restricted-family DFS. No external solver run or canonical policy modification.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {walls, compatible, gridOf, pathMask, pawnChildren, positionCount, winA, square} from './02-small-studies.mjs';

const named = new Map(walls.map(w=>[w.label,w]));
const guardSlots = ['Hd8','He8'].map(s=>named.get(s));
const cache = new Map();
function geometry(placed) {
  const key = placed.map(w=>w.index).sort((a,b)=>a-b).join(',');
  if (cache.has(key)) return cache.get(key);
  const grid = gridOf(placed);
  const dist = new Int16Array(81).fill(-1);
  const queue = [];
  for (let c=72;c<81;c++) {dist[c]=0; queue.push(c);}
  for (const c of queue) for (let i=0;i<4;i++) {
    const n=grid[4*c+i];
    if (n>=0 && dist[n]<0) {dist[n]=dist[c]+1;queue.push(n);}
  }
  const g={key,placed,grid,dist,bGoal:pathMask(grid,0)};
  if (cache.size>=1800) cache.clear();
  cache.set(key,g);
  return g;
}
function place(g,w,a,b) {
  if (!compatible(g.placed,w)) return null;
  const next=geometry([...g.placed,w]);
  return next.dist[a]>=0 && next.bGoal[b] ? next : null;
}
function canonical(a,previous,s,turn) {
  const {b,g,guard,highest,extra}=s;
  const rank=1+Math.floor(a/9), file=a%9;
  function installed(w,next,newGuard=guard,spent=0) {
    return [{b,g:next,guard:newGuard,highest:Math.max(highest,rank),extra:extra-spent},w.label];
  }
  if (!guard && turn===1 && a===13 && !g.placed.length) {
    const w=named.get('Hd2'), next=place(g,w,a,b);
    assert(next);
    return installed(w,next);
  }
  if (guard && rank>=2 && rank<=8 &&
      (rank>highest || (rank===highest && a!==previous && extra))) {
    for (const col of [file-1,file]) {
      if (col<0 || col>7) continue;
      const w=walls[16*(rank-1)+2*col], next=place(g,w,a,b);
      if (next) return installed(w,next,guard,Number(rank===highest));
    }
  }
  let keep=guard;
  if (!keep) for (const w of guardSlots) {
    if (g.placed.includes(w)) {keep=w; break;}
    const next=place(g,w,a,b);
    if (next) return installed(w,next,w);
  }
  assert(keep);
  const left=72+keep.col, target=b===left?left+1:left;
  assert([left,left+1].includes(b) && g.grid[4*b+Number(target<b)]===target);
  return [{b:target,g,highest:Math.max(rank,highest),extra,guard:keep},square(target)];
}
function patch(a,s,t,attackerPlaced,side,minTurn) {
  if (!s.guard || attackerPlaced<3 || t<minTurn || a%9!==(side==='a'?0:8)) return null;
  if (s.g.placed.length-attackerPlaced>=10) return null;
  const w=named.get('H'+side+'8'), next=place(s.g,w,a,s.b);
  return next && t+next.dist[a]>16 ? [w.label,next.dist[a]] : null;
}
const initial=()=>({b:76,g:geometry([]),guard:null,highest:1,extra:2});
function search(side,first,minTurn) {
  const fixed=[1,3,5,7].map(j=>named.get('V'+side+j));
  const seen=new Set();
  let visits=0, exits=0;
  function dfs(a,s,remaining,t) {
    const count=remaining.length;
    if (s.g.dist[a]+count>16-t || remaining.some(w=>!compatible(s.g.placed,w))) return null;
    const key=[a,s.b,s.g.key,s.guard?.index,s.highest,s.extra,remaining.map(w=>w.index).join(','),t].join('|');
    if (seen.has(key)) return null;
    seen.add(key); visits++;
    const moves=[];
    pawnChildren(s.g.grid,a,s.b,0,n=>moves.push(n));
    if (!count && moves.includes(winA)) return ['A-wins'];
    const actions=moves.filter(n=>n<positionCount).map(n=>{
      const dest=Math.floor(n/162);
      return [dest,s.g,remaining,square(dest)];
    });
    for (const w of remaining) {
      const next=place(s.g,w,a,s.b);
      if (next) actions.push([a,next,remaining.filter(v=>v!==w),w.label]);
    }
    for (const [dest,g,left,label] of actions) {
      const awaiting={...s,g};
      if (patch(dest,awaiting,t+1,4-left.length,side,minTurn)) {exits++; continue;}
      const [reply,action]=canonical(dest,a,awaiting,t+1);
      const win=dfs(dest,reply,left,t+1);
      if (win) return [label,action,...win];
    }
    return null;
  }
  const answer=dfs(4,first?initial():canonical(4,4,initial(),0)[0],fixed,0);
  return {side,first,minTurn,visits,exits,answer};
}
const recorded=JSON.parse(readFileSync(new URL('./research-root-delay-16-four-1-24-timed.json',import.meta.url))).witness.reply;
function checkRecorded(side) {
  let s=initial(),a=4,attackerPlaced=0;
  let firstSafe;
  for(let t=1;t<=13;t++) {
    const prev=a;
    let move=recorded[2*t-2];
    if(side==='h') move=move.startsWith('V')?'Vh'+move[2]:'ihgfedcba'['abcdefghi'.indexOf(move[0])]+move[1];
    if (move.startsWith('V')) {
      const next=place(s.g,named.get(move),a,s.b);
      assert(next); s={...s,g:next}; attackerPlaced++;
    } else {
      const dest=9*(Number(move[1])-1)+move.charCodeAt(0)-97;
      const options=[];
      pawnChildren(s.g.grid,a,s.b,0,n=>options.push(n));
      assert(options.includes(162*dest+2*s.b+1)); a=dest;
    }
    const safe=patch(a,s,t,attackerPlaced,side,0);
    if(safe && !firstSafe) firstSafe={t,safe};
    if(t===12) {
      const next=place(s.g,named.get('H'+side+'7'),a,s.b);
      assert(next && next.dist[a]===5);
    }
    if(t===13) assert(!safe);
    const [reply,action]=canonical(a,prev,s,t);
    if(side==='a') assert.equal(action,recorded[2*t-1]);
    s=reply;
  }
  console.log('recorded approach',side,firstSafe);
}
export {initial, place, canonical, named};
if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
for(const side of ['a','h']) checkRecorded(side);
const thresholds=process.argv.length>2?process.argv.slice(2).map(Number):[7,8];
for(const minTurn of thresholds) {
  assert(Number.isInteger(minTurn));
  for (const side of ['a','h']) for (const first of [true,false]) {
    const result=search(side,first,minTurn);
    if(minTurn===7) assert.equal(result.answer,null);
    if(minTurn===8) assert(result.answer);
    console.log(JSON.stringify(result));
  }
}
}
