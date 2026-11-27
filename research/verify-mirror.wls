(* Fixed 9x9 certificates only. No game-tree search. *)
cellId[{c_, r_}] := 9 (r - 1) + c;
boardEdge[a_, b_] := Sort[cellId /@ {a, b}];
allEdges = Join[
  Flatten[Table[boardEdge[{c, r}, {c + 1, r}], {r, 9}, {c, 8}], 1],
  Flatten[Table[boardEdge[{c, r}, {c, r + 1}], {r, 8}, {c, 9}], 1]
];
blocked[{"H", c_, r_}] := {boardEdge[{c, r}, {c, r + 1}], boardEdge[{c + 1, r}, {c + 1, r + 1}]};
blocked[{"V", c_, r_}] := {boardEdge[{c, r}, {c + 1, r}], boardEdge[{c, r + 1}, {c + 1, r + 1}]};
openEdges[walls_List] := Complement[allEdges, Flatten[blocked /@ walls, 1]];
geometricQ[walls_List] := DuplicateFreeQ[Rest /@ walls] && DuplicateFreeQ[Flatten[blocked /@ walls, 1]];
rotation[{c_, r_}] := {10 - c, 10 - r};
rotateWall[{orientation_, c_, r_}] := {orientation, 9 - c, 9 - r};
component[walls_, pawn_] := SelectFirst[
  ConnectedComponents[Graph[Range[81], UndirectedEdge @@@ openEdges[walls]]],
  MemberQ[#, cellId[pawn]] &
];
reachesQ[walls_, pawn_, row_] := Intersection[component[walls, pawn], Table[cellId[{c, row}], {c, 9}]] =!= {};
pathQ[walls_, path_] := AllTrue[boardEdge @@@ Partition[path, 2, 1], MemberQ[openEdges[walls], #] &];
traceQ[destinations_List, terminalQ_] := Module[{pawns = {{5, 1}, {5, 9}}, j, u},
  Do[
    j = 1 + Mod[i - 1, 2];
    u = destinations[[i]];
    If[u === pawns[[3 - j]] || !MemberQ[allEdges, boardEdge[pawns[[j]], u]], Return[False]];
    If[(u[[2]] === If[j === 1, 9, 1]) =!= (terminalQ && i === Length[destinations]), Return[False]];
    pawns[[j]] = u,
    {i, Length[destinations]}
  ];
  True
];

sideWalls = {{"V", 4, 3}, {"V", 5, 6}, {"V", 4, 5}, {"V", 5, 4}};
firstWall = {"H", 5, 3};
replyWall = {"H", 4, 6};
firstOnly = Append[sideWalls, firstWall];
replyOnly = Append[sideWalls, replyWall];
joint = Join[sideWalls, {firstWall, replyWall}];
p = {5, 4};
q = {5, 6};
pocket = cellId /@ {{5, 4}, {5, 5}, {5, 6}};
routeFirst = Table[{5, r}, {r, 4, 9}];
routeReply = Join[{{5, 4}, {5, 3}}, Table[{6, r}, {r, 3, 9}]];
wallPrefixes = Table[Take[sideWalls, i], {i, 0, Length[sideWalls]}];
foldFirst = {"V", 4, 4};
foldReply = {"V", 4, 5};
raceA = Table[{6, r}, {r, 1, 9}];
raceB = rotation /@ Most[raceA];

checks = <|
  "Six ordinary pawn moves in the legal prefix" -> traceQ[{{5, 2}, {5, 8}, {5, 3}, {5, 7}, p, q}, False],
  "All four side-wall prefixes are geometrically compatible and preserve both paths" ->
    AllTrue[wallPrefixes, geometricQ[#] && reachesQ[#, p, 9] && reachesQ[#, q, 1] &],
  "Both wall pairs and the candidate pair are related by a half-turn" ->
    (rotateWall /@ sideWalls[[{1, 3}]] === sideWalls[[{2, 4}]] && rotateWall[firstWall] === replyWall),
  "All six walls fit geometrically" -> geometricQ[joint],
  "Each candidate wall separately preserves paths for both pawns" ->
    AllTrue[{firstOnly, replyOnly}, reachesQ[#, p, 9] && reachesQ[#, q, 1] &],
  "Both explicit paths and the rotated B path are open" ->
    (pathQ[firstOnly, routeFirst] && pathQ[replyOnly, routeReply] && pathQ[firstOnly, rotation /@ routeReply]),
  "The pocket has exactly the two claimed boundary edges before the pair" ->
    (Sort[Select[openEdges[sideWalls], Length[Intersection[#, pocket]] === 1 &]] ===
      Sort[{boardEdge[{5, 3}, {5, 4}], boardEdge[{5, 6}, {5, 7}]}]),
  "Both pawns are confined to exactly the pocket after the pair" ->
    (Sort[component[joint, p]] === Sort[pocket] && Sort[component[joint, q]] === Sort[pocket]),
  "The first vertical wall of the reflection example is legal and its copy overlaps" ->
    (reachesQ[{foldFirst}, {5, 1}, 9] && reachesQ[{foldFirst}, {5, 9}, 1] &&
      Intersection[blocked[foldFirst], blocked[foldReply]] === {boardEdge[{4, 5}, {5, 5}]}),
  "The specified 17-ply half-turn trace reaches the first terminal at f9" ->
    traceQ[Riffle[raceA, raceB], True]
|>;
KeyValueMap[(Print[#1, ": ", #2]) &, checks];
If[And @@ Values[checks], Exit[0], Exit[1]];
