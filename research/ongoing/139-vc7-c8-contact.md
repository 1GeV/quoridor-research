# Stage 139. An adaptive win from c6/c7 after the V(c,7) west crossing

At half-turn 58 of the recorded standard history, A is at c6 and B is at c7. A has the turn and the reserves are (3,4). A forces a win by half-turn 71 against every legal B continuation. The recorded suffix after the Stage 138 c4/c3 arrival is B c5, A jumps to c6, B c7.

A jumps to c8. All 87 legal B replies are enumerated. After 86 of them A has an immediate goal move. When B plays c9, the back edge of the board prevents a straight jump and A has both diagonal goal moves b9 and d9. H(b,8) closes the immediate goal edge from c8.

After H(b,8), A plays b8. The checker enumerates all 83 legal B replies. After 82 replies, A follows b8–a8–a9. V(a,8) is the sole exception. Against that wall, A places V(b,7) and follows b8–b7–a7–a8–a9. Both routes are verified against every later legal continuation, including walls, with the stocks at the corresponding leaf.

The fixed-route check enumerates compatible walls deleting any remaining route edge at each reply. It rejects the certificate unless every such wall would disconnect A from row 9 or every possible B square from row 1. A later wall can only delete edges and make slots incompatible. Thus previously excluded cutting walls cannot become legal for an actual B square in the projected set. The projection includes stays, ordinary neighbors and all two-edge paths through A on the reference graph. It covers diagonals enabled by edge deletion even if they would be unavailable on the reference graph itself. At each step the checker excludes B reaching row 1 or occupying a route square needed for the next move. For the V(b,7) action it also checks placement legality before projecting B’s reply.

The worst branch uses seven A actions, including one wall. The c4/c3 arrival before B chooses c5 still needs coverage of other replies. In particular, after A jumps from c4 to c6, the B wall replies require their own continuations.

```powershell
Set-Location '../ongoing'
& 'python' -B '139-verify-vc7-c8-contact.py'
```

[Verifier](139-verify-vc7-c8-contact.py) · [Exact history and bounds](139-vc7-c8-contact-check.json)
