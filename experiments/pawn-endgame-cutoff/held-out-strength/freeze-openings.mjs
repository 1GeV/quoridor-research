import assert from "node:assert/strict";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { dirname, join, relative, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const archive = resolve(here, "../..");
const openingFile = resolve(process.argv[2] ?? join(here, "openings.json"));
const pages = join(archive, "previous-checkouts", "quoridor-pages-replay-export-20261126");
const pagesCommit = "24925b97e5e5473a06332aaa5d8642f03f830ac9";
const git = (...args) => execFileSync("git", ["-C", pages, ...args], { encoding: "utf8" }).trim();
assert.equal(git("rev-parse", "HEAD"), pagesCommit);
assert.equal(git("status", "--short"), "");
const at = (root, file) => pathToFileURL(join(root, file)).href;
const read = path => JSON.parse(readFileSync(path, "utf8").replace(/^\uFEFF/, ""));
const sha = path => createHash("sha256").update(readFileSync(path)).digest("hex");
const write = (path, value) => writeFileSync(path, JSON.stringify(value, null, 2) + "\n", { flag: "wx" });
const { State } = await import(at(pages, "rules.js"));
const { positionKey } = await import(at(pages, "detour.js"));

function symmetryKey(state) {
  const flip = (index, width) => index + width - 1 - 2 * (index % width);
  const mirrored = new State(state.pos.map(index => flip(index, 9)), state.walls,
    state.hw.map((_, index) => state.hw[flip(index, 8)]),
    state.vw.map((_, index) => state.vw[flip(index, 8)]), state.turn);
  const rotate = s => new State([80 - s.pos[1], 80 - s.pos[0]], [...s.walls].reverse(),
    s.hw.slice().reverse(), s.vw.slice().reverse(), 1 - s.turn);
  return [state, mirrored, rotate(state), rotate(mirrored)].map(positionKey).sort()[0];
}

const label = path => relative(archive, path).split(sep).join("/");
const excludedKeys = new Set();
const priorIds = new Set();
const inputs = {};
const counts = { oldOpeningEntries: 0, developmentTraces: 0, developmentPositions: 0 };
function replay(moves, context, visit = () => {}) {
  let state = State.new();
  for (const [i, action] of moves.entries()) {
    assert.ok(!state.terminal && state.legal().includes(action), context + " ply " + i);
    state = state.doAction(action);
    visit(state);
  }
  return state;
}
function trace(moves, path) {
  counts.developmentTraces++;
  replay(moves, label(path), state => {
    counts.developmentPositions++;
    excludedKeys.add(symmetryKey(state));
  });
}
function remember(path) {
  inputs[label(path)] = sha(path);
}
function* priorPlans(folder) {
  for (const entry of readdirSync(folder, { withFileTypes: true })) {
    const path = join(folder, entry.name);
    if (entry.isDirectory() && !/^(?:previous-checkouts|barricade-main-site-20261126|user-replay.*|scratch|old-ui-previews|upstream|node_modules|\.git|first|first-v2|reserve)$/i.test(entry.name)) {
      yield* priorPlans(path);
    } else if (entry.isFile() && /^(?:openings|plan(?:[.-].*)?|.*-plan|.*-openings|same-openings-clean-base|evaluation)\.json$/.test(entry.name)) {
      yield path;
    }
  }
}

const prior = [...priorPlans(archive)].filter(path => path !== openingFile).sort();
assert.ok(prior.includes(join(archive, "qudor-gen85-deep-training-20261126", "original-weights", "openings.json")));
for (const path of prior) {
  const previous = read(path);
  const lines = Object.values(previous.schedule ?? {}).flat();
  const fixtures = lines.filter(item => Array.isArray(item?.moves));
  if (!fixtures.length) continue;
  remember(path);
  for (const { id, moves } of fixtures) {
    if (Number.isSafeInteger(id)) priorIds.add(id);
    counts.oldOpeningEntries++;
    const state = replay(moves, label(path) + " opening " + id);
    excludedKeys.add(symmetryKey(state));
  }
}
const historic = join(archive, "historic-loss-tactics-20261126", "historical-losses.json");
remember(historic);
for (const record of read(historic).results) trace(record.history, historic);
const split = join(archive, "split-ai");
for (const file of readdirSync(split).filter(name => /^(guided|sigma)-.*\.jsonl$/.test(name)).sort()) {
  const path = join(split, file);
  remember(path);
  for (const line of readFileSync(path, "utf8").trim().split(/\r?\n/).filter(Boolean)) {
    const { moves } = JSON.parse(line);
    if (Array.isArray(moves)) trace(moves, path);
  }
}
for (const [dir, match] of [
  ["train-route-mobility-20261126/pilot", /^\d+\.json$/],
  ["train-route-mobility-20261126/smoke", /^\d+\.json$/],
  ["claustrophobia-finetune-20261126/pilot-data", /^game-\d+\.json$/],
  ["claustrophobia-finetune-20261126/small-data", /^game-\d+\.json$/],
]) {
  const root = join(archive, dir);
  if (!existsSync(root)) continue;
  for (const file of readdirSync(root).filter(name => match.test(name)).sort()) {
    const path = join(root, file);
    remember(path);
    trace(read(path).moves, path);
  }
}

const prototypeBench = join(archive, "pawn-endgame-cutoff-20261127", "web-cutoff-results.json");
remember(prototypeBench);
for (const fixture of read(prototypeBench).fixtures) trace(fixture.moves, prototypeBench);

function generate(id, salt) {
  let x = (0x6b17c3a9 + Math.imul(id + 1, 2654435761) + Math.imul(salt, 0x7feb352d)) >>> 0;
  const rng = () => {
    x ^= x << 13;
    x ^= x >>> 17;
    x ^= x << 5;
    return (x >>> 0) / 4294967296;
  };
  let state = State.new();
  const moves = [];
  for (let i = 0; i < 8 + 2 * (id % 5); i++) {
    if (state.terminal) return null;
    const own = state.dist(state.turn);
    const rival = state.dist(1 - state.turn);
    const distances = state.distances()[state.turn];
    let choices = state.moves().filter(action => distances[action] <= own);
    if (rng() < [.18, .35, .52][id % 3]) {
      const walls = state.wallsLegal().filter(action => {
        const child = state.doAction(action);
        return child.dist(state.turn) <= own + 1 && child.dist(1 - state.turn) <= rival + 2;
      });
      if (walls.length) choices = walls;
    }
    if (!choices.length) return null;
    const action = choices[Math.floor(rng() * choices.length)];
    assert.ok(state.legal().includes(action));
    moves.push(action);
    state = state.doAction(action);
  }
  if (state.terminal) return null;
  return { state, id, salt, moves };
}

const fresh = new Set();
function fixtures(first, count) {
  return Array.from({ length: count }, (_, n) => {
    const id = first + n;
    assert.ok(!priorIds.has(id), "Opening ID already used " + id);
    for (let salt = 0; salt < 64; salt++) {
      const result = generate(id, salt);
      if (!result) continue;
      const { state, moves } = result;
      const key = symmetryKey(state);
      if (excludedKeys.has(key) || fresh.has(key)) continue;
      assert.equal(state.turn, 0);
      assert.ok(moves.length % 2 === 0 && !replay(moves, "new opening " + id).terminal);
      fresh.add(key);
      return { id, salt, moves };
    }
    throw new Error("No unique position for opening " + id);
  });
}
const schedule = { first: fixtures(28100, 3), reserve: fixtures(28200, 3) };
const document = {
  pagesCommit, rulesSha256: sha(join(pages, "rules.js")), generatorSha256: sha(fileURLToPath(import.meta.url)),
  matching: "Final state including reserves and side to move, modulo reflection and rotation with color swap.",
  counts: { ...counts, distinctExcludedPositions: excludedKeys.size, openingCount: fresh.size },
  inputs, schedule,
};
write(openingFile, document);
console.log(JSON.stringify({ file: openingFile, sha256: sha(openingFile), ...document.counts }));
