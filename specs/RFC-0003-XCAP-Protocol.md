# RFC-0003: XING Cognitive Agent Protocol (XCAP)

- **Status:** Draft
- **Version:** 1.0
- **Date:** 2026-07-13

## 1. Purpose

Define the protocol contract that any entity must satisfy to be a "XING-Compatible Agent."

## 2. Agent Definition

An agent `A` is a 7-tuple:

```
A = ⟨Id, C_A, R, P, M, E, O⟩
```

Where:
- `Id` — globally unique `xing://` URI
- `C_A` — Capability set
- `R` — Resources
- `P` — Policies
- `M` — Memory interface
- `E` — Executor (LLM, deterministic code, or hybrid)
- `O` — Observer hook

## 3. Capability Algebra

Capabilities are formal sets:

```
C_A = {c₁, c₂, ..., cₙ} where c ∈ {Read, Write, Reason, Plan, Execute, Observe, Learn, Reflect, Delegate}
```

Task-agent matching uses subset inclusion:

```
Agent A can execute Task T iff C_T ⊆ C_A
```

## 4. Resource & Operation Model

Resources are persistent entities; Operations are stateless functions over resources:

| Concept | Definition | Example |
|---------|-----------|---------|
| **Resource** | Stateful entity with `xing://` URI | `xing://resource/github/repo-191` |
| **Operation** | Atomic stateless function | `verify_utf8_compliance(resource) → Observation` |

The term "Tool" is deprecated in favor of `(Resource, Operation)` pairs.

## 5. Agent Lifecycle Events

Every agent MUST emit the following events to the Observatory:

| Event | Trigger |
|-------|---------|
| `AgentSpawned` | Agent instantiated |
| `CapabilityChecked` | Capability subset validation |
| `TaskAccepted` | Task assigned to agent |
| `ToolInvoked` | Resource operation started |
| `TaskCompleted` | Task finished successfully |
| `TaskFailed` | Task finished with error |
| `AgentDestroyed` | Agent decommissioned |

## 6. Trust Vector

Every completed task produces an evidence-grounded trust vector:

```
T = f(Evidence, Verification, Agreement, Memory, Policy)
```

Where:
- `Evidence` — quantity/quality of information used
- `Verification` — results of applied validations
- `Agreement` — consensus across multiple agents
- `Memory` — consistency with prior knowledge
- `Policy` — compliance with active policies

## 7. Security Model

- Agent identity is bound to cryptographic key material
- Resource access requires policy evaluation before execution
- All events are optionally signed for non-repudiation
- WASM sandboxing isolates untrusted agent code
