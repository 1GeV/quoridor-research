import {readFileSync,writeFileSync} from 'node:fs';
import {cell,byLabel,project} from './frontier-adaptive-wall-envelope-attacker.mjs';

const [source,dest,rawH='17',rawCap='8000',mode='',rawLayoutCap='Infinity']=process.argv.slice(2);
const horizon=Number(rawH),cap=Number(rawCap),layoutCap=Number(rawLayoutCap);
const robustHiddenLegality=mode==='robust';
if (mode && !robustHiddenLegality && mode!=='conservative') throw new Error('Unknown solver mode');
const cases=JSON.parse(readFileSync(source,'utf8').replace(/^\uFEFF/,''));
const rows=[];
for(const entry of cases){
 const [a,b]=entry.position.slice(0,2).map(cell);
 const placed=entry.history.filter(x=>byLabel.has(x)).map(x=>byLabel.get(x));
 const attacker=entry.attacker??0;
 const {visible,...r}=project(placed,a,b,entry.position[2]==='A'?0:1,attacker,entry.reserves,horizon,cap,
   {robust:robustHiddenLegality,layoutCap});
 const row={name:entry.name,initial:entry.initial,history:entry.history,position:entry.position,
   reserves:entry.reserves,attacker,horizon,robustHiddenLegality,win:r.win,nodes:r.nodes,layers:r.layers,
   edges:r.edges,hidden:r.hidden,visible:visible.length,visibleWalls:visible,proof:r.proof};
 rows.push(row);
 console.log(JSON.stringify({name:entry.name,win:r.win,nodes:r.nodes,layers:r.layers,proof:r.proof.length}));
}
writeFileSync(dest,JSON.stringify({results:rows},null,2)+'\n');
