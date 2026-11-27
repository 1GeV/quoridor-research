# Stages 224–226. The V(a,7) obstruction family is complete

Use the far three-spend c5 arrival of Stage 223. A has the turn with reserves (3,1), B is on g8, h7 or i6, and the three additional B walls include V(a,7). Every compatible layout preserving both routes has an A win by half-turn 71.

Stage 224 checks the short route c5–b5–b6–b7–b8–b9 on the V(a,7) reference board against every future B action. Stage 225 tracks any earlier placement that cuts that path. The only compatible cuts preserving both required routes for an eligible arrival are V(b,4) and V(b,5). If V(b,4) is present, use c5–c4–c3–b3–b4–b5–b6–b7–b8–b9. The verifier checks the route against the whole defender envelope and finds no further legal early cutter. Hidden walls only delete reference edges. If a hidden wall could cut the route legally, its two-edge deletion on the reference would also preserve the required routes and the checker would list it.

If V(b,5) is present, the verifier enumerates the 213 route-legal positions formed by one further wall and a far defender square. A can use the H(c,5) preparation and the c4–b4 detour in 204 cases. When H(c,5) is already present, the corresponding route can start without spending another wall. The other nine positions use exact adaptive policies. Stage 226 checks all 213 against every legal B continuation and certifies a finish by half-turn 69.

This closes one of the eight obstruction families in Stage 223. The other far three-spend families and the two-spend wall responses retain separate obligations.

    $quoridorPy = 'python'
    foreach ($stage in 224, 225, 226) {
        $script = Get-ChildItem -LiteralPath '../ongoing' -Filter "$stage-verify-*.py"
        & $quoridorPy -B $script.FullName
        if ($LASTEXITCODE -ne 0) { throw "Replay failed for stage $stage" }
    }

[Route catalog](224-d5-far-obstruction-route-catalog.json) · [Early cutter tree](225-d5-far-va7-route-tree-check.json) · [Exact V(a,7)/V(b,5) repairs](226-d5-far-va7-vb5-repairs-check.json)
