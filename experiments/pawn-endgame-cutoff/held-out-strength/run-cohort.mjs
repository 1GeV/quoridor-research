import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { createServer } from "node:http";
import { appendFile, mkdir, mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { cpus, freemem, release, tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { cdp, timeout } from "./edge-cdp.mjs";
import { State } from "./pages/rules.js";

const here = path.dirname(fileURLToPath(import.meta.url));
const [mode, edge, output] = process.argv.slice(2);
assert.ok(["smoke","first"].includes(mode) && edge && output,
  "Usage: node run-cohort.mjs smoke|first EDGE_EXE NEW_OUTPUT_DIRECTORY");
const read = async file => JSON.parse((await readFile(file, "utf8")).replace(/^\uFEFF/, ""));
const sha = bytes => createHash("sha256").update(bytes).digest("hex");
const write = (filename,data) => writeFile(filename,JSON.stringify(data,null,2)+"\n",{flag:"wx"});
const openingsFile = path.join(here,"openings.json");
const openings = await read(openingsFile);
const assetEvidence = await read(path.join(here,"pages-asset-verification.json"));
assert.equal(assetEvidence.length, 61);
const pages = path.join(here,"pages");
const assets = new Set();
for (const item of assetEvidence) {
  const file = path.resolve(pages,item.path);
  assert.ok(file.startsWith(pages+path.sep));
  assert.equal(sha(await readFile(file)),item.sha256,item.path);
  assets.add(item.path);
}
const extra = new Map(["bench-page.html","bench-page.mjs","bench-worker.mjs"]
  .map(name => [name,path.join(here,name)]));
extra.set("proof-only.js",path.resolve(here,"..","proof-only.js"));
const fileHashes = {};
for (const [name,file] of extra) fileHashes[name] = sha(await readFile(file));
for (const name of ["run-cohort.mjs","edge-cdp.mjs","freeze-openings.mjs","pages-asset-verification.json"])
  fileHashes[name] = sha(await readFile(path.join(here,name)));
assert.equal(fileHashes["freeze-openings.mjs"],openings.generatorSha256);
assert.equal(sha(await readFile(path.join(pages,"rules.js"))),openings.rulesSha256);
const first = openings.schedule.first;
assert.equal(first.length,3);
const fixtures = mode === "first" ? first : (await read(path.resolve(here,"..","web-cutoff-results.json")))
  .fixtures.filter(f => ["hit-red","miss-blue","control-blue"].includes(f.name))
  .map((fixture,i) => ({...fixture,id:-(i+1)}));
const schedule = fixtures.flatMap(fixture => (mode === "smoke" ? [fixture.turn] :
  [fixture.id % 2,1-fixture.id % 2]).map(seat => ({...fixture,seat})));
const maxPly = 100;
const budgetMs = 1200;
assert.ok(freemem() >= 2*1024**3,"At least 2 GiB of available RAM is needed");
const formats = {".html":"text/html",".js":"text/javascript",".mjs":"text/javascript",
  ".wasm":"application/wasm",".json":"application/json"};
const server = createServer(async (req,res) => {
  const name = new URL(req.url,"http://localhost").pathname.slice(1);
  const file = extra.get(name) ?? (assets.has(name) ? path.join(pages,name) : null);
  if (!file) { res.writeHead(404).end(); return; }
  try {
    res.writeHead(200,{
      "Content-Type":formats[path.extname(file)] ?? "application/octet-stream",
      "Cross-Origin-Opener-Policy":"same-origin",
      "Cross-Origin-Embedder-Policy":"require-corp",
      "Cross-Origin-Resource-Policy":"same-origin",
      "Cache-Control":"no-store",
    }).end(await readFile(file));
  } catch { res.destroy(); }
});
await mkdir(output);
await write(path.join(output,"plan.json"),{
  mode,started:new Date().toISOString(),pagesCommit:openings.pagesCommit,
  openingsSha256:sha(await readFile(openingsFile)),fileHashes,schedule,
  budgetMs,headroomMs:24,maxPly,concurrency:1,node:process.version,windows:release(),
  cpu:cpus()[0].model,threads:4,minimumAvailableRamGiB:2,
});
await new Promise(resolve => server.listen(0,"127.0.0.1",resolve));
const profile = await mkdtemp(path.join(tmpdir(),"quoridor-cutoff-cohort-"));
const processHandle = spawn(edge,["--headless=new","--remote-debugging-port=0",
  "--disable-background-networking","--disable-extensions","--no-first-run",
  "--no-default-browser-check","--no-proxy-server",
  "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost",
  "--user-data-dir="+profile,"about:blank"],{windowsHide:true,stdio:"ignore"});
let browser,page,context;
const executionStarted = Date.now();
const gameResults = [];
try {
  const [port,wsPath] = await timeout(async () =>
    (await readFile(path.join(profile,"DevToolsActivePort"),"utf8")).trim().split(/\r?\n/),
  10000,"Edge startup");
  browser = await cdp("ws://127.0.0.1:"+port+wsPath);
  const version = await browser.send("Browser.getVersion");
  const {browserContextId} = await browser.send("Target.createBrowserContext");
  context = browserContextId;
  const {targetId} = await browser.send("Target.createTarget",{url:"about:blank",browserContextId});
  const pageUrl = await timeout(async () =>
    (await (await fetch("http://127.0.0.1:"+port+"/json/list")).json())
      .find(tab => tab.id === targetId)?.webSocketDebuggerUrl,5000,"CDP tab");
  page = await cdp(pageUrl);
  await page.send("Page.enable");
  await page.send("Runtime.enable");
  await page.send("Network.enable");
  await page.send("Network.setBlockedURLs",{urls:["https://*"]});
  await page.send("Page.navigate",{url:"http://127.0.0.1:"+server.address().port+"/bench-page.html"});
  await timeout(() => page.run(() => !!window.cutoffMatch),8000,"model and app modules");
  for (const fixture of schedule) {
    const {id,seat,moves} = fixture;
    let check = State.new();
    const replay = action => {
      assert.ok(!check.terminal && check.legal().includes(action),"Illegal replay at "+check.ply);
      check = check.doAction(action);
    };
    for (const action of moves) replay(action);
    const log = path.join(output,id+"-"+seat+".jsonl");
    const setup = await page.run((opening,seat) => cutoffMatch.prepare(opening,seat),moves,seat);
    assert.deepEqual(setup,{isolated:true,threads:4,proxy:true});
    await writeFile(log,JSON.stringify({type:"start",id,seat,opening:moves,...setup})+"\n",{flag:"wx"});
    let done = null;
    const limit = mode === "smoke" ? moves.length+1 : maxPly;
    while (!done) {
      assert.ok(Date.now()-executionStarted < 12*60*1000,"Cohort wall-clock limit reached");
      const part = await page.run(limit => cutoffMatch.chunk(6,limit),limit);
      for (const move of part.moves) {
        assert.equal(move.ply,check.ply);
        assert.equal(move.engine,check.turn === seat ? "cutoff" : "pages");
        assert.ok(Number.isFinite(move.ms) && move.ms > 0 && move.ms <= budgetMs);
        assert.ok(move.inferenceMs >= 0 && move.searchMs >= 0 && move.probeMs >= 0);
        if (move.cutoff === "hit") {
          assert.equal(move.engine,"cutoff");
          assert.equal(move.guided,false);
          assert.equal(move.inferenceMs,0);
          assert.ok(check.moves().includes(move.action));
        }
        replay(move.action);
      }
      assert.equal(check.ply,part.ply);
      const lines = part.moves.map(move => JSON.stringify({type:"move",...move}));
      if (lines.length) await appendFile(log,lines.join("\n")+"\n");
      if (part.winner) {
        if (part.winner === "unfinished") assert.ok(!check.terminal && check.ply === limit);
        else if (part.winner !== "error")
          assert.equal(part.winner,check.winner === seat ? "cutoff" : "pages");
        done = {id,seat,ply:part.ply,winner:part.winner,...(part.error ? {error:part.error} : {})};
      } else if (mode === "first" && check.ply % 24 < 6)
        console.error(JSON.stringify({id,seat,throughPly:check.ply}));
    }
    await appendFile(log,JSON.stringify({type:"result",...done})+"\n");
    gameResults.push(done);
    console.error(JSON.stringify(done));
  }
  assert.deepEqual(page.errors,[]);
  assert.deepEqual(page.networkErrors,[]);
  await write(path.join(output,"run.json"),{
    browser:version.product,elapsedMs:Date.now()-executionStarted,gameResults,
  });
} finally {
  if (context) {
    try { await browser.send("Target.disposeBrowserContext",{browserContextId:context}); } catch {}
  }
  page?.ws.close();
  if (browser) {
    try { await browser.send("Browser.close"); } catch {}
    browser.ws.close();
  } else processHandle.kill();
  server.closeAllConnections();
  await new Promise(resolve => server.close(resolve));
  if (path.dirname(profile) === path.resolve(tmpdir()) && path.basename(profile).startsWith("quoridor-cutoff-cohort-"))
    await rm(profile,{recursive:true,force:true,maxRetries:3,retryDelay:150}).catch(()=>{});
}

