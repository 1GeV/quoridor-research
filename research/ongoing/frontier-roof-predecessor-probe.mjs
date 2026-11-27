import {readFileSync,writeFileSync} from 'node:fs';
import {byLabel,cell,project} from './frontier-adaptive-wall-envelope.mjs';

const [source,dest] = process.argv.slice(2);
const cases = JSON.parse(readFileSync(source,'utf8').replace(/^\uFEFF/,''));
const results = [];
for (const entry of cases) {
  const [a,b] = entry.position.slice(0,2).map(cell);
  const layout = entry.history.filter(x => byLabel.has(x)).map(x=>byLabel.get(x));
  const attempts = [];
  let verifiedCandidate = null;
  for (const horizon of [1,3,5,7]) {
    const {visible,...r} = project(layout,a,b,0,0,entry.reserves[1],horizon,900);
    attempts.push({horizon,win:r.win,nodes:r.nodes,layers:r.layers,hidden:r.hidden});
    if (r.win === true) {
      verifiedCandidate = {...entry,...r,attacker:0,horizon,visibleWalls:visible,visible:visible.length};
      break;
    }
    if (r.win === null) break;
  }
  results.push({name:entry.name,attempts,verifiedCandidate});
}
writeFileSync(dest,JSON.stringify(results)+'\n',{flag:'wx'});
console.log(JSON.stringify({
  total: results.length,
  byHorizon: Object.fromEntries([1,3,5,7].map(h=>[h,results.filter(x=>x.verifiedCandidate?.horizon===h).length])),
  open: results.filter(x=>!x.verifiedCandidate).map(x=>x.name),
  proofRows: results.reduce((n,x)=>n+(x.verifiedCandidate?.proof.length??0),0)
}));
