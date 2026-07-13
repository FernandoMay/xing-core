# RFC-0001: XING Core Architecture Specification

- **Status:** Draft
- **Version:** 1.0
- **Date:** 2026-07-13

## 1. Purpose

Define the fundamental architectural components of the XING cognitive infrastructure and their responsibilities.

## 2. The Five Pillars

### 2.1 XING Kernel
The central orchestrator responsible for:
- **Planner** — decomposes user intents into executable task graphs (DAGs)
- **Scheduler** — assigns tasks to agents based on capability algebra
- **Context Manager** — maintains isolated execution contexts `Γ`

### 2.2 XING Runtime
The secure execution environment:
- **Execution Engine** — runs tasks within sandboxed environments
- **WASM Sandbox Manager** — isolates untrusted agent code via WebAssembly runtimes (Wasmtime/WasmEdge)

### 2.3 XING Fabric
The communication mesh:
- **MCP Bus** — Model Context Protocol for tool/resource discovery
- **Event Bus** — asynchronous event publication/subscription
- **API Gateway** — external integration endpoints

### 2.4 XING Memory
Cognitive storage subsystem:
- **Working Memory** — ephemeral execution state
- **Episodic Memory** — execution history traces
- **Semantic Memory** — persistent knowledge (facts, entities, relationships)
- **Procedural Memory** — reusable strategies and policies
- **Reflective Memory** — self-evaluations and learning

### 2.5 XING Observatory
Observability and provenance:
- **Tracing** — distributed execution trace collection
- **Audit Log** — immutable record of all state transitions
- **Trust/Provenance** — evidence-grounded confidence computation

## 3. URI Scheme

All XING entities are addressable via the `xing://` URI scheme:

```
xing://<subsystem>/<context>/<identifier>
```

Examples:
- `xing://agent/researcher/001`
- `xing://task/audit/scan-191`
- `xing://memory/episodic/run-42`
- `xing://resource/github/FernandoMay`
- `xing://evidence/audit-proof/verify-001`

## 4. Design Principles

1. **AI-Native** — system designed for agents from origin
2. **Edge-First** — functional offline, cloud for scale
3. **Language-Agnostic** — interfaces over implementations
4. **WASM-Native** — portable, sandboxed module execution
5. **Event-Driven** — components communicate via structured events
6. **Cryptographically Verifiable** — operations optionally signed
7. **Observable by Design** — all decisions produce audit trails

## 5. Invariants

- Every `Task` must belong to exactly one `Intent`
- Every `Execution` must have a non-null `Context Γ`
- No entity may exist without a valid `xing://` URI
- State transitions are monotonic (no retroactive mutation of `Completed` or `Archived` tasks)
