import {gridOf} from './02-small-studies.mjs';

const cells = 81;
const goals = [8, 0];
const goalVertex = cells;

function graphDistances(graph, start) {
  const distances = new Int16Array(cells).fill(1000);
  const queue = [start];
  distances[start] = 0;
  for (const position of queue) {
    for (const neighbor of graph[position]) {
      if (distances[neighbor] !== 1000) continue;
      distances[neighbor] = distances[position] + 1;
      queue.push(neighbor);
    }
  }
  return distances;
}

function bridgesToGoal(graph, goalRow) {
  const extended = graph.map(neighbors => [...neighbors]);
  extended[goalVertex] = [];
  for (let file = 0; file < 9; file++) {
    const goal = 9 * goalRow + file;
    extended[goal].push(goalVertex);
    extended[goalVertex].push(goal);
  }
  const start = new Int16Array(cells + 1).fill(-1);
  const low = new Int16Array(cells + 1);
  const bridges = new Int16Array(cells).fill(-1);
  let time = 0;
  function dfs(node, parent) {
    start[node] = time++;
    low[node] = start[node];
    for (const neighbor of extended[node]) {
      if (neighbor === parent) continue;
      if (start[neighbor] >= 0) {
        low[node] = Math.min(low[node], start[neighbor]);
        continue;
      }
      dfs(neighbor, node);
      low[node] = Math.min(low[node], low[neighbor]);
      if (low[neighbor] > start[node]) bridges[neighbor] = node;
    }
  }
  dfs(goalVertex, -1);
  return bridges;
}

// A retained edge may never be cut while the contender is on its source:
// in the starting board, deleting it already disconnects that square
// from every goal. Further walls only delete edges.
export function protectedPawnRoute(placed, pawns, turn, contender) {
  const grid = gridOf(placed);
  const board = Array.from({length: cells}, (_, position) => [
    ...grid.slice(4 * position, 4 * position + 4),
  ].filter(neighbor => neighbor >= 0));
  const goalRow = goals[contender];
  const defenderGoal = goals[1 - contender];
  const distance = graphDistances(board, pawns[1 - contender]);
  const deadline = Math.min(...distance.slice(9 * defenderGoal, 9 * (defenderGoal + 1)));
  const bridge = bridgesToGoal(board, goalRow);
  const path = [pawns[contender]];
  const row = square => Math.floor(square / 9);
  for (let index = 0; ; index++) {
    const position = path[index];
    if (row(position) === goalRow) return path.length > 1 ? path : null;
    const next = bridge[position];
    if (next < 0 || next === goalVertex) return null;
    const replyTurns = index + Number(turn !== contender);
    if (deadline <= replyTurns) return null;
    // A first jump requires adjacency before a defender turn. Ordinary
    // distance lower-bounds arrival there until that first jump.
    if (replyTurns > 0 && distance[position] <= replyTurns) return null;
    if (distance[next] <= replyTurns) return null;
    path.push(next);
  }
}
