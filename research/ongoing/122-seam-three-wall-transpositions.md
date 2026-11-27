# Stage 122. Transpositions after B's immediate third wall

Apply the Stage 113 approach to the 2,834 projected two-wall layouts with prescribed start b5. After B places another wall, A is at b5 with reserves (3,1), A has the turn, and B belongs to the four-step projection filtered by the goal routes on the actual board. The state depends on the three placed walls and B's square. The order in which those three walls were placed imposes no further restriction on a winning policy quantified over the entire projection.

The verifier groups the immediate wall replies by the unordered triple of their three slots. It checks reference leaves for every candidate order until one certifies the group. It also imports the covered pairs of Stages 120–121. An actual legal continuation belongs to the common projection and has the required goals and stocks, so any proof for its group is sufficient. The known policy bound of seventeen half-turns for the wall branch still holds.

The bounded audit discharges 76,119 groups and leaves 1,389 open. This rearranges the remaining obligations without closing any additional entire two-wall layout. The 764 unresolved layouts in the b5 family are recorded with their remaining replies.

```powershell
Set-Location '../ongoing'
& 'python' -B '122-verify-seam-three-wall-transpositions.py'
```

[Checker](122-verify-seam-three-wall-transpositions.py) · [Open triples by parent pair](122-seam-three-wall-transpositions-check.json)

