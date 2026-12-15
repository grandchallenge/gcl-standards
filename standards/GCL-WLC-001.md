# GCL-WLC-001 — Continuous workload lifecycle

**Version:** 1.0.0 (candidate for protected admission)
**Authority:** subordinate to INTELLECT, admitted programme rules and GCL-AGENT-CONTINUITY-001.
**Scope:** every continuously executing GCL research service, including dispatchers, evaluators, admission controllers, training supervisors and persistent verification workers, regardless of host or provider.
**Origin:** Human Steward directive, 2026-12-15: drain, checkpoint, quiesce and resume must become requirements for every continuously executing GCL research service.

## 1. Invariants

- No accepted assignment disappears at interruption; every accepted unit has exactly one authoritative disposition.
- No completed logical effect is duplicated. Attempts may repeat only when replay safety is demonstrated; uncertain effects must be reconciled against their authoritative destination.
- No claim, admission, lease or authorization is widened by recovery.
- Process exit, a successful signal, a local file or a green check alone proves neither quiescence nor successful recovery.

Reuse authoritative work records, locks, leases, checkpoint paths, repositories and transport. Do not add a second queue, ledger authority, standing service or review gate. Local maintenance state may be persisted atomically for offline recovery. Preserve source, configuration, input, work identity, evidence and claim boundaries; retain confidential details in existing private custody.

## 2. Operations

Expose equivalent operations through existing service control or CLI, with bounded timeouts, observable progress and machine-readable results. Names are semantic, not a requirement for new HTTP APIs.

**Drain:** Durably close assignment acquisition before acknowledging a maintenance generation. Serialize closure with assignment acceptance. Identify all accepted units, outstanding provider leases, admission intents and child workers. Timers, retry loops, alternate endpoints and process restarts must respect the fence. Finish in-flight units or request cooperative checkpoint. Report blocked work.

**Checkpoint:** Record each accepted unit as committed completion, verified recoverable state with continuation cursor, or verified safe handback to the authoritative queue. Bind repository, exact source SHA, configuration/input identities, assignment ID and attempt/lease. Persist bytes and manifest atomically and durably, validate checksums and dependencies, and demonstrate representative restore. Reconcile uncertain external effects before restart. Retain intents and evidence, including unsuccessful attempts. Never implicitly repeat an unknown-effect write.

**Quiesce:** Prove all work is accounted for, no local worker or in-flight external effect remains, and execution locks and exclusive claims are released or durably handed back. Remote work must stop or reach an independently owned, verified handoff permitted by its authority; host-dependent remote jobs block shutdown. Flush durable state before release. Maintenance fencing persists across lock release and process restart. Bind acknowledgement to current generation, service instance/source and complete custody inventory. Timeout, stale status, unreadable evidence, unknown worker or unresolved effect means BLOCKED, not safe to stop. Never escalate to forced termination to obtain success.

**Resume:** Start with admission closed. Rebind live protected heads, authority, work inventory and exact checkpoint evidence. Reconcile completions, interrupted writes, leases and pending admissions before acquiring new custody or repeating a unit. Reject stale generations, incompatible checkpoints, unverified inputs and superseded work. Restore prerequisite storage, identity, credentials and dependencies; establish singleton ownership or equivalent fencing. Reopen admission only after reconciliation. Repeated resume requests for the same generation must not start another worker or duplicate logical effects. Remain blocked and name the obligation if safe continuation is unproved.

**Status:** Provide fresh lifecycle state, service/instance, source/config identity, generation, admission state, accepted assignment dispositions, workers, locks, effects, checkpoint references and blockers. Bind observation to the current request; verify against authoritative records. Cached status is not shutdown permission.

## 3. Coordination

RUNNING -> DRAINING -> CHECKPOINTING -> QUIESCENT -> RESUMING -> RUNNING.
BLOCKED is a non-success state reachable from any transition. Recover from the last verified durable state. Repeated commands are idempotent per maintenance generation. An earlier generation cannot authorize a later shutdown or reopen admission. Checkpointing may overlap finishing accepted work; no new assignments outside RUNNING.

Stop dispatch upstream before downstream workers. Require verified quiescence from every affected service, including admission/publication controllers. Unknown services, host-dependent jobs, locks or missing receipts prevent planned shutdown. Restore storage, authenticated control and dependencies before service reconciliation and opening dispatch. Maintain an operator-visible recovery path for interrupted preparation. A noncooperative host restart is a recovery event, not a successful planned shutdown.

CHAD maintenance is the first intended consumer. Retain existing unknown-process and mount guards: a service receipt supplements host checks, never overrides them. Reuse existing startup and service control, not another scheduler.

## 4. Qualification

The common quiescence receipt is specified in [the schema](../schemas/gcl_wlc_quiescence.schema.json). [The reference consistency check](../ci/gcl_wlc.py) binds it to independently observed current facts; it does not establish those facts. The accepted-unit inventory has one current authoritative disposition per logical assignment, with historical attempts retained in evidence custody. The generation is a positive monotonic integer per service; the request ID is unique for each observation.

A coordinator must independently establish the complete affected-service and accepted-unit inventories, current generation, instance, source and freshness. Schema validity alone cannot prove those facts. Validate checkpoint content/compatibility and authoritative disposition references with existing service verifiers. A receipt is not certification or protected admission.

Before unattended continuous execution of a new or materially changed service, test the deployed implementation:

1. Race drain against dispatch; prove no post-fence acquisition.
2. Interrupt at checkpoint and between intent and result; recover without losing a unit or duplicating an effect.
3. Refuse corrupt/missing checkpoints, source drift, expired custody, stale generation, active workers/locks, uncertain effects and dependent remote jobs.
4. Exercise repeated drain/resume, concurrent resume and failed preparation rollback; prove single ownership and bounded failure.
5. Exercise a real controlled stop/start in an authorized window, verifying deployed identity, dependencies, mounts where applicable, authentication, custody and effect census. Simulated tests alone are not live qualification.

Inventory existing services and record exact protected adoption, tests, deployment readback and exceptions. Until qualified, noncooperative services remain restart blockers. A legacy exception identifies owner, limitation, remediation and safe operating condition; it does not waive the shutdown invariant. Do not interrupt active research to demonstrate the contract.

## 5. Authority

Candidate custody is not admission or service conformance. Protected admission, repository adoption and deployment qualification are distinct. Existing GCL routes govern them. No constitutional, certification, security, protected-admission, external-commitment or destructive-authority change is made.
