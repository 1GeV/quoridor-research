import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { State } from "./pages/rules.js";
import { positionKey } from "./pages/detour.js";

const here = path.dirname(fileURLToPath(import.meta.url));
const archive = path.resolve(here, "../..");
const output = process.argv[2];
assert.ok(output, "Usage: node verify-openings.mjs NEW_REPORT.json");
const hash = bytes => createHash("sha256").update(bytes).digest("hex");
const parse = bytes => JSON.parse(bytes.toString("utf8").replace(/^\uFEFF/, ""));
const openingBytes = readFileSync(path.join(here, "openings.json"));
const frozen = parse(openingBytes);
assert.equal(hash(readFileSync(path.join(here,"pages","rules.js"))), frozen.rulesSha256);
const excluded = new Set();
const oldIds = new Set();
const counts = {oldOpeningEntries:0, developmentTraces:0, developmentPositions:0};

function symmetry(state) {
  const reflectCell = i => Math.floor(i/9)*9 + 8-i%9;
  const reflectWall = i => Math.floor(i/8)*8 + 7-i%8;
  const mirrored = new State(state.pos.map(reflectCell), state.walls,
    state.hw.map((_,i) => state.hw[reflectWall(i)]),
    state.vw.map((_,i) => state.vw[reflectWall(i)]), state.turn);
  const rotate = s => new State([80-s.pos[1],80-s.pos[0]],[...s.walls].reverse(),
    s.hw.slice().reverse(),s.vw.slice().reverse(),1-s.turn);
  return [state,mirrored,rotate(state),rotate(mirrored)].map(positionKey).sort()[0];
}
function replay(moves, tag, observe = () => {}) {
  let state = State.new();
  for (const action of moves) {
    assert.ok(!state.terminal && state.legal().includes(action),tag+" at "+state.ply);
    state = state.doAction(action);
    observe(state);
  }
  return state;
}
function excludeTrace(moves, tag) {
  counts.developmentTraces++;
  replay(moves,tag,state => {
    counts.developmentPositions++;
    excluded.add(symmetry(state));
  });
}
for (const [name,digest] of Object.entries(frozen.inputs)) {
  const file = path.resolve(archive,name);
  assert.ok(file.startsWith(archive+path.sep));
  const bytes = readFileSync(file);
  assert.equal(hash(bytes),digest,name);
  if (name.endsWith(".jsonl")) {
    for (const line of bytes.toString("utf8").trim().split(/\r?\n/).filter(Boolean)) {
      const {moves} = JSON.parse(line);
      if (Array.isArray(moves)) excludeTrace(moves,name);
    }
    continue;
  }
  const document = parse(bytes);
  if (name.endsWith("/historical-losses.json")) {
    for (const record of document.results) excludeTrace(record.history,name);
  } else if (name.endsWith("/web-cutoff-results.json")) {
    for (const fixture of document.fixtures) excludeTrace(fixture.moves,name);
  } else if (Array.isArray(document.moves)) {
    excludeTrace(document.moves,name);
  } else {
    for (const fixture of Object.values(document.schedule ?? {}).flat()) {
      if (!Array.isArray(fixture?.moves)) continue;
      counts.oldOpeningEntries++;
      if (Number.isSafeInteger(fixture.id)) oldIds.add(fixture.id);
      excluded.add(symmetry(replay(fixture.moves,name)));
    }
  }
}
const first = frozen.schedule.first, reserve = frozen.schedule.reserve;
assert.deepEqual([first.length,reserve.length],[3,3]);
const newPositions = new Set();
for (const {id,moves} of [...first,...reserve]) {
  assert.ok(!oldIds.has(id));
  const state = replay(moves,"frozen opening "+id);
  assert.ok(!state.terminal && state.turn === 0);
  const key = symmetry(state);
  assert.ok(!excluded.has(key),"Archived position collision "+id);
  assert.ok(!newPositions.has(key),"Frozen position collision "+id);
  newPositions.add(key);
}
const reproduced = {...counts,distinctExcludedPositions:excluded.size,openingCount:newPositions.size};
assert.deepEqual(reproduced,frozen.counts);
const report = {openingsSha256:hash(openingBytes),archiveInputsVerified:Object.keys(frozen.inputs).length,
  ...reproduced,collisions:0,first:first.map(x=>x.id),reserve:reserve.map(x=>x.id)};
writeFileSync(output,JSON.stringify(report,null,2)+"\n",{flag:"wx"});
console.log(JSON.stringify(report));

