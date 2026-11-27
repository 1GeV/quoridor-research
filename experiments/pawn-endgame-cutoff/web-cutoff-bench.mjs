import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdtemp, readFile, writeFile, rm, stat } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir, cpus, release } from 'node:os';
import path from 'node:path';
import { State, winningMove } from './rules.js';
import { provePawnOnlyWin } from './proof-only.js';

const [rootArg, edge, output, repetitions = '3'] = process.argv.slice(2);
const repeats = Number(repetitions);
if (!rootArg || !edge || !output || ![1, 2, 3, 4, 5].includes(repeats))
  throw Error('Usage: node web-cutoff-bench.mjs DIST EDGE_EXE NEW_REPORT.json [warm-repeats]');
const root = path.resolve(rootArg);
await stat(path.join(root, '.quoridor-site-build.json'));
const mime = { '.html':'text/html', '.js':'text/javascript', '.mjs':'text/javascript',
  '.wasm':'application/wasm', '.css':'text/css', '.png':'image/png', '.svg':'image/svg+xml', '.ico':'image/x-icon' };
const requests = new Map();
const server = createServer(async (req, res) => {
  const name = new URL(req.url, 'http://localhost').pathname.slice(1) || 'index.html';
  const file = path.resolve(root, name);
  if (!file.startsWith(root + path.sep)) return res.writeHead(403).end();
  try {
    const contents = await readFile(file);
    requests.set(name, (requests.get(name) ?? 0) + 1);
    res.writeHead(200, {
      'Content-Type': mime[path.extname(file)] ?? 'application/octet-stream',
      'Cache-Control':'no-store', 'Cross-Origin-Opener-Policy':'same-origin',
      'Cross-Origin-Embedder-Policy':'require-corp', 'Cross-Origin-Resource-Policy':'same-origin',
    }).end(contents);
  } catch { res.writeHead(404).end(); }
});
const sleep = ms => new Promise(r => setTimeout(r, ms));
const timeout = async (read, ms, description) => {
  const stop = Date.now() + ms;
  let error;
  while (Date.now() < stop) {
    try { const result = await read(); if (result) return result; }
    catch (e) { error = e; }
    await sleep(35);
  }
  throw Error('Timed out: ' + description, { cause:error });
};
async function cdp(url) {
  const ws = new WebSocket(url);
  await new Promise((resolve, reject) => {
    ws.addEventListener('open', resolve, { once:true });
    ws.addEventListener('error', reject, { once:true });
  });
  let id = 0;
  const pending = new Map(), errors = [], networkErrors = [];
  ws.addEventListener('message', ({ data }) => {
    const msg = JSON.parse(data);
    if (msg.method === 'Runtime.exceptionThrown')
      errors.push(msg.params.exceptionDetails.exception?.description ?? msg.params.exceptionDetails.text);
    if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error')
      errors.push(msg.params.args.map(x => x.description ?? x.value).join(' '));
    if (msg.method === 'Network.loadingFailed' && !msg.params.canceled)
      networkErrors.push(msg.params.errorText);
    if (!pending.has(msg.id)) return;
    const { resolve, reject, timer } = pending.get(msg.id);
    pending.delete(msg.id);
    clearTimeout(timer);
    if (msg.error) reject(Error(JSON.stringify(msg.error)));
    else resolve(msg.result);
  });
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const key = ++id, timer = setTimeout(() => {
      pending.delete(key);
      reject(Error('CDP timeout ' + method));
    }, 15000);
    pending.set(key, { resolve, reject, timer });
    ws.send(JSON.stringify({ id:key, method, params }));
  });
  const run = async (fn, ...args) => {
    const reply = await send('Runtime.evaluate', {
      expression:'(' + fn + ')(...' + JSON.stringify(args) + ')',
      awaitPromise:true, returnByValue:true,
    });
    if (reply.exceptionDetails)
      throw Error(reply.exceptionDetails.exception?.description ?? reply.exceptionDetails.text);
    return reply.result.value;
  };
  return {ws,send,run,errors,networkErrors};
}

function fixtures() {
  let seed = 0x37101f4;
  const random = () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 0x100000000;
  };
  const result = new Map();
  for (let game = 0; game < 48; game++) {
    let s = State.new();
    const moves = [];
    for (let step = 0; step < 80 && !s.terminal; step++) {
      if (s.walls[s.turn] >= 2 && s.walls[1 - s.turn] === 0) {
        const proof = provePawnOnlyWin(s);
        const group = (proof ? 'hit-' : 'miss-') + (s.turn ? 'blue' : 'red');
        if (!result.has(group) && winningMove(s) === undefined)
          result.set(group, { name:group, moves:[...moves], proof, turn:s.turn, stock:[...s.walls] });
        break;
      }
      const pawn = s.moves(), walls = s.wallsLegal();
      const legal = walls.length && random() < (s.turn === game % 2 ? 0.91 : 0.28) ? walls : pawn;
      const action = legal[Math.floor(random() * legal.length)];
      assert.ok(s.legal().includes(action));
      moves.push(action);
      s = s.doAction(action);
    }
  }
  assert.equal(result.size, 4);
  for (const [name, moves] of [['control-red', [67,13,58,22]], ['control-blue', [67,13,58]]]) {
    const s = moves.reduce((state, move) => state.doAction(move), State.new());
    result.set(name, { name, moves, proof:null, turn:s.turn, stock:[...s.walls] });
  }
  return result;
}

function inBrowserSetup(fixture) {
  const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
  return (async () => {
    const $ = selector => document.querySelector(selector);
    const input = $('#importFile');
    const file = new File([JSON.stringify({ version:1, p0:'Fixture Red', p1:'Fixture Blue',
      moves:fixture.moves })], fixture.name + '.json', { type:'application/json' });
    const transfer = new DataTransfer();
    transfer.items.add(file);
    Object.defineProperty(input, 'files', { configurable:true, value:transfer.files });
    input.dispatchEvent(new Event('change', { bubbles:true }));
    const until = performance.now() + 3000;
    while ((quoridor.mode !== 'replay' || quoridor.state().ply !== fixture.moves.length)
        && performance.now() < until) await delay(8);
    const before = quoridor.state();
    if (quoridor.mode !== 'replay' || before.ply !== fixture.moves.length ||
        before.turn !== fixture.turn || JSON.stringify(before.walls) !== JSON.stringify(fixture.stock))
      throw Error('Replay entry mismatch ' + JSON.stringify({before, archive:$('#archiveNote').textContent, fixture}));
    if ($('#engineRed').value !== 'champion:6:1200' || $('#engineBlue').value !== 'champion:6:1200')
      throw Error('Default engine selection changed');
    $('#continueMode').value = fixture.turn ? 'red' : 'blue';
    if ($('#btnContinue').disabled) throw Error('Cannot continue replay');
    return before;
  })();
}

async function measureTurn(interact, cancel) {
  const $ = selector => document.querySelector(selector);
  const st = quoridor.state();
  const t0 = performance.now(), gaps = [], frames = [], tasks = [];
  const observer = new PerformanceObserver(records => tasks.push(...records.getEntries()));
  observer.observe({ type:'longtask' });
  let lastBeat = t0, lastFrame = t0, rafId;
  const heart = setInterval(() => {
    const now = performance.now();
    gaps.push(now - lastBeat);
    lastBeat = now;
  }, 16);
  const frame = now => {
    if (now > lastFrame) { frames.push(now - lastFrame); lastFrame = now; }
    rafId = requestAnimationFrame(frame);
  };
  rafId = requestAnimationFrame(frame);
  const result = { isolated:crossOriginIsolated };
  let end = t0, activeAtSwitch;
  let actionTimer;
  if (interact || cancel) {
    const inputOffset = 60;
    const interactAt = t0 + inputOffset;
    actionTimer = setTimeout(() => {
      result.inputDelayMs = performance.now() - interactAt;
      const status = $('#status').textContent;
      activeAtSwitch = quoridor.state().ply === st.ply && status.includes('thinking');
      if (cancel) {
        result.cancelStatus = status;
        document.querySelector('[data-mode="hotseat"]').click();
      } else {
        const box = $('#viewBottom'), prior = box.checked;
        box.click();
        result.inputApplied = prior !== box.checked && activeAtSwitch;
      }
    }, inputOffset);
  }
  let silence = null;
  try {
    $('#btnContinue').click();
    if (quoridor.mode !== 'ai') throw Error('Continue did not enter vs AI');
    while (performance.now() - t0 < 7000) {
      const state = quoridor.state();
      const status = $('#status').textContent;
      if (/failed|no legal move/i.test(status)) throw Error(status + ' ' + $('#hint').textContent);
      if (cancel && quoridor.mode === 'hotseat') {
        if (silence === null) silence = performance.now();
        if (performance.now() - silence >= 1350) break;
      } else if (!cancel && state.ply !== st.ply) {
        end = performance.now();
        break;
      }
      await new Promise(resolve => setTimeout(resolve, 4));
    }
    if (cancel) { end = performance.now(); result.cancelActive = activeAtSwitch; }
    await new Promise(requestAnimationFrame);
    const after = quoridor.state();
    return { ...result, appliedMs:end - t0, maxHeartbeatMs:Math.max(0, ...gaps),
      maxFrameGapMs:Math.max(0, ...frames), maxLongTaskMs:Math.max(0, ...tasks.map(x => x.duration)),
      metrics:quoridor.metrics(), beforePly:st.ply, afterPly:after.ply, move:after.last,
      legal:st.legal.includes(after.last), mode:quoridor.mode, hint:$('#hint').textContent };
  } finally {
    clearTimeout(actionTimer);
    clearInterval(heart);
    cancelAnimationFrame(rafId);
    observer.disconnect();
  }
}

const set = fixtures();
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const origin = 'http://127.0.0.1:' + server.address().port;
const profile = await mkdtemp(path.join(tmpdir(), 'quoridor-cutoff-edge-'));
const browserProcess = spawn(edge, ['--headless=new','--remote-debugging-port=0',
  '--disable-background-networking','--disable-extensions','--no-first-run','--no-default-browser-check',
  '--no-proxy-server','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost',
  '--window-size=1280,900','--user-data-dir=' + profile,'about:blank'],
  { windowsHide:true, stdio:'ignore' });
let browser;
const rows = [], warmups = [], cancellations = [];
try {
  const [port, wsPath] = await timeout(async () =>
    (await readFile(path.join(profile,'DevToolsActivePort'), 'utf8')).trim().split(/\r?\n/),
  8000,'Edge start');
  browser = await cdp('ws://127.0.0.1:' + port + wsPath);
  const version = await browser.send('Browser.getVersion');
  async function open(arm, fn) {
    const {browserContextId} = await browser.send('Target.createBrowserContext');
    let page;
    try {
      const {targetId} = await browser.send('Target.createTarget', {url:'about:blank',browserContextId});
      const url = await timeout(async () =>
        (await (await fetch('http://127.0.0.1:' + port + '/json/list')).json())
          .find(tab => tab.id === targetId)?.webSocketDebuggerUrl, 4500, 'CDP tab');
      page = await cdp(url);
      await page.send('Page.enable');
      await page.send('Runtime.enable');
      await page.send('Network.enable');
      await page.send('Network.setBlockedURLs', { urls:['https://*'] });
      await page.send('Page.addScriptToEvaluateOnNewDocument', { source:
        "if(location.protocol==='http:')localStorage.setItem('quoridor.prefs.v1','{\"mode\":\"hotseat\",\"saveGames\":false}');" });
      await page.send('Page.navigate', {url:origin + '/?pawn-endgame-test=' + Number(arm === 'cutoff')});
      try {
        await timeout(() => page.run(() => !!window.quoridor), 7000, 'app boot');
      } catch (error) {
        const details = await page.run(() => ({ url:location.href, title:document.title, state:document.readyState,
          status:document.querySelector('#status')?.textContent, scripts:[...document.scripts].map(s=>s.src),
          loaded:performance.getEntriesByType('resource').map(r=>r.name) }));
        throw Error(JSON.stringify({ message:error.message, details, errors:page.errors, networkErrors:page.networkErrors,
          requests:[...requests] }));
      }
      await fn(page);
      assert.deepEqual(page.errors, []);
      assert.deepEqual(page.networkErrors, []);
    } finally {
      page?.ws.close();
      await browser.send('Target.disposeBrowserContext', {browserContextId});
    }
  }

  const model = 'models/claustrophobia_v1_3_1.onnx';
  async function run(page, arm, phase, fixture, repeat, interact = false, cancel = false) {
    const before = requests.get(model) ?? 0;
    await page.run(inBrowserSetup, fixture);
    const move = await page.run(measureTurn, interact, cancel);
    const result = { arm, phase, fixture:fixture.name, repeat, ...move,
      modelRequests:(requests.get(model) ?? 0) - before };
    if (cancel) {
      assert.ok(result.cancelActive && result.mode === 'hotseat', JSON.stringify(result));
      assert.equal(result.afterPly, 0, JSON.stringify(result));
      assert.equal(result.metrics, null, JSON.stringify(result));
      cancellations.push(result);
    } else {
      assert.ok(result.isolated && result.legal && result.metrics?.engine === 'champion', JSON.stringify(result));
      assert.equal(result.afterPly, result.beforePly + 1, JSON.stringify(result));
      const kind = fixture.name.split('-')[0];
      const expected = arm === 'cutoff' && ['hit','miss'].includes(kind) ? kind : undefined;
      assert.equal(result.metrics.pawnCutoff, expected, JSON.stringify(result));
      if (expected === 'hit') {
        assert.equal(result.move, fixture.proof.action, JSON.stringify(result));
        assert.equal(result.metrics.proofDistance, fixture.proof.distance, JSON.stringify(result));
        assert.equal(result.metrics.inferenceMs, 0);
        assert.equal(result.modelRequests, 0);
      } else {
        assert.ok(result.metrics.guided && !result.metrics.modelError, JSON.stringify(result));
      }
      if (interact) assert.ok(result.inputApplied, JSON.stringify(result));
      (phase === 'warmup' ? warmups : rows).push(result);
    }
    console.error(JSON.stringify({arm,phase,fixture:fixture.name,repeat,ms:result.metrics?.totalMs,
      appliedMs:Math.round(result.appliedMs), heartbeat:Math.round(result.maxHeartbeatMs), mode:result.mode}));
  }

  for (const [arm, name] of [['baseline','hit-red'],['cutoff','hit-red'],
    ['cutoff','miss-blue'],['baseline','miss-blue']]) {
    await open(arm, page => run(page, arm, 'cold', set.get(name), 0));
  }
  for (let rep = 0; rep < repeats; rep++) {
    const arms = rep % 2 ? ['cutoff','baseline'] : ['baseline','cutoff'];
    for (const arm of arms) await open(arm, async page => {
      await run(page, arm, 'warmup', set.get('control-blue'), rep);
      for (const [i, fixture] of [...set.values()].entries()) {
        const ordered = [...set.values()];
        const selected = rep % 2 ? ordered[ordered.length - 1 - i] : fixture;
        await run(page, arm, 'warm', selected, rep, selected.name.startsWith('miss-'));
      }
      if (!rep && arm === 'cutoff')
        await run(page, arm, 'cancel', set.get('miss-red'), rep, false, true);
    });
  }
  const data = { browser:version.product, node:process.version, windows:release(),
    cpu:cpus()[0]?.model, logicalCpus:cpus().length, repeats, fixtures:[...set.values()],
    staticModelRequests:requests.get(model), rows, warmups, cancellations };
  await writeFile(output, JSON.stringify(data, null, 2) + '\n', {flag:'wx'});
} finally {
  if (browser) {
    try { await browser.send('Browser.close'); } catch {}
    browser.ws.close();
  } else browserProcess.kill();
  server.closeAllConnections();
  await new Promise(resolve => server.close(resolve));
  // Node has created this unique profile under the validated temporary root.
  if (path.dirname(profile) === path.resolve(tmpdir()) && path.basename(profile).startsWith('quoridor-cutoff-edge-'))
    await rm(profile, {recursive:true,force:true,maxRetries:3,retryDelay:150}).catch(() => {});
}

