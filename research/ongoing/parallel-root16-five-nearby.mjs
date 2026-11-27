// Bounded stop searches around the edge-file counterexamples. A non-null
// answer is under the canonical policy. Exhaustion here covers only the seeds.
import {readFileSync} from 'node:fs';
import {compatible,walls} from './02-small-studies.mjs';
import {tryAttack} from './research-root-delay-14-exact.mjs';
const rows=readFileSync(new URL('./parallel-root16-outer-canonical-0-125.jsonl',import.meta.url),'utf8')
  .trim().split(/\r?\n/).map(line=>JSON.parse(line));
const named=new Map(walls.map(w=>[w.label,w]));
for(const nv of [4,5]){
  const tested=new Set();
  let calls=0,visits=0,witness=null;
  outer:for(const row of rows.filter(r=>r.first)) {
    const seed=row.walls.map(label=>named.get(label));
    for(const w of walls) {
      if(!compatible(seed,w)) continue;
      const layout=[...seed,w].sort((a,b)=>a.index-b.index);
      if(layout.filter(v=>!v.horizontal).length!==nv)continue;
      const labels=layout.map(v=>v.label),key=labels.join(',');
      if(tested.has(key))continue;
      tested.add(key);
      for(const first of [true,false]) {
        const run=tryAttack(labels,first,16,2);
        visits+=run.expanded;calls++;
        if(run.answer) {witness={first,labels,history:run.answer};break outer;}
      }
      if(tested.size>=1000)break outer;
    }
  }
  console.log(JSON.stringify({nv,layouts:tested.size,calls,visits,witness}));
}
