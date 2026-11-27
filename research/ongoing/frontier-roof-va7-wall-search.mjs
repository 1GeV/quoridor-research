import {readFileSync,writeFileSync} from 'node:fs';
import {cell,byLabel,project} from './frontier-adaptive-wall-envelope.mjs';

const cases=JSON.parse(readFileSync('./frontier-roof-va7-wall-cases.json','utf8').replace(/^\uFEFF/,''));
const rows=[], wins=[];
for(const entry of cases){
 const [a,b]=entry.position.slice(0,2).map(cell);
 const layout=entry.history.filter(x=>byLabel.has(x)).map(x=>byLabel.get(x));
 const {visible,...result}=project(layout,a,b,1,0,entry.reserves[1],17,3500);
 rows.push({name:entry.name,win:result.win,nodes:result.nodes,layers:result.layers,hidden:result.hidden,edges:result.edges});
 if(result.win===true) wins.push({...entry,...result,attacker:0,horizon:17,visibleWalls:visible,visible:visible.length});
 if(rows.length%10===0) console.log(JSON.stringify({done:rows.length,total:cases.length,wins:wins.map(x=>x.name)}));
}
writeFileSync('./frontier-roof-va7-wall-search.json',JSON.stringify({cases:rows,wins},null,2)+'\n');
console.log(JSON.stringify({cases:rows.length,wins:wins.map(x=>x.name),capped:rows.filter(x=>x.win===null).length,false:rows.filter(x=>x.win===false).length}));
if(wins.length)writeFileSync('./frontier-roof-va7-wall-certificates.json',JSON.stringify(wins,null,2)+'\n',{flag:'wx'});
