import Lean

namespace LastWall

/-- A geometrically possible pawn step with its required open edges.
    A diagonal has a blocker only if the straight continuation lies on the board. -/
structure Template (Edge : Type) where
  positive : List Edge
  blocker : Option Edge

def Subgraph (base actual : Edge → Prop) : Prop :=
  ∀ e, actual e → base e

def Pos (openEdge : Edge → Prop) (move : Template Edge) : Prop :=
  ∀ e, e ∈ move.positive → openEdge e

def Enabled (openEdge : Edge → Prop) (move : Template Edge) : Prop :=
  Pos openEdge move ∧ ∀ e, move.blocker = some e → ¬openEdge e

theorem enabled_of_keep_positive {base actual : Edge → Prop} {move : Template Edge}
    (sub : Subgraph base actual) (old : Enabled base move) (keep : Pos actual move) :
    Enabled actual move :=
  ⟨keep, fun e he hopen => old.2 e he (sub e hopen)⟩

def Legal (openEdge : Edge → Prop) (templates : State → Template Edge → Prop)
    (dest : State) : Prop :=
  ∃ move, templates dest move ∧ Enabled openEdge move

/-- Outside a represented destination, a base-open continuation cannot be
    deleted while the positive edges of the diagonal all survive. -/
def GainGuard (base actual : Edge → Prop) (templates : State → Template Edge → Prop)
    (represented : State → Prop) : Prop :=
  ∀ dest move, templates dest move → ¬represented dest →
    ∀ e, move.blocker = some e → base e → Pos actual move → actual e

theorem gainGuard_iff_covered
    {base actual : Edge → Prop} {templates : State → Template Edge → Prop}
    {represented : State → Prop} (sub : Subgraph base actual)
    (oldCovered : ∀ dest, Legal base templates dest → represented dest) :
    GainGuard base actual templates represented ↔
      ∀ dest, Legal actual templates dest → represented dest := by
  classical
  constructor
  · intro guard dest ⟨move, geom, enabled⟩
    apply Classical.byContradiction
    intro outside
    have notOld : ¬Enabled base move := fun old =>
      outside (oldCovered dest ⟨move, geom, old⟩)
    apply notOld
    refine ⟨fun e he => sub e (enabled.1 e he), ?_⟩
    intro e hb hbase
    exact enabled.2 e hb (guard dest move geom outside e hb hbase enabled.1)
  · intro covered dest move geom outside e hb _ positive
    apply Classical.byContradiction
    intro removed
    have enabled : Enabled actual move := ⟨positive, by
      intro f hf
      have same : e = f := Option.some.inj (hb.symm.trans hf)
      simpa [← same] using removed⟩
    exact outside (covered dest ⟨move, geom, enabled⟩)

/-- A sufficient set-style check. Candidate blockers of unrepresented
    diagonals with all positives base-open must survive. -/
def KeepExposed (base actual : Edge → Prop) (templates : State → Template Edge → Prop)
    (represented : State → Prop) : Prop :=
  ∀ dest move, templates dest move → ¬represented dest →
    ∀ e, move.blocker = some e → base e → Pos base move → actual e

theorem gainGuard_of_keepExposed
    {base actual : Edge → Prop} {templates : State → Template Edge → Prop}
    {represented : State → Prop} (sub : Subgraph base actual)
    (keep : KeepExposed base actual templates represented) :
    GainGuard base actual templates represented :=
  fun dest move geom outside e hb hopen positive =>
    keep dest move geom outside e hb hopen (fun f hf => sub f (positive f hf))


/-- Abstract form of a single matching deletion on a square grid.  A
    continuation and the positive edges of its diagonal share a vertex. -/
def KeepsPosWhenBlocking (base actual : Edge → Prop)
    (templates : State → Template Edge → Prop) : Prop :=
  ∀ dest move, templates dest move →
    ∀ e, move.blocker = some e → base e → ¬actual e → Pos base move → Pos actual move

theorem keepExposed_iff_gainGuard
    {base actual : Edge → Prop} {templates : State → Template Edge → Prop}
    {represented : State → Prop} (sub : Subgraph base actual)
    (matching : KeepsPosWhenBlocking base actual templates) :
    KeepExposed base actual templates represented ↔
    GainGuard base actual templates represented := by
  refine ⟨gainGuard_of_keepExposed sub, ?_⟩
  intro guard dest move geom outside e hb oldOpen oldPos
  apply Classical.byContradiction
  intro removed
  exact removed (guard dest move geom outside e hb oldOpen
    (matching dest move geom e hb oldOpen removed oldPos))


theorem keepsPosWhenBlocking_of_matching
    {base actual : Edge → Prop} {templates : State → Template Edge → Prop}
    (incident : Edge → Edge → Prop)
    (diagonal : ∀ dest move, templates dest move → ∀ e, move.blocker = some e →
      ∀ f, f ∈ move.positive → f ≠ e ∧ incident e f)
    (matching : ∀ e f, e ≠ f → incident e f →
      base e → ¬actual e → base f → actual f) :
    KeepsPosWhenBlocking base actual templates := by
  intro dest move geom e hb oldOpen removed oldPositive f hf
  obtain ⟨distinct, meet⟩ := diagonal dest move geom e hb f hf
  exact matching e f (Ne.symm distinct) meet oldOpen removed (oldPositive f hf)

/-- An exposed continuation is necessary even under a singleton deletion,
    provided it is not one of the two positive edges. -/
theorem singleton_deletion_exposes
    {base : Edge → Prop} {templates : State → Template Edge → Prop}
    {dest : State} {move : Template Edge} {e : Edge}
    (geom : templates dest move) (hb : move.blocker = some e)
    (positive : Pos base move) (distinct : e ∉ move.positive) :
    Legal (fun f => base f ∧ f ≠ e) templates dest := by
  refine ⟨move, geom, ?_⟩
  constructor
  · intro f hf
    refine ⟨positive f hf, ?_⟩
    intro eq
    exact distinct (eq ▸ hf)
  · intro f hf opened
    exact opened.2 (Option.some.inj (hf.symm.trans hb))

/-- The state may retain a history of the attacker's wall placements.
    Turn and terminal flags are independent of the distinguished last wall. -/
structure Rules (State Edge : Type) where
  won : State → Prop
  attacking : State → Prop
  defending : State → Prop
  openEdge : State → Edge → Prop
  pawn : State → State → Template Edge → Prop
  attackWall : State → State → Prop

/-- The height index bounds the number of remaining half-turns. -/
inductive Tree (State : Type) : Nat → Type
  | win : Tree State n
  | attack (next : State) (child : Tree State n) : Tree State (n + 1)
  | defend (represented : State → Prop)
      (children : (next : State) → represented next → Tree State n) : Tree State (n + 1)

def Valid (rules : Rules State Edge) : {n : Nat} → State → Tree State n → Prop
  | _, s, .win => rules.won s
  | _, s, .attack next child =>
      rules.attacking s ∧
      (Legal (rules.openEdge s) (rules.pawn s) next ∨ rules.attackWall s next) ∧
      Valid rules next child
  | _, s, .defend represented children =>
      rules.defending s ∧ (∃ next, Legal (rules.openEdge s) (rules.pawn s) next) ∧
      ∀ next, Legal (rules.openEdge s) (rules.pawn s) next →
        ∃ hm : represented next, Valid rules next (children next hm)

/-- Base coverage is checked at every stored node.  Standard trees store one
    child for every base-legal defense. -/
def BaseCovered (base : Rules State Edge) : {n : Nat} → State → Tree State n → Prop
  | _, _, .win => True
  | _, _, .attack next child => BaseCovered base next child
  | _, s, .defend represented children =>
      (∀ next, Legal (base.openEdge s) (base.pawn s) next → represented next) ∧
      ∀ next (hm : represented next), BaseCovered base next (children next hm)

def Audit (base actual : Rules State Edge) : {n : Nat} → State → Tree State n → Prop
  | _, s, .win => actual.won s
  | _, s, .attack next child =>
      actual.attacking s ∧
      (Legal (actual.openEdge s) (actual.pawn s) next ∨ actual.attackWall s next) ∧
      Audit base actual next child
  | _, s, .defend represented children =>
      actual.defending s ∧ (∃ next, Legal (actual.openEdge s) (actual.pawn s) next) ∧
      GainGuard (base.openEdge s) (actual.openEdge s) (actual.pawn s) represented ∧
      ∀ next (hm : represented next), Legal (actual.openEdge s) (actual.pawn s) next →
        Audit base actual next (children next hm)

theorem audit_iff_replay {base actual : Rules State Edge}
    (sub : ∀ s, Subgraph (base.openEdge s) (actual.openEdge s))
    (sameTemplates : actual.pawn = base.pawn)
    {n : Nat} (tree : Tree State n) (s : State) (baseCovered : BaseCovered base s tree) :
    Audit base actual s tree ↔ Valid actual s tree := by
  induction tree generalizing s with
  | win => rfl
  | attack next child ih =>
    simp only [Audit, Valid, ih next baseCovered]
  | defend represented children ih =>
    obtain ⟨covered, coveredChildren⟩ := baseCovered
    have guard := gainGuard_iff_covered (sub s)
      (templates := actual.pawn s) (represented := represented) (by
        rw [sameTemplates]
        exact covered)
    constructor
    · rintro ⟨turn, nonempty, safe, validated⟩
      refine ⟨turn, nonempty, ?_⟩
      intro next legal
      have hm := guard.mp safe next legal
      exact ⟨hm, (ih next hm next (coveredChildren next hm)).mp (validated next hm legal)⟩
    · rintro ⟨turn, nonempty, validated⟩
      refine ⟨turn, nonempty, guard.mpr (fun next legal => ?_), ?_⟩
      · exact (validated next legal).choose
      · intro next hm legal
        obtain ⟨hm', ok⟩ := validated next legal
        exact (ih next hm next (coveredChildren next hm)).mpr ok

def ForcesBy (rules : Rules State Edge) : Nat → State → Prop
  | 0, s => rules.won s
  | n + 1, s =>
      rules.won s ∨
      (rules.attacking s ∧ ∃ next,
        (Legal (rules.openEdge s) (rules.pawn s) next ∨ rules.attackWall s next) ∧
        ForcesBy rules n next) ∨
      (rules.defending s ∧ (∃ next, Legal (rules.openEdge s) (rules.pawn s) next) ∧
        ∀ next, Legal (rules.openEdge s) (rules.pawn s) next → ForcesBy rules n next)

theorem valid_implies_forcesBy {rules : Rules State Edge}
    {n : Nat} (tree : Tree State n) (s : State) (valid : Valid rules s tree) :
    ForcesBy rules n s := by
  induction tree generalizing s with
  | @win n =>
    cases n with
    | zero => exact valid
    | succ n => exact Or.inl valid
  | attack next child ih =>
    obtain ⟨turn, legal, rest⟩ := valid
    exact Or.inr (Or.inl ⟨turn, next, legal, ih next rest⟩)
  | defend represented children ih =>
    obtain ⟨turn, nonempty, allReplies⟩ := valid
    apply Or.inr ∘ Or.inr
    refine ⟨turn, nonempty, ?_⟩
    intro next legal
    obtain ⟨hm, validChild⟩ := allReplies next legal
    exact ih next hm next validChild

theorem audit_implies_forcesBy {base actual : Rules State Edge}
    (sub : ∀ s, Subgraph (base.openEdge s) (actual.openEdge s))
    (sameTemplates : actual.pawn = base.pawn)
    {n : Nat} (tree : Tree State n) (s : State) (baseCovered : BaseCovered base s tree)
    (audited : Audit base actual s tree) : ForcesBy actual n s :=
  valid_implies_forcesBy tree s ((audit_iff_replay sub sameTemplates tree s baseCovered).mp audited)

namespace Example

abbrev Cell := Int × Int
abbrev GridEdge := Int × Int

def cellId (cell : Cell) : Int := 9 * (cell.2 - 1) + cell.1

def edge (first second : Cell) : GridEdge :=
  (min (cellId first) (cellId second), max (cellId first) (cellId second))

def offset (cell direction : Cell) : Cell :=
  (cell.1 + direction.1, cell.2 + direction.2)

def inside (cell : Cell) : Bool :=
  decide (1 ≤ cell.1 ∧ cell.1 ≤ 9 ∧ 1 ≤ cell.2 ∧ cell.2 ≤ 9)

def directions : List Cell := [(-1, 0), (1, 0), (0, -1), (0, 1)]

def candidates (active inactive : Cell) : List (Cell × Template GridEdge) :=
  directions.flatMap fun direction =>
    let middle := offset active direction
    if !inside middle then []
    else if middle != inactive then [(middle, ⟨[edge active middle], none⟩)]
    else
      let straight := offset middle direction
      let continuation := edge middle straight
      let sideDirection := (direction.2, direction.1)
      let left := offset middle sideDirection
      let right := offset middle (-sideDirection.1, -sideDirection.2)
      let across := edge active middle
      let blocker := if inside straight then some continuation else none
      (if inside straight then [(straight, ⟨[across, continuation], none⟩)] else []) ++
        ([left, right].filter inside).map (fun side =>
          (side, ⟨[across, edge middle side], blocker⟩))

def enabledB (openEdge : GridEdge → Bool) (move : Template GridEdge) : Bool :=
  move.positive.all openEdge &&
    (match move.blocker with | none => true | some e => !openEdge e)

theorem enabledB_iff (openEdge : GridEdge → Bool) (move : Template GridEdge) :
    enabledB openEdge move = true ↔ Enabled (fun e => openEdge e = true) move := by
  rcases move with ⟨positive, blocker⟩
  cases blocker <;> simp [enabledB, Enabled, Pos, List.all_eq_true]

def replies (deleted : List GridEdge) (active inactive : Cell) : List Cell :=
  ((candidates active inactive).filter fun (_, move) =>
    enabledB (fun e => !deleted.contains e) move).map Prod.fst

theorem mem_replies_iff (deleted : List GridEdge) (active inactive dest : Cell) :
    dest ∈ replies deleted active inactive ↔
      Legal (fun e => (!deleted.contains e) = true)
        (fun next move => (next, move) ∈ candidates active inactive) dest := by
  unfold replies Legal
  constructor
  · intro h
    rcases List.mem_map.mp h with ⟨⟨next, move⟩, hfiltered, hdest⟩
    change next = dest at hdest
    subst next
    have hparts := List.mem_filter.mp hfiltered
    exact ⟨move, hparts.1, (enabledB_iff _ _).mp hparts.2⟩
  · rintro ⟨move, geom, enabled⟩
    exact List.mem_map.mpr ⟨(dest, move),
      List.mem_filter.mpr ⟨geom, (enabledB_iff _ _).mpr enabled⟩, rfl⟩

def horizontal (col row : Int) : List GridEdge :=
  [edge (col, row) (col, row + 1), edge (col + 1, row) (col + 1, row + 1)]

def vertical (col row : Int) : List GridEdge :=
  [edge (col, row) (col + 1, row), edge (col, row + 1) (col + 1, row + 1)]

def oldWalls : List GridEdge :=
  ([1, 3, 5, 7].flatMap (vertical 1)) ++
  ([1, 3, 5, 7].flatMap (vertical 2)) ++ vertical 3 1

def exposingWall : List GridEdge := vertical 5 8
def harmlessWall : List GridEdge := horizontal 3 8
def chosenEdges : List GridEdge := [edge (5, 7) (5, 8), edge (5, 8) (5, 9)]
def sensitive : List GridEdge := chosenEdges ++ [edge (5, 8) (6, 8)]
def oldReplies : List Cell := [(3, 8), (6, 8), (4, 7), (4, 9)]

theorem baseDefense : replies oldWalls (4, 8) (5, 8) = oldReplies := by decide

theorem exposedDefense :
    replies (oldWalls ++ exposingWall) (4, 8) (5, 8) =
      [(3, 8), (5, 9), (5, 7), (4, 7), (4, 9)] := by decide

theorem harmlessDefense :
    replies (oldWalls ++ harmlessWall) (4, 8) (5, 8) =
      [(3, 8), (6, 8), (4, 7)] := by decide

def fixedAttackWorks (deleted : List GridEdge) (opponentChoices : List Cell) : Bool :=
  (replies deleted (5, 7) (4, 8)).contains (5, 8) &&
    opponentChoices.all (fun blue => (replies deleted (5, 8) blue).contains (5, 9))

theorem baseFixedCertificate : fixedAttackWorks oldWalls oldReplies = true := by decide

/-- Every old planned attack still works even if checked at all old branches. -/
theorem oldAttacksSurvive :
    fixedAttackWorks (oldWalls ++ exposingWall) oldReplies = true := by decide

theorem exposingWallAvoidsPositive :
    exposingWall.all (fun e => !chosenEdges.contains e) = true := by decide

theorem exposingWallBreaksFixedCertificate :
    fixedAttackWorks (oldWalls ++ exposingWall)
      (replies (oldWalls ++ exposingWall) (4, 8) (5, 8)) = false := by decide

theorem addedGoalOccupation :
    (5, 9) ∈ replies (oldWalls ++ exposingWall) (4, 8) (5, 8) ∧
    (5, 9) ∉ replies (oldWalls ++ exposingWall) (5, 8) (5, 9) ∧
    (4, 9) ∈ replies (oldWalls ++ exposingWall) (5, 8) (5, 9) := by decide

theorem strictRefinement :
    edge (4, 8) (4, 9) ∈ harmlessWall ∧
    harmlessWall.all (fun e => !sensitive.contains e) = true ∧
    fixedAttackWorks (oldWalls ++ harmlessWall)
      (replies (oldWalls ++ harmlessWall) (4, 8) (5, 8)) = true := by decide

theorem repairedCertificate :
    let deleted := oldWalls ++ exposingWall
    (replies deleted (5, 7) (4, 8)).contains (5, 8) = true ∧
    (replies deleted (4, 8) (5, 8)).all (fun blue =>
      (replies deleted (5, 8) blue).contains (if blue = (5, 9) then (4, 9) else (5, 9))) = true :=
  by decide

#eval ("base replies", replies oldWalls (4, 8) (5, 8))
#eval ("replies after V(e,8)", replies (oldWalls ++ exposingWall) (4, 8) (5, 8))
#eval ("replies after H(c,8)", replies (oldWalls ++ harmlessWall) (4, 8) (5, 8))

end Example

#print axioms audit_iff_replay
#print axioms audit_implies_forcesBy
#print axioms keepExposed_iff_gainGuard
#print axioms keepsPosWhenBlocking_of_matching
#print axioms singleton_deletion_exposes
#print axioms Example.exposingWallBreaksFixedCertificate
#print axioms Example.strictRefinement
#print axioms Example.mem_replies_iff
#print axioms Example.repairedCertificate

end LastWall

