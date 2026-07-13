# RFC-0004: Cognitive Memory & Knowledge Model Specification

- **Status:** Draft
- **Version:** 1.0
- **Date:** 2026-07-13

## 1. Purpose

Define the representation, storage, relationships, and evolution of cognitive assets in XING.

## 2. Cognitive Assets

A Cognitive Asset is any entity addressable via `xing://` that encapsulates knowledge, state, or policy.

### 2.1 Memory (Mutable, Operational)

| Component | Function | Storage |
|-----------|----------|---------|
| **Working Memory** | Ephemeral DAG state during execution | In-memory, process-local |
| **Episodic Memory** | Execution history traces | Append-only log |
| **Semantic Memory** | Normalized facts and entities | Knowledge Graph |
| **Procedural Memory** | Reusable strategies, policies, workflows | Versioned store |
| **Reflective Memory** | Self-evaluations and learning | Growing buffer |

### 2.2 Knowledge (Persistent, Immutable)

| Component | Function |
|-----------|----------|
| **Knowledge Graph** | Entities, relations, and vector embeddings |
| **Ontology** | Formal type hierarchy and relationships |
| **Evidence** | Verified observations with trust scores |
| **Provenance** | Lineage of all knowledge assertions |

## 3. Tri-Temporal Space (T³)

Every cognitive record MUST be indexed under three independent time vectors:

```
Record = ⟨data, T_v, T_t, T_r⟩
```

| Dimension | Symbol | Meaning | Source |
|-----------|--------|---------|--------|
| Valid Time | `T_v` | When the event occurred in the real world | External (e.g., commit timestamp) |
| Transaction Time | `T_t` | When XING recorded the asset | System clock |
| Reasoning Time | `T_r` | When an executor evaluated this asset for decision-making | Agent lifecycle hook |

## 4. Evidence Entity

`Evidence` is a first-class entity:

```
Ev = ⟨xing://evidence/id, Source_URI, Observation_URI, Verification_Method, Trust_Vector⟩
```

Evidence enables the system to answer: *"What evidence supports this claim? What agent produced it? Was it verified? What is the confidence level?"*

## 5. Base Ontology

```
Agent ──executes──▶ Task ──produces──▶ Observation ──updates──▶ Memory
  │                                                               │
  └──generates──▶ Evidence ──computes──▶ Trust                    │
                                                                  ▼
                                                           Knowledge Graph
```

## 6. Storage Agnosticism

The RFC defines the logical model only. Implementations may use:
- Vector databases (semantic similarity)
- Graph databases (relational queries)
- Relational databases (structured queries)
- Append-only logs (temporal queries)

Implementations MUST expose the tri-temporal dimensions regardless of the underlying engine.
