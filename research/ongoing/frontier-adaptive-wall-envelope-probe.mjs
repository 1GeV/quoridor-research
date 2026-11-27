import {readFileSync, writeFileSync} from 'node:fs';
import {project, cell, byLabel} from './frontier-adaptive-wall-envelope.mjs';

const read = f => JSON.parse(readFileSync(new URL(f, import.meta.url), 'utf8').replace(/^\uFEFF/,''));
const frontier = read('frontier-finish-cuts-experiment.json').results;
const route = read('frontier-route-certificate.json').results[0];
const entries = frontier.filter(x => x.initial.every(n => n === 10) && !x.name.includes('mirrored'));
const known = read('frontier-parallel-last-wall-certificates.json').results.filter(x => x.name.includes('Stage 44'));
const results = [];
for (const entry of [...entries, ...known, route]) {
  const [a,b] = entry.position.slice(0,2).map(cell);
  const turn = 'AB'.indexOf(entry.position[2]);
  const layout = entry.history.filter(s => byLabel.has(s)).map(s => byLabel.get(s));
  for (const attacker of entry === route ? [0] : [turn,1-turn]) {
    const horizons = attacker === turn ? [3,5,7,9,11] : [2,4,6,8,10];
    for (const horizon of horizons) {
      const reserve = entry.reserves[1-attacker];
      const {proof, visible, ...result} = project(layout,a,b,turn,attacker,reserve,horizon,12000);
      const data = {name:entry.name, attacker, horizon, ...result, visible:visible.length, rows:proof.length};
      console.log(JSON.stringify(data));
      results.push({...data, initial:entry.initial, history:entry.history, position:entry.position,
        reserves:entry.reserves, visibleWalls:visible, proof});
      if (result.win === true || result.win === null) break;
    }
  }
}
writeFileSync(process.argv[2], JSON.stringify(results) + '\n', {flag:'wx'});
