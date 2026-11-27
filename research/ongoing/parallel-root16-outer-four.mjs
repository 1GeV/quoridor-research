import assert from 'node:assert/strict';
import {appendFileSync,writeFileSync,readFileSync} from 'node:fs';
import {compatible,walls,square,pawnChildren,winA,positionCount} from './02-small-studies.mjs';
import {stopsStraightCrossing} from './research-root-timed-stops.mjs';
import {initial,place,canonical,named} from './parallel-root16-shaft-patch.mjs';
import {rowOptions} from './parallel-root16-outer-rows.mjs';
import {continuation} from './parallel-root16-outer-policy.mjs';

const [lo,hi]= (process.argv[2] || '0:125').split(':').map(Number);
assert(0<=lo && lo<hi && hi<=125);
const original=process.argv.includes('--original');
const instantAll=process.argv.includes('--instant-all');
const strict=process.argv.includes('--strict');
const depthLimit=Number((process.argv.find(x=>x.startsWith('--depth=')) ?? '--depth=3').slice(8));
assert([1,2,3].includes(depthLimit));
const census=process.argv.includes('--census');
const winnersFile=new URL('./parallel-root16-outer-canonical-'+lo+'-'+hi+'.jsonl',import.meta.url);
if(census) writeFileSync(winnersFile,'');
const stopCache=Array.from({length:9},()=>new Map());
const signature=walls.map(w=>Array.from({length:9},(_,j)=>{
  const offset=w.row+1-j;
  if(w.horizontal) return offset===0 ? 1<<w.col : 0;
  return Math.abs(offset)<=1 ? 1<<(8*(offset+2)+w.col) : 0;
}));
const conflict=walls.map(w=>walls.map(v=>!compatible([w],v)));
const stats={range:[lo,hi],original,instantAll,strict,depthLimit,layouts:0,sideLayouts:0,rowSurvivors:0,orders:0,canonicalWins:0,states:0,patchExits:0,witness:null};
const chosen=[];
const stop=new Uint16Array(9);
const bit=(f)=>1<<f;
function mask(j,bits) {
  if(!bits) return 511;
  const cache=stopCache[j];
  if(cache.has(bits)) return cache.get(bits);
  let value=0;
  for(let x=0;x<9;x++) if(stopsStraightCrossing(chosen,j,x)) value|=bit(x);
  if(cache.size>=4096) cache.clear();
  cache.set(bits,value);
  return value;
}
function cap(a,s,t,used,edge) {
  if(!s.guard || s.g.placed.length-used>=10) return false;
  if(instantAll) return walls.some(w=>{
    const g=place(s.g,w,a,s.b);
    return g && t+g.dist[a]>16;
  });
  if(!original) return continuation(a,s,t,used,edge,depthLimit);
  if(original && (a%9!==edge || t<7 || used<3)) return false;
  const rank=1+Math.floor(a/9),anchor=edge===0?'a':'h';
  for(let j=8;j>=(original?8:rank);j--) {
    const g=place(s.g,named.get('H'+anchor+j),a,s.b);
    if(g && (t+g.dist[a]>16 || (!original && t+g.dist[a]===16 && used<4))) return true;
  }
  return false;
}
function search(edge,good,first,patched) {
  const seen=new Set(), dir=edge===0?-1:1;
  function dfs(a,s,left,t) {
    const x=a%9,j=1+Math.floor(a/9);
    // good[j+1] lists possible crossing files at the CURRENT gap before a
    // relaxed suffix. Current gap's first stop already occurred.
    const future=good[j+1];
    if(!(future & (dir===-1 ? (1<<(x+1))-1 : 511<<x))) return null;
    if(s.g.dist[a]+left.length>16-t || left.some(w=>!compatible(s.g.placed,w))) return null;
    if(j===8 && x===edge && !left.length && s.g.grid[a*4+2]>=0) return [square(a+9)];
    const key=[a,s.b,s.g.key,s.guard?.index,s.highest,s.extra,t,left.map(w=>w.index)].join('/');
    if(seen.has(key)) return null;
    stats.states++;
    function child(dest,g,rem,label) {
      const awaiting={...s,g};
      const [reply,move]=canonical(dest,a,awaiting,t+1);
      const win=dfs(dest,reply,rem,t+1);
      if(win && patched && cap(dest,awaiting,t+1,4-rem.length,edge)) {stats.patchExits++; return null;}
      return win?[label,move,...win]:null;
    }
    if(j<8 && (future&bit(x)) && s.g.grid[a*4+2]>=0) {
      const win=child(a+9,s.g,left,square(a+9)); if(win) return win;
    }
    if(x!==edge && s.g.grid[a*4+Number(dir===-1)]>=0) {
      const win=child(a+dir,s.g,left,square(a+dir)); if(win) return win;
    }
    for(const w of left) {
      const g=place(s.g,w,a,s.b);
      if(g) {const win=child(a,g,left.filter(v=>v!==w),w.label); if(win) return win;}
    }
    seen.add(key); // Cache exhausted negatives only. A parent can cut a positive child.
    return null;
  }
  const s=initial();
  return dfs(4,first?s:canonical(4,4,s,0)[0],chosen,0);
}
function inspect() {
  stats.layouts++;
  const [a,b,c,d]=chosen.map(w=>signature[w.index]);
  for(let j=2;j<=8;j++) stop[j]=mask(j,a[j]|b[j]|c[j]|d[j]);
  for(const edge of [0,8]) {
    const dir=edge===0?-1:1;
    const good=new Uint16Array(10);
    good[9]=bit(edge);
    for(let j=8;j>=1;j--) {
      let outward=false;
      for(let x=edge;x!==4-dir;x-=dir) {
        if(outward || ((good[j+1]&bit(x)) && !(stop[j]&bit(x)))) good[j]|=bit(x);
        if(good[j+1]&bit(x)) outward=true;
      }
      if(!good[j]) break;
    }
    if(!(good[1]&bit(4))) continue;
    stats.sideLayouts++;
    let states=31<<10; // rank 1 can use zero through four lateral steps
    for(let j=2;j<=8 && states;j++) {
      const table=rowOptions(j,edge,a[j]|b[j]|c[j]|d[j],chosen);
      let outputs=0;
      while(states) {
        const lowest=states & -states;
        outputs|=table[31-Math.clz32(lowest)];
        states^=lowest;
      }
      states=outputs;
    }
    if(!(states & ((1<<4)|(1<<9)|(1<<14)))) continue;
    stats.rowSurvivors++;
    for(const first of [true,false]) {
      stats.orders++;
      if(!search(edge,good,first,false)) continue;
      stats.canonicalWins++;
      if(census) {
        appendFileSync(winnersFile,JSON.stringify({edge,first,walls:chosen.map(w=>w.label)})+'\n');
        continue;
      }
      const answer=search(edge,good,first,true);
      if(answer) {
        stats.witness={edge,first,labels:chosen.map(w=>w.label),answer}; return;
      }
    }
  }
}
function enumerate(start) {
  if(chosen.length===4) return inspect();
  for(let i=start;i<=128-(4-chosen.length) && !stats.witness;i++) {
    if(chosen.some(w=>conflict[w.index][i])) continue;
    chosen.push(walls[i]); enumerate(i+1);chosen.pop();
  }
}
const only=process.argv.find(arg=>arg.startsWith('--only='));
const retained=process.argv.includes('--retained');
const example=process.argv.includes('--example') || process.argv.includes('--example-instant');
if(example) {
  const name=process.argv.includes('--example-instant')?'instant':'original';
  const data=JSON.parse(readFileSync(new URL('./parallel-root16-outer-'+name+'.json',import.meta.url),'utf8').replace(/^\uFEFF/,'')).witness;
  let a=4,s=initial(),used=0;
  assert(data.first);
  for(let t=1;2*t-2<data.answer.length-1;t++) {
    const label=data.answer[2*t-2], prev=a;
    if(named.has(label)) {
      const g=place(s.g,named.get(label),a,s.b);assert(g);s={...s,g};used++;
    } else a=9*(Number(label[1])-1)+label.charCodeAt(0)-97;
    if(s.guard) {
      const action=continuation(a,s,t,used,data.edge,depthLimit);
      if(action) {
        const next=action==='shuttle'?null:place(s.g,named.get(action),a,s.b);
        const actions={};
        function count(dest,g,spent) {
          const answer=continuation(dest,{...s,g},t+1,spent,data.edge,depthLimit-1);
          assert(answer);
          actions[answer]=(actions[answer]??0)+1;
        }
        if(next) {
          pawnChildren(next.grid,a,s.b,0,child=>{
            assert(child<positionCount);
            count(Math.floor(child/162),next,used);
          });
          for(const w of walls) {
            const g=place(next,w,a,s.b);
            if(g) count(a,g,used+1);
          }
        }
        console.log(JSON.stringify({t,attacker:label,defender:square(s.b),action,wallCount:used,pawn:square(a),nextActions:actions}));
        break;
      }
    }
    const [next,action]=canonical(a,prev,s,t);
    assert.equal(action,data.answer[2*t-1]);s=next;
  }
}
if(retained) {
  const unique=new Set(readFileSync(winnersFile,'utf8').trim().split('\n').filter(Boolean).map(line=>JSON.parse(line).walls.join(',')));
  for(const labels of unique) {
    chosen.splice(0,4,...labels.split(',').map(label=>named.get(label)));
    inspect(); if(stats.witness) break;
  }
}
if(only) {
  chosen.push(...only.slice(7).split(',').map(label=>named.get(label)));
  assert.equal(chosen.length,4); inspect();
}
for(let i=lo;!only && !retained && !example && i<hi && !stats.witness;i++) {
  chosen.push(walls[i]);enumerate(i+1);chosen.pop();
  if((i+1)%8===0) console.error('completed first indices through',i);
}
console.log(JSON.stringify(stats));
