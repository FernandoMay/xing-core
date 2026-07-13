# RFC-0002: XING Execution Model Specification

- **Status:** Draft
- **Version:** 1.0
- **Date:** 2026-07-13

## 1. Computational Model

An execution is a transformation from an `Intent I` to an `Output O` through a directed acyclic graph (DAG) of `Tasks`:

```
I → Parser → Plan → TaskGraph → ExecutionGraph → StateTransitions → Observations → O
```

## 2. Intent Model

An `Intent I` is a formal tuple:

```
I = ⟨G, C, X, R, P, ω⟩
```

Where:
- `G` — Goal (structured objective)
- `C` — Constraints (resource, time, quality bounds)
- `X` — Context (environment state, prior execution references)
- `R` — Resources (required assets: GitHub, DB, etc.)
- `P` — Policies (security, cost, privacy rules)
- `ω` — Priority (numerical urgency)

## 3. Task Graph (TG)

Every `Task t` is a node in a DAG:

```
t = ⟨id, deps, inputs, outputs, agent_id, tools, memory_state⟩
```

The full task graph is:
```
TG = {t₁, t₂, ..., tₙ} | ∀t: dependencies(t) ⊆ TG \ {t}
```

The Scheduler validates acyclicity via topological ordering.

## 4. State Machine

Each task follows a strict Finite State Machine (FSM):

```
Created → Planned → Ready → Running → Completed → Archived
                                ↓
                             Failed → Compensated
```

Transitions are atomic and emit events to the Observatory.

## 5. Failure Semantics

| Failure Type | Handler |
|-------------|---------|
| Timeout | Retry (max 3) → Failed |
| Tool Unavailable | Resource re-allocation → Failed |
| Policy Violation | Immediate Failed (no retry) |
| Model Anomaly | Retry with degraded model → Failed |
| Authentication Error | Failed (escalate to human) |

## 6. Event Model

Every state transition emits a structured event:

```
Event = ⟨id, type, timestamp, source_uri, payload, signature⟩
```

Core event types: `IntentCreated`, `TaskPlanned`, `TaskStarted`, `ToolInvoked`, `MemoryRead`, `MemoryWrite`, `TaskCompleted`, `TaskFailed`, `ExecutionArchived`.

## 7. Determinism Guarantee

Two executions are equivalent iff:
- Same `Intent I`
- Same initial memory state `M₀`
- Same resource set `R`
- Same policy set `P`

The Observatory records the event sequence for reproducibility verification.

## 8. Execution Context (Γ)

Every task inherits an isolated context:

```
Γ = ⟨Id, M_L, R_A, P_E, Env⟩
```

Where:
- `Id` — execution identity (xing:// URI)
- `M_L` — local memory projection
- `R_A` — assigned resources
- `P_E` — effective policies
- `Env` — environment variables

Context is immutable for the task's lifetime and destroyed upon `Completed` or `Archived`.
