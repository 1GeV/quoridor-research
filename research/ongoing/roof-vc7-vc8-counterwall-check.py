"""Exact local obstruction to two shortest-pawn-plus-one-wall funnel plans.

For each tested root, the script replays the full legal history, a proposed
A pawn start, and a concrete legal B counterwall. It then exhausts every
legal A wall on the repair turn. For each, it gives a legal B reply after
which the existing bridge-protected-path search finds no route of at most
eight pawn actions. This refutes that restricted repair class only.
"""
from collections import Counter
from pathlib import Path
from runpy import run_path
import json

HERE=Path(__file__).resolve().parent
F=run_path(str(HERE/"frontier-verify.py"))
P=run_path(str(HERE/"frontier-roof-protected-detour.py"))
R=F["rules"]; actions=F["actions"]; identity=lambda *xs:xs
cell=R["cell"]; sq=lambda p:chr(96+p[0])+str(p[1])
edge,movable,deleted=R["edge"],R["movable"],R["deleted"]
goal_dist=lambda p,layout,goal:min((d for q,d in P["dist"](deleted(layout),(p,)).items() if q[1]==goal),default=99)
wall_name=lambda w:w[0]+chr(96+w[1])+str(w[2])
cases={x["name"]:x for x in json.loads((HERE/"frontier-roof-six-cases.json").read_text(encoding="utf-8-sig"))}
TESTS=(("Vc7","d7","Hd6"),("Vc7","e8","Vc5"),
       ("Vc8","d7","Vc6"),("Vc8","e8","Vc6"))


def replay(case_name):
    state=(cell("e1"),cell("e9"),0,(10,10),())
    for label in cases[case_name]["history"]:
        state=dict(actions(state,identity))[label]
    a,b,turn,stock,layout=state
    assert (sq(a),sq(b),turn,stock)==("d8","h4",0,(5,6))
    return state


def reply_label(state,label):
    choices=dict(actions(state,identity))
    assert label in choices
    child=choices[label]
    assert not isinstance(child,str)
    return child


def audit_one(case_name,first,b_attack):
    root=replay(case_name)
    a,b,turn,stocks,layout=root
    before=goal_dist(a,layout,9)
    after_first=reply_label(root,first)
    aa,bb,tt,ss,ll=after_first
    assert aa in set(movable(a,b,deleted(layout)))
    first_dist=goal_dist(aa,ll,9)
    b_dist_before=goal_dist(bb,ll,1)
    after_attack=reply_label(after_first,b_attack)
    aaa,bbb,ttt,sss,lll=after_attack
    attacked_dist=goal_dist(aaa,lll,9)
    b_dist_after=goal_dist(bbb,lll,1)
    assert attacked_dist>first_dist and b_dist_after is not None

    # Every legal A wall reply to the concrete B attack is tried.
    a_actions=dict(actions(after_attack,identity))
    repair_labels=sorted(k for k in a_actions if k[0] in "HV")
    failures={}
    successes={}
    for repair in repair_labels:
        after_repair=a_actions[repair]
        b_actions=dict(actions(after_repair,identity))
        for b_reply,child in b_actions.items():
            if isinstance(child,str):
                failures[repair]={"B_reply":b_reply,"reason":child}
                break
            ca,cb,ct,cs,cl=child
            path=P["protected_path"](ca,cb,cl,cs[1],8)
            if path is None:
                failures[repair]={"B_reply":b_reply,"reason":"no bridge-protected path within 8 A pawn moves"}
                break
            successes.setdefault(repair,{})[b_reply]=path

    assert len(failures)==len(repair_labels), "A one-wall repair family unexpectedly has a universal certificate"
    assert not successes
    return {
      "initial_B_reply":case_name,
      "A_tested_pawn_start":first,
      "B_counterwall":b_attack,
      "A_distance_before_start":before,
      "A_distance_after_start":first_dist,
      "A_distance_after_counterwall":attacked_dist,
      "B_distance_before_counterwall":b_dist_before,
      "B_distance_after_counterwall":b_dist_after,
      "A_legal_wall_repairs_exhausted":len(repair_labels),
      "every_repair_has_concrete_B_reply_against_protected_suffix":True,
      "failure_reply_histogram":dict(Counter(v["B_reply"] for v in failures.values())),
      "repair_counterreply_examples":dict(list(failures.items())[:8]),
      "scope":"Does not rule out A pawn adaptation, two or more further A walls, or a route that is not immediately bridge-protected."
    }


def main():
    results=[audit_one(*test) for test in TESTS]
    assert len(results)==4
    return {
      "exact_history_source":"frontier-roof-six-cases.json, replayed from standard opening",
      "quantifiers":"For each of two specified B replies (Vc7 then Vc8), the named A pawn start is followed by one named legal B wall. After that, for every legal A wall, the output gives a legal B reply that defeats the class of immediate bridge-protected pawn suffixes of length at most eight.",
      "results":results
    }

if __name__=="__main__":
    print(json.dumps(main(),indent=2))


