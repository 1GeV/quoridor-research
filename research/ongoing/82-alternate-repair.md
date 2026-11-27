# Stage 82 — Repair after H(b,7)

One of the seven replies left open in [Stage 80](80-roof-wall-repair.md) admits the same nine-half-turn deadline with a different repair. After B plays H(b,7), A steps to c8. Immediate goal arrival remains possible unless B plays H(b,8). In that case V(c,7) and V(c,8) are both legal and either one suffices. The same suffix c8–b8–a8–a9 is protected by the route rule. The earlier H(b,7) removes the southern exits at b8 and c8. A vertical repair closes the eastern exit at c8. The verifier checks the B distance bound including the extra turn after the repair.

The verifier checked all 102 legal replies to c8 and both repairs of H(b,8). This brings the total to 100 of 106 at the predecessor. The six unresolved replies are H(b,8), V(a,7), V(a,8), V(b,7), V(c,7), and V(c,8).

[Checker](82-verify-alternate-repair.py) · [Certificate check](82-alternate-repair-check.json)
