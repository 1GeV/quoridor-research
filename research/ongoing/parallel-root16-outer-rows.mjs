// A row is visited in just one direction. Keep all locally possible defender
// stops, even ones that might be illegal on the full board.
import {walls,compatible} from './02-small-studies.mjs';
const caches=Array.from({length:9},()=>new Map());
const guardSlots=[walls[118],walls[120]]; // H(d,8), H(e,8)
function localBypass(present, candidate, gap) {
  const parent=Array.from({length:18},(_,i)=>i);
  function root(i){while(parent[i]!==i) i=parent[i]; return i;}
  function join(a,b){parent[root(a)]=root(b);}
  const all=[...present,candidate];
  for(let r=0;r<2;r++) for(let x=0;x<8;x++) {
    if(!all.some(w=>!w.horizontal && w.col===x && Math.abs(2*(gap+r-w.row-1)-1)===1)) join(9*r+x,9*r+x+1);
  }
  for(let x=0;x<9;x++) if(!all.some(w=>w.horizontal && w.row+1===gap && (w.col===x||w.col+1===x))) join(x,x+9);
  return [candidate.col,candidate.col+1].every(x=>root(x)===root(9+x));
}
export function rowOptions(gap,edge,sig,layout) {
  const cache=caches[gap];
  const key=sig*2+Number(edge===8);
  if(cache.has(key)) return cache.get(key);
  const local=layout.filter(w=>w.horizontal ? w.row+1===gap : Math.abs(w.row+1-gap)<=1);
  const guards=gap===8 ? guardSlots.filter(g=>compatible(local.filter(w=>w!==g),g)) : [null];
  const dir=edge===0?-1:1;
  // State = 5 * remaining extra placements + outward displacement from e.
  const table=new Uint16Array(15);
  for(let entry=0;entry<5;entry++) for(let initial=0;initial<=2;initial++) {
    const state=5*initial+entry;
    function visit(step,extra,existing) {
      const x=4+dir*step;
      function after(left,placed) {
        if(!placed.some(w=>w.col===x || w.col+1===x)) table[state]|=1<<(5*left+step);
        if(step<4) visit(step+1,left,placed);
      }
      const first=step===entry;
      if(!first && extra===0) {after(extra,existing);return;}
      const present=[...local,...existing.filter(w=>!local.includes(w))];
      const candidates=[x-1,x].filter(c=>c>=0 && c<8).map(c=>walls[16*(gap-1)+2*c]);
      // Final attacker walls are an overestimate of what exists when trying a
      // stop. An endpoint bypass on this graph forces a placement in reality.
      const forced=candidates.some(w=>compatible(present,w) && localBypass(present,w,gap));
      if(!forced || (!first && gap===2)) after(extra,existing);
      for(const w of candidates) if(compatible(present,w)) after(extra-Number(!first),[...existing,w]);
    }
    for(const g of guards) visit(entry,initial,g?[g]:[]);
  }
  if(cache.size>=2048) cache.clear();
  cache.set(key,table);
  return table;
}
