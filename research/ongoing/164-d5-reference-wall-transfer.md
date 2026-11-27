# Stage 164. Keeping one early wall in the reference

After d5 and c5 in the V(c,8) history, there are 3,890 distinct layouts following two B wall moves other than V(c,4). Stage 163 proves 2,467 of these layouts with one common b5 policy. This stage certifies 443 more. The cumulative coverage is 2,910 layouts with 980 still open.

For each of six selected walls, the verifier checks a complete b5 reference policy with that wall already installed. The other early wall transfers under the Stage 163 criteria. The layout, squares, reserves (4,3) and turn agree in each legal order. Two further layouts transfer from the exact V(a,7) certificate in Stage 162. The 443 newly certified layouts all win by half-turn 61.

| Wall retained in reference | Newly covered layouts |
| --- | ---: |
| H(a,8) | 72 |
| H(b,7) | 80 |
| V(a,8) | 71 |
| V(b,7) | 77 |
| V(b,8) | 77 |
| V(d,3) | 64 |
| V(a,7), via Stage 162 | 2 |

The route test checks both goal components after installing a proposed A wall, and accounts for every future legal B reply. The report records each assigned reference wall, the bound and the remaining pairs.

```powershell
Set-Location '../ongoing'
& 'python' -B '164-verify-d5-reference-wall-transfer.py'
```

[Verifier](164-verify-d5-reference-wall-transfer.py) · [Policies and remaining pairs](164-d5-reference-wall-transfer-check.json)
