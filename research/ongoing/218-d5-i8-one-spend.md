# Stages 216–218. Complete one-spend coverage at c5/i8

Use the V(d,3) approach after B's g5 or h4 reply at the half-turn-41 d5 predecessor. A reaches c5 on half-turn 53. If B spends one wall by half-turn 54, every projected B square already matches the Stage 156 one-spend envelope except i8. A is to move with three walls, and B has three remaining.

For B on i8, the checker enumerates all 80 additional wall layouts preserving both required routes. Stages 217–218 give A a full-rule win on every layout by half-turn 77. Stage 216's bounded general search certified three layouts. Stage 217 replays the earlier b5 patterns on the actual i8 branches and checks additional routes where the inherited pattern fails. This closes 78 layouts. The two V(b,4) and V(b,5) layouts use different entries. Stage 218 checks A c6 in the former and H(a,8) in the latter, using the existing late-position patterns with each actual B action. The two deadlines are 71 and 77.

The replay recomputes the legal B reply menu at every explicit policy node. At each route leaf it checks the actual layout, occupancy and possible later cuts against both required routes. Thus the one-spend layers are complete for g5 and h4. Their remaining extra c5 squares are h8 and i7 with two walls spent, and g8, h7 and i6 with three walls spent.

    $quoridorPy = 'python'
    foreach ($stage in 216, 217, 218) {
        $script = Get-ChildItem -LiteralPath '../ongoing' -Filter "$stage-verify-*.py"
        & $quoridorPy -B $script.FullName
        if ($LASTEXITCODE -ne 0) { throw "Replay failed for stage $stage" }
    }

[Seventy-eight policy replays](217-d5-i8-policy-transfer-check.json) · [Vertical-wall repairs](218-d5-i8-vertical-repairs-check.json)
