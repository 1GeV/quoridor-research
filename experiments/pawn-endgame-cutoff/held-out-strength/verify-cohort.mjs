import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { State } from "./pages/rules.js";
import { positionKey } from "./pages/detour.js";
import { provePawnOnlyWin } from "../proof-only.js";

const here = path.dirname(fileURLToPath(import.meta.url));
const archive = path.resolve(here,"../..");
const [directory, output] = process.argv.slice(2);
assert.ok(directory && output,"Usage: node verify-cohort.mjs RUN_DIRECTORY NEW_EVIDENCE.json");
const read = f => JSON.parse(readFileSync(f,"utf8").replace(/^\uFEFF/,""));
const hash = f => createHash("sha256").update(readFileSync(f)).digest("hex");
const openingsFile = path.join(here,"openings.json");
const openingAudit = read(openingsFile);
const assets = read(path.join(here,"pages-asset-verification.json"));
for (const {path:name,sha256} of assets) assert.equal(hash(path.join(here,"pages",name)),sha256,name);
const runtime = read(path.join(here,"live-engine-files.json"));
assert.equal(runtime.files.length,14);
for (const {path:name,sha256} of runtime.files)
  assert.equal(hash(path.join(here,"pages",name)),sha256,name);
const plan = read(path.join(directory,"plan.json"));
const run = read(path.join(directory,"run.json"));
assert.equal(plan.mode,"first");
assert.equal(plan.pagesCommit,openingAudit.pagesCommit);
assert.equal(plan.openingsSha256,hash(openingsFile));
assert.deepEqual([plan.budgetMs,plan.headroomMs,plan.maxPly,plan.concurrency],[1200,24,100,1]);
for (const [file,digest] of Object.entries(plan.fileHashes))
  assert.equal(hash(path.join(here,file === "proof-only.js" ? "../proof-only.js" : file)),digest,file);
const changedArchiveInputs = [];
for (const [name,digest] of Object.entries(openingAudit.inputs)) {
  try { if (hash(path.join(archive,name)) !== digest) changedArchiveInputs.push(name); }
  catch { changedArchiveInputs.push(name); }
}

function stateSymmetry(state) {
  const mirror = (index,width) => index + width - 1 - 2 * (index % width);
  const mirrored = new State(state.pos.map(index => mirror(index,9)),state.walls,
    state.hw.map((_,index) => state.hw[mirror(index,8)]),
    state.vw.map((_,index) => state.vw[mirror(index,8)]),state.turn);
  const rotate = s => new State([80-s.pos[1],80-s.pos[0]],[...s.walls].reverse(),
    s.hw.slice().reverse(),s.vw.slice().reverse(),1-s.turn);
  return [state,mirrored,rotate(state),rotate(mirrored)].map(positionKey).sort()[0];
}
function applyOpening(moves) {
  let state = State.new();
  for (const action of moves) {
    assert.ok(!state.terminal && state.legal().includes(action));
    state = state.doAction(action);
  }
  assert.ok(!state.terminal);
  return state;
}
const distinctOpenings = new Set();
for (const fixture of Object.values(openingAudit.schedule).flat()) {
  const key = stateSymmetry(applyOpening(fixture.moves));
  assert.ok(!distinctOpenings.has(key),"Duplicate position in frozen schedules");
  distinctOpenings.add(key);
}
assert.equal(distinctOpenings.size,6);
assert.deepEqual(plan.schedule,openingAudit.schedule.first.flatMap(fixture =>
  [fixture.id%2,1-fixture.id%2].map(seat => ({...fixture,seat}))));

const stats = {
  pages:{ms:[],inference:[],eligible:0,guided:0,hit:0,miss:0},
  cutoff:{ms:[],inference:[],eligible:0,guided:0,hit:0,miss:0},
};
const counts = {pages:0,cutoff:0,unfinished:0,error:0};
const pair = {};
const games = [];
for (const fixture of plan.schedule) {
  const {id,seat,moves} = fixture;
  const filename = path.join(directory,id+"-"+seat+".jsonl");
  const [start,...body] = readFileSync(filename,"utf8").trimEnd().split(/\r?\n/).map(JSON.parse);
  assert.deepEqual(start,{type:"start",id,seat,opening:moves,isolated:true,threads:4,proxy:true});
  const outcome = body.pop();
  assert.equal(outcome.type,"result");
  let state = applyOpening(moves);
  for (const move of body) {
    const engine = state.turn === seat ? "cutoff" : "pages";
    const current = stats[engine];
    assert.ok(state.ply < plan.maxPly && !state.terminal);
    assert.deepEqual([move.type,move.engine,move.ply],["move",engine,state.ply]);
    assert.ok(state.legal().includes(move.action),"Illegal recorded move");
    for (const t of [move.ms,move.inferenceMs,move.searchMs,move.probeMs])
      assert.ok(Number.isFinite(t) && t >= 0 && t <= plan.budgetMs);
    assert.ok(move.ms > 0 && move.inferenceMs <= move.ms+1 && move.searchMs <= move.ms+1);
    assert.equal(typeof move.guided,"boolean");
    if (move.guided) {
      current.guided++;
      current.inference.push(move.inferenceMs);
    }
    current.ms.push(move.ms);
    const eligible = state.walls[state.turn] >= 2 && state.walls[1-state.turn] === 0;
    current.eligible += Number(eligible);
    if (eligible && engine === "cutoff") {
      const expected = provePawnOnlyWin(state);
      if (expected) {
        assert.equal(move.cutoff,"hit");
        assert.equal(move.action,expected.action);
        assert.equal(move.rank,expected.distance);
        assert.deepEqual([move.inferenceMs,move.searchMs,move.guided],[0,0,false]);
        current.hit++;
      } else {
        assert.equal(move.cutoff,"miss");
        current.miss++;
      }
    } else {
      assert.equal(move.cutoff,"ineligible");
      assert.equal(move.probeMs,0);
    }
    state = state.doAction(move.action);
  }
  assert.deepEqual([outcome.id,outcome.seat,outcome.ply],[id,seat,state.ply]);
  if (outcome.winner === "error") {
    assert.ok(!state.terminal && outcome.error);
    if (outcome.error.type === "deadline-overrun") {
      const row = outcome.error.row;
      assert.equal(row.ply,state.ply);
      assert.ok(row.ms > plan.budgetMs && state.legal().includes(row.action));
    }
  } else if (outcome.winner === "unfinished") {
    assert.equal(state.ply,plan.maxPly);
    assert.equal(state.terminal,false);
  } else {
    assert.ok(state.terminal);
    assert.equal(outcome.winner,state.winner === seat ? "cutoff" : "pages");
  }
  counts[outcome.winner]++;
  (pair[id] ??= [])[seat] = outcome.winner;
  const {type,...game} = outcome;
  games.push(game);
}
assert.deepEqual(games,run.gameResults);
function latency(samples) {
  const sorted = samples.toSorted((a,b)=>a-b);
  const q = p => sorted[Math.ceil(p*sorted.length)-1] ?? null;
  return {count:sorted.length,p50:q(.5),p95:q(.95),max:sorted.at(-1) ?? null};
}
const summary = {
  preflight:openingAudit.counts, changedArchiveInputs, frozenOpenings:distinctOpenings.size,
  pagesCommit:plan.pagesCommit, browser:run.browser, elapsedMs:run.elapsedMs,
  games:games.length, counts, pair, moveBudgetMs:plan.budgetMs,
  latency:Object.fromEntries(Object.entries(stats).map(([engine,entry]) => [
    engine,{
      totalMs:latency(entry.ms),inferenceMs:latency(entry.inference),guidedTurns:entry.guided,
      eligible:entry.eligible,proofHits:entry.hit,proofMisses:entry.miss,
    },
  ])),
};
writeFileSync(output,JSON.stringify(summary,null,2)+"\n",{flag:"wx"});
console.log(JSON.stringify(summary));

