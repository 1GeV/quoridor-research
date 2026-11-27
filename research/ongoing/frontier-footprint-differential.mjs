import {writeFileSync} from 'node:fs';
import {cell,byLabel,footprint} from './frontier-adaptive-wall-envelope-attacker.mjs';
import {gridOf} from './02-small-studies.mjs';

const fixtures=[
  {name:'vertical contact straight jump open',walls:[],a:'e4',b:'e5',turn:0,horizon:8},
  {name:'vertical contact straight blocked enables diagonal',walls:['Hd5'],a:'e4',b:'e5',turn:0,horizon:8},
  {name:'horizontal contact straight jump open',walls:[],a:'e4',b:'f4',turn:0,horizon:8},
  {name:'horizontal contact straight blocked enables diagonal',walls:['Vf3'],a:'e4',b:'f4',turn:0,horizon:8},
  {name:'noncontact cross-board traces',walls:['Hc3','Vf5'],a:'b2',b:'h8',turn:1,horizon:10},
  {name:'contact after local walls',walls:['Hc4','Hf4','Vf4'],a:'e4',b:'e5',turn:0,horizon:7},
];

const output=fixtures.map(f=>{
  const placed=f.walls.map(w=>byLabel.get(w));
  const edges=[...footprint(gridOf(placed),cell(f.a),cell(f.b),f.turn,f.horizon)]
    .sort((a,b)=>a-b).map(key=>[Math.floor(key/81),key%81]);
  return {...f,edges};
});
writeFileSync(new URL('./frontier-footprint-differential.json',import.meta.url),
  JSON.stringify(output,null,2)+'\n');
console.log(JSON.stringify({fixtures:output.length,edgeCounts:output.map(x=>x.edges.length)}));
