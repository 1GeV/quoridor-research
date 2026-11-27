import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { State } from "../../vendor/rules.js";

const expected = JSON.parse(readFileSync(new URL("wall-free-report.json", import.meta.url)));
const pos = State.new();
pos.walls = [0, 0];
const digest = createHash("sha256");
let count = 0;
for (let red = 9; red < 81; red += 1) {
  for (let blue = 0; blue < 72; blue += 1) {
    if (red === blue) continue;
    for (let turn = 0; turn < 2; turn += 1) {
      pos.pos = [red, blue];
      pos.turn = turn;
      const moves = pos.moves().sort((a, b) => a - b);
      digest.update(red + "," + blue + "," + turn + ":" + moves.join(",") + "\n");
      count += 1;
    }
  }
}
assert.equal(count, expected.nonterminalStates);
assert.equal(digest.digest("hex"), expected.moveTableSha256);
console.log("All " + count + " pawn-move rows match the project rules.");
