# Coordination: owner-initiated discard of a terminal request (aros-inference, from aros-agents SE1 R1)

Status: open, recorded 2026-12-14 by Claude (aros-agents SE1 session) at the
owner's request. **aros-inference is not modified**: this is a technical
proposal for the aros-inference project to review, adopt, change or reject
before any implementation (owner decision, 2026-12-14).

## Proposal

[aros-agents `docs/se1-inf-discard-request-proposal.md`](https://github.com/JJDSNT/aros-agents/blob/main/docs/se1-inf-discard-request-proposal.md):
an appended `InfDiscardRequest(context, id, &final)` that reclaims a
**terminal** v4 request whose completion record the owner can no longer
acknowledge (an undelivered or misrouted envelope), returning the terminal
snapshot first. It addresses the owner's five questions: idempotency after
reclaim, ownership of envelopes already delivered, reclamation versus
certainty about effects, concurrency and generation safety with existing
clients, and the absence of unbounded history. Reference revision:
aros-inference `814229f` (inference.library v4).

## Why

Today a v4 slot whose envelope is never acknowledged can only be reclaimed
by owner-task exit (worker abandonment); a busy `InfCloseContext` stops
admission permanently. agents.library D3 now contains such faults (SE1 R1:
reconciliation by poll, R-3 disable) but has to keep the whole cognitive
component until process exit in that case (R-2a, a documented temporary
limitation).

## What aros-agents does without it

Nothing depends on the new operation. D3 would detect it by
inference.library version or revision and keep R-2a otherwise.

## Open for aros-inference

- Whether to adopt it, and which version or revision would carry it.
- Removing an undelivered envelope from the events port versus skipping it
  on dequeue.
- Tests listed in section 6 of the proposal.
