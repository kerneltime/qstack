// Hazard variant of ../model.qnt (Apache-2.0, Informal Systems; see ../../../../third_party/quint/LICENSE).
// The one change: the coordinator can never decide to abort. The abort path is gone, so the `abortedReached`
// witness must be lost.
module two_phase_commit {
  const participants: Set[str]

  type Stage = Working | Prepared | Committed | Aborted
  type Message =
    | CoordinatorAbort
    | CoordinatorCommit
    | ParticipantPrepared(str)

  var stages: str -> Stage
  var coordinatorStage: Stage
  var votes: Set[str]
  var messages: Set[Message]

  action init = all {
    stages' = participants.mapBy(p => Working),
    coordinatorStage' = Working,
    votes' = Set(),
    messages' = Set(),
  }

  action receivesVote(p: str): bool = all {
    coordinatorStage == Working,
    messages.contains(ParticipantPrepared(p)),
    votes' = votes.union(Set(p))
  }

  action decidesOnCommit = all {
    coordinatorStage == Working,
    votes == participants,
    coordinatorStage' = Committed,
    messages' = messages.union(Set(CoordinatorCommit))
  }

  action decidesOnAbort = all {
    false,
    coordinatorStage' = Aborted,
    messages' = messages.union(Set(CoordinatorAbort))
  }

  action prepares(p: str): bool = all {
    stages.get(p) == Working,
    stages' = stages.put(p, Prepared),
    messages' = messages.union(Set(ParticipantPrepared(p)))
  }

  action aborts(p: str): bool = all {
    or {
      stages.get(p) == Working,
      messages.contains(CoordinatorAbort),
    },
    stages' = stages.put(p, Aborted),
    messages' = messages
  }

  action commits(p: str): bool = all {
    messages.contains(CoordinatorCommit),
    stages' = stages.put(p, Committed),
    messages' = messages
  }

  action step = any {
    all {
      nondet p = participants.oneOf()
      any { prepares(p), aborts(p), commits(p) },
      coordinatorStage' = coordinatorStage,
      votes' = votes,
    },
    all {
      any { decidesOnCommit, decidesOnAbort },
      votes' = votes,
      stages' = stages,
    },
    all {
      nondet p = participants.oneOf()
      receivesVote(p),
      coordinatorStage' = coordinatorStage,
      stages' = stages,
      messages' = messages,
    }
  }
}
