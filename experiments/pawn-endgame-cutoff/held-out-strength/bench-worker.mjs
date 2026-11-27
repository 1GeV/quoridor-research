import "./alphabeta-worker.js";
import { State } from "./rules.js";
import { provePawnOnlyWin } from "./proof-only.js";

const publishedSearch = self.onmessage;
self.onmessage = ({data}) => {
  try {
    const left = data.deadline - (performance.timeOrigin + performance.now());
    if (left <= 0) throw Error("Engine budget expired before worker dispatch");
    if (!data.probe) {
      publishedSearch({data:{...data,ms:Math.min(left,data.ms)}});
      return;
    }
    const {pos,walls,hw,vw,turn,ply,winner} = data.position;
    const proof = provePawnOnlyWin(new State(pos,walls,hw,vw,turn,ply,winner));
    self.postMessage({proof});
  } catch (error) {
    self.postMessage({error:String(error)});
  }
};

