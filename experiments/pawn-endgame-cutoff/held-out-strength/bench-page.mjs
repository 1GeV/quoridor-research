import { State } from "./rules.js";
import { positionKey } from "./detour.js";
import { searchGuided } from "./guided.js";
import { ClaustrophobiaNet } from "./claustrophobia.js";

const budgetMs = 1200;
const headroomMs = 24;
const model = await ClaustrophobiaNet.load("./models/claustrophobia_v1_3_1.onnx");
const clock = () => performance.timeOrigin + performance.now();
function worker() {
  const thread = new Worker("./bench-worker.mjs",{type:"module"});
  return {
    stop: () => thread.terminate(),
    request: data => new Promise((resolve,reject) => {
      const timer = setTimeout(() => reject(Error("Worker did not respond")), 1500);
      thread.onmessage = ({data:result}) => {
        clearTimeout(timer);
        result.error ? reject(Error(result.error)) : resolve(result);
      };
      thread.onerror = event => {
        clearTimeout(timer);
        reject(Error(event.message));
      };
      thread.postMessage(data);
    }),
  };
}
let engines, game;
function start(opening, cutoffSeat) {
  let state = State.new();
  const seen = new Map([[positionKey(state),1]]);
  const play = action => {
    if (state.terminal || !state.legal().includes(action)) throw Error("Illegal move at ply " + state.ply);
    state = state.doAction(action);
    const key = positionKey(state);
    seen.set(key,(seen.get(key) ?? 0) + 1);
  };
  for (const action of opening) play(action);
  return {state:()=>state, play, cutoffSeat, seen};
}
async function choose(state, seen, label, total=budgetMs) {
  const started = clock();
  const deadline = started + total - headroomMs;
  const {pos,walls,hw,vw,turn,ply,winner} = state;
  const request = {position:{pos,walls,hw,vw,turn,ply,winner},depth:6,policyWeight:220,deadline};
  const send = engines[label].request;
  let result, probeMs = 0, cutoff = "ineligible", rank;
  if (label === "cutoff" && walls[turn] >= 2 && walls[1-turn] === 0) {
    const probeStarted = clock();
    const {proof} = await send({...request,probe:true});
    probeMs = clock() - probeStarted;
    cutoff = proof ? "hit" : "miss";
    if (proof) {
      rank = proof.distance;
      result = {action:proof.action, inferenceMs:0, guided:false, stats:{ms:0}};
    }
  }
  if (!result) {
    const search = ({policy,ms}) => {
      const available = Math.min(ms,deadline-clock());
      if (available <= 0) throw Error("Inference exhausted the shared engine deadline");
      return send({...request,seen:[...seen],policy,ms:available});
    };
    // Pages selects the unguided worker directly on the zero-/one-wall frontier.
    result = walls[0] + walls[1] <= 1
      ? {...await search({ms:total}),inferenceMs:0,guided:false}
      : await searchGuided(state,{
        ms:total,loadNet:()=>model,search,
        onModelError:error=>{throw error;},
      });
  }
  const ms = clock()-started;
  return {engine:label,ply,action:result.action,ms,guided:result.guided,
    inferenceMs:result.inferenceMs, searchMs:result.stats.ms, cutoff,probeMs,
    ...(rank === undefined ? {} : {rank})};
}
window.cutoffMatch = {
  async prepare(opening, seat) {
    if (engines) for (const entry of Object.values(engines)) entry.stop();
    engines = {pages:worker(),cutoff:worker()};
    const initial = start([67,13],0);
    for (const engine of seat ? ["cutoff","pages"] : ["pages","cutoff"]) {
      const warmed = await choose(initial.state(),initial.seen,engine,180);
      if (!warmed.guided) throw Error("Model warmup did not use inference");
    }
    game = start(opening,seat);
    return {isolated:crossOriginIsolated,threads:ort.env.wasm.numThreads,proxy:ort.env.wasm.proxy};
  },
  async chunk(count, maxPly) {
    const moves = [];
    let error;
    while (moves.length < count && !game.state().terminal && game.state().ply < maxPly) {
      const state = game.state();
      const label = state.turn === game.cutoffSeat ? "cutoff" : "pages";
      try {
        const row = await choose(state,game.seen,label);
        if (row.ms > budgetMs) {
          error = {type:"deadline-overrun",row};
          break;
        }
        game.play(row.action);
        moves.push(row);
      } catch (e) {
        error = {type:"engine-error",engine:label,ply:state.ply,message:e.message};
        break;
      }
    }
    const state = game.state();
    const winner = error ? "error" : state.terminal
      ? (state.winner === game.cutoffSeat ? "cutoff" : "pages")
      : state.ply >= maxPly ? "unfinished" : null;
    return {moves,winner,ply:state.ply,...(error ? {error} : {})};
  },
};

