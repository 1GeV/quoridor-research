import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {byLabel, cell, project} from './frontier-adaptive-wall-envelope.mjs';

const history = ['Hc6','Hf6','Hc7','Hf7','Hc8','Hf8',
 'e2','f9','e3','g9','e4','h9','e5','i9','e6'];
const attacker = 0, horizon = 6, reserves = [7,7], initial = [10,10];
const position = ['e6','i9','B'];
const placed = history.filter(s => byLabel.has(s)).map(s => byLabel.get(s));
const {visible, ...result} = project(placed,cell(position[0]),cell(position[1]),
  1,attacker,reserves[1],horizon,16000);
assert.equal(result.win,true);
const fixture = {name:'Full-stock protected three-step race, defender to move',
  attacker,horizon,reserves,initial,position,history,visibleWalls:visible,
  visible:visible.length,...result};
writeFileSync(process.argv[2], JSON.stringify([fixture])+'\n',{flag:'wx'});
console.log(JSON.stringify({...fixture,proof:undefined,rows:result.proof.length}));
