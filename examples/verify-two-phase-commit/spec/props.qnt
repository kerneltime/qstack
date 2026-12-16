// Two-phase commit: the properties, apart from the model. `participants` stays open; the proof covers every
// set of participants, and instance.qnt fixes one set for bounded runs. Changed by qstack from
// quint-co/quint@18a70955 (Apache-2.0, Informal Systems; see ../../../third_party/quint/LICENSE).
module props {
  // Imported without an instance and exported, so that an instance of this module can run the model's
  // actions. quint does not export an instantiated import.
  import two_phase_commit.* from "./model"
  export two_phase_commit.*

  /// No participant commits while another aborts
  invariant consistency = tuples(participants, participants).forall(((p1, p2)) =>
    not(stages.get(p1) == Committed and stages.get(p2) == Aborted)
  )

  /// Witness: the coordinator can abort. Proved for every size in Proof.lean.
  val abortedReached = coordinatorStage == Aborted

  /// Witness: every participant can commit. Checked on the bounded instance only.
  val allCommitted = participants.forall(p => stages.get(p) == Committed)
}
