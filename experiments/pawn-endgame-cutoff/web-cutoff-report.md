# Pawn endgame cutoff in the local web app

The cutoff ran through replay import, Continue in vs AI, the app's Alpha-beta worker, move validation, and board rendering. All 14 tested turns eligible for the cutoff completed within 1,200 ms from Continue to move application. This count includes both proof hits and misses. The 12 warm ineligible controls took 1,252–1,257 ms across the two arms. The existing 1,200 ms preset is a compute budget on that path, and the app adds scheduling and rendering time.

## Test scope

- Static build from detached commit 32dc7787eeefd5359cf52c451e9e88c0a14cd989. The two arms use the same binary assets and app build. The comparison arm leaves the test flag off. The experimental arm enables it through the local URL.
- Claustrophobia + Alpha-beta, standard 1,200 ms. For an eligible turn, the existing worker checks the pawn-only proof before the app starts neural inference. A hit returns the verified pawn move. A miss enters the existing guided routine with the remaining budget. That experimental deadline starts at AI turn dispatch, includes worker startup, the probe, model loading and inference, and reserves 24 ms for delivery and rendering. The worker recomputes its remaining share upon receipt.
- Six replay fixtures with legal prefixes. There is a proof hit, an eligible miss, and an ineligible control with each color to move. The four eligible fixtures come from deterministic wall-heavy seeded play and have no immediate goal move. The fixture generation and exact prefixes are in the harness and raw report.
- Three warm runs per fixture and arm, in fresh browser contexts warmed with an extra guided move. Arm and fixture order vary between runs. Four additional cold runs used a fresh context for each arm and case. Total recorded measurements include 40 completed turns, six warmups, and one cancellation trial.
- Headless Edge 158.0.4370.33 on Windows 10.0.26300, Intel Core i5-12450H with 12 logical CPUs, Node 24.19.0. The loopback server served a production-shaped static build with cross-origin isolation and four ONNX WASM threads on guided turns.

## Observed timings

Move application time starts immediately before the Continue button is clicked and ends at the first browser poll that sees the next ply. It includes the normal app delay, work in both threads, and polling overhead. Times in the table are median (minimum–maximum), in milliseconds.

| Warm group | Runs per arm | Comparison | Cutoff enabled |
| --- | ---: | ---: | ---: |
| Pawn proof hit | 6 | 108 (77–144) | 60 (56–73) |
| Eligible miss and guided fallback | 6 | 167 (84–304) | 180 (101–327) |
| Ineligible control | 6 | 1,254 (1,253–1,257) | 1,254 (1,252–1,255) |

The cold proof hit went from 1,007 ms with one model request to 121 ms with zero model requests. The cold eligible miss took 1,297 ms in the comparison arm and 1,189 ms with the cutoff. The experimental arm spent 955 ms loading the local model, 66 ms in inference, and 63 ms in guided search, after giving the worker about 61 ms of remaining search budget. This shows the deadline reaches the worker and also illustrates the tradeoff in available search time on a cold miss.

A separate one-repeat rerun after rebuilding recorded 16 completed turns and a successful cancellation. All six eligible experimental turns finished within 1,200 ms. The cold hit took 101 ms and the cold miss took 1,186 ms. The cold comparison miss took 1,116 ms on that rerun. Raw timings are in web-cutoff-rerun-results.json. The table above covers the original three-repeat run.

The maximum 16 ms heartbeat gap across all warm turns was 18.7 ms in the comparison arm and 19.4 ms with the cutoff. The largest warm animation-frame gap was under 17 ms in both arms. Both arms recorded zero warm main-thread tasks at the Long Tasks API's 50 ms threshold. Every tested warm miss accepted a programmatic checkbox click during thinking. The observed delay above the scheduled click time was 4.2–5.7 ms across both arms. The cold miss recorded a 62 ms long task with the cutoff and 71 ms in the comparison arm. The cold hit recorded a 51 ms long task in the comparison arm and no 50 ms task with the cutoff.

Every completed turn applied exactly one legal move. All seven experimental proof hits matched the prototype's certified action and rank and used zero neural inference. All seven experimental misses used guided fallback. The cancellation changed to two-player mode while the AI was thinking. The new board stayed at ply zero for the following 1,350 ms. One warm fixture changed the selected move in all three repetitions, from a wall to the proved pawn move.

## What this establishes

The tested desktop paths supported the cutoff, and the observed warm input and rendering measurements stayed close to the comparison path. Warm misses cost a median of about 13 ms more to apply a move. The strict wall-clock finding is limited to these eligible turns. Cold timing depends on asset loading, synchronous tablebase work, and the browser scheduler. The 24 ms margin is a scheduling allowance. Search timing is cooperative and in-flight model inference has no hard cutoff.

This report covers a single desktop browser and isolated four-thread inference. The timings have no mobile, single-threaded, or other-browser coverage. Repeated runs of the same fixtures measure integration and timing. Playing strength, the two release cohorts, and offline Expert comparisons are outside this benchmark.

## Reproduce

Run from this directory with a checkout of the website. Set `$repo` to the absolute path of that checkout. The patch applies to the tracked base below. The additional module comes from the accompanying prototype file.

~~~powershell
$delivery = (Get-Location).Path
$repo = 'path/to/website-checkout'
$isolated = Join-Path $delivery ('web-reproduce-' + [guid]::NewGuid().ToString('N'))
git -C $repo worktree add --detach $isolated 32dc7787eeefd5359cf52c451e9e88c0a14cd989
git -C $isolated apply (Join-Path $delivery 'web-cutoff-integration.patch')
Copy-Item -LiteralPath (Join-Path $delivery 'proof-only.js') -Destination (Join-Path $isolated 'proof-only.js')
npm.cmd --prefix $isolated run build
$edge = Join-Path ${env:ProgramFiles(x86)} 'Microsoft\Edge\Application\msedge.exe'
$result = Join-Path $delivery ('web-cutoff-rerun-' + [guid]::NewGuid().ToString('N') + '.json')
node (Join-Path $delivery 'web-cutoff-bench.mjs') (Join-Path $isolated 'dist') $edge $result 3
~~~

The browser harness uses Node's built-in HTTP and WebSocket support. The static build uses the checked-in client assets. The focused unit suite additionally used npm's offline cache and passed 17 tests.

~~~powershell
Push-Location $isolated
try {
  npm.cmd ci --offline --ignore-scripts --no-audit --no-fund
  node --test tests/rules.test.mjs tests/endgame.test.mjs tests/detour.test.mjs tests/claustrophobia.test.mjs
  git diff --check
} finally {
  Pop-Location
}
~~~

The repository HEAD and the SHA-256 hashes of both pre-existing untracked files matched their initial values after the test. All modifications were in the detached worktree and local delivery directory.

