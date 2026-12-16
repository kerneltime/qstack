import Quint

/-! Two-phase commit: `consistency` for every set of participants, and an every-size witness that the
coordinator can abort. Changed by qstack from quint-co/quint@18a70955 `lean/Tests/TwoPhaseCommitSteps.lean`
(Apache-2.0, Informal Systems; see ../../../third_party/quint/LICENSE): pointed at the properties module, and
the witness added. `quint verify --proofs` checks only `consistency_holds`; the `#guard_msgs` audit at the end
fails the build when `aborted_witness` rests on anything beyond Lean's standard axioms. -/

quint_module "props.qnt" (main := props)
  (declared := false) (invariants := [consistency])

#gen_steps

structure Inv (ps : Std.ExtTreeSet String compare) (s : State (FieldAbstractType ps)) : Prop where
  consistency : ∀ q ∈ Quint.Set.tuples2 ps ps,
    ¬(Quint.Map.get s.stages q.1 = .Committed ∧ Quint.Map.get s.stages q.2 = .Aborted)
  stageDomain : ∀ p, p ∈ s.stages ↔ p ∈ ps
  votesSubset : ∀ p ∈ s.votes, p ∈ ps
  votesSent : ∀ p ∈ s.votes, Message.ParticipantPrepared p ∈ s.messages
  sentNotWorking : ∀ p ∈ ps, Message.ParticipantPrepared p ∈ s.messages → Quint.Map.get s.stages p ≠ .Working
  commitMsg : Message.CoordinatorCommit ∈ s.messages ↔ s.coordinatorStage = .Committed
  abortMsg : Message.CoordinatorAbort ∈ s.messages ↔ s.coordinatorStage = .Aborted
  commitHasAllVotes : s.coordinatorStage = .Committed → ∀ p, p ∈ s.votes ↔ p ∈ ps
  committedNeedsMsg : ∀ p ∈ ps, Quint.Map.get s.stages p = .Committed → Message.CoordinatorCommit ∈ s.messages
  abortedPrepared : ∀ p ∈ ps, Quint.Map.get s.stages p = .Aborted → Message.ParticipantPrepared p ∈ s.messages →
    Message.CoordinatorAbort ∈ s.messages

theorem inv_init {ps} {th : Theory ps} {s} (h : Initial th s) : Inv ps s := by
  cases h
  constructor <;> grind

theorem inv_step {ps} {th : Theory ps} {s s'} (h : Inv ps s) (hs : Step th s s') : Inv ps s' := by
  rcases h with ⟨h0, h1, h2, h3, h4, h5, h6, h7, h8, h9⟩
  cases hs <;> constructor <;> grind

theorem consistency_holds : holds% consistency := by
  intro ps th st hr
  exact (reachable_induction (P := fun _ s => Inv ps s) (fun _ _ _ hi => inv_init hi)
    (fun _ _ _ _ hP hst => inv_step hP hst) th st hr).consistency

/-- The converse of `#gen_steps` for the initializer: an `Initial` state is an initial state of Veil's
transition system. It unfolds names Veil generates, so a Veil upgrade may need it changed. -/
theorem init_ok {ps} {th : Theory ps} {s} (h : Initial th s) : (relationalTransitionSystem ps).init th s := by
  cases h
  simp only [relationalTransitionSystem, Init, initializer.ext.tr]
  dsimp -failIfUnchanged +instances only [FieldRepresentation.get, FieldRepresentation.setSingle, getFrom,
    setIn, id, CanonicalField.set, IteratedArrow.curry, IteratedArrow.uncurry, FieldUpdatePat.match,
    IteratedProd.patCmp, Option.elim, ↓reduceIte]
  simp

/-- The converse of `#gen_steps` for `decidesOnAbort`. -/
theorem abort_ok {ps} {th : Theory ps} {s} (h : s.coordinatorStage = .Working) :
    (relationalTransitionSystem ps).next th s
      { s with coordinatorStage := .Aborted,
               messages := Quint.Set.union s.messages (Quint.Set.ofList [Message.CoordinatorAbort]) } := by
  refine ⟨Label.decidesOnAbort, ?_⟩
  simp only [relationalTransitionSystem, Next, NextAct, decidesOnAbort.ext.derived_eq, decidesOnAbort.ext.tr]
  dsimp -failIfUnchanged +instances only [FieldRepresentation.get, FieldRepresentation.setSingle, getFrom,
    setIn, id, CanonicalField.set, IteratedArrow.curry, IteratedArrow.uncurry, FieldUpdatePat.match,
    IteratedProd.patCmp, Option.elim, ↓reduceIte]
  simp [h]

/-- For every set of participants that the module's assumptions accept, a reachable state has the
coordinator aborted. -/
theorem aborted_witness (ps : Std.ExtTreeSet String compare) (th : Theory ps)
    (has : (relationalTransitionSystem ps).assumptions th) :
    ∃ st, (relationalTransitionSystem ps).reachable th st ∧ st.coordinatorStage = .Aborted :=
  ⟨_, .step _ _ (.init _ has (init_ok Initial.init)) (abort_ok rfl), rfl⟩

/-- The assumptions hold for every set of participants, so the witness is not vacuous. -/
theorem assumptions_hold (ps : Std.ExtTreeSet String compare) (th : Theory ps) :
    (relationalTransitionSystem ps).assumptions th := by
  simp [relationalTransitionSystem, Assumptions]

/-- info: 'props.aborted_witness' depends on axioms: [propext, Classical.choice, Quot.sound] -/
#guard_msgs in
#print axioms aborted_witness

end props
