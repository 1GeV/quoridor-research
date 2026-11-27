import {readFileSync,writeFileSync} from 'node:fs';
import {byLabel,project,cell} from './frontier-adaptive-wall-envelope.mjs';
const cases=JSON.parse(readFileSync('roof-vc8-first-wall-cut-cases.json','utf8'));
const states=JSON.parse(readFileSync('roof-vc8-first-wall-fixed-states.json','utf8'));
const c=cases.find(x=>x.name.endsWith('Hc7'));const s=states.find(x=>x.name===c.name);
const placed=s.layout.map(w=>byLabel.get(w));
const rows=[];
for(const [h,cap] of [[13,20000],[15,6000]]){
 const p=project(placed,cell(s.A),cell(s.B),0,0,4,h,cap);
 rows.push({horizon:h,nodeCap:cap,win:p.win,nodes:p.nodes,layers:p.layers,edgeFootprint:p.edges,visibleWallTypes:p.visible,hiddenWallTypes:p.hidden,proofRows:p.proof.length});
}
writeFileSync('roof-vc8-hc7-wall-envelope-probe.json',JSON.stringify({case:c.name,fullHistory:c.history,position:[s.A,s.B,'A'],actualReserves:[4,4],attacker:0,probe:rows,warning:'A projected win would transfer; a false/capped result does not decide the actual full game.'},null,2)+'\n');
console.log(JSON.stringify(rows.map(({visibleWallTypes,hiddenWallTypes,...x})=>x),null,2));
