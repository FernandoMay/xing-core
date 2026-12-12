# XING — Cognitive Infrastructure Architecture

**XING** (eXecutable INtelligent Graph) is an open-source cognitive infrastructure for building, deploying, and auditing multi-agent systems. XING provides a formal specification framework (RFCs), a reference runtime, and SDKs for constructing agentic workflows with deterministic execution semantics, bi-temporal memory, and full provenance tracking.

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                     XING Kernel                       │
│  ┌──────────┐  ┌──────────┐  ┌───────────────────┐  │
│  │ Planner  │  │Scheduler │  │  Context Manager  │  │
│  └──────────┘  └──────────┘  └───────────────────┘  │
├─────────────────────────────────────────────────────┤
│                     XING Runtime                      │
│  ┌──────────────────┐  ┌──────────────────────────┐  │
│  │  Execution Engine │  │   WASM Sandbox Manager   │  │
│  └──────────────────┘  └──────────────────────────┘  │
├─────────────────────────────────────────────────────┤
│                     XING Fabric                       │
│  ┌──────────┐  ┌──────────┐  ┌───────────────────┐  │
│  │ MCP Bus  │  │ Event Bus│  │  API Gateway      │  │
│  └──────────┘  └──────────┘  └───────────────────┘  │
├─────────────────────────────────────────────────────┤
│                     XING Memory                       │
│  ┌──────────┐  ┌──────────┐  ┌───────────────────┐  │
│  │ Working  │  │Episodic  │  │  Semantic/Graph   │  │
│  └──────────┘  └──────────┘  └───────────────────┘  │
├─────────────────────────────────────────────────────┤
│                   XING Observatory                    │
│  ┌──────────┐  ┌──────────┐  ┌───────────────────┐  │
│  │ Tracing  │  │ Audit    │  │  Trust/Provenance │  │
│  └──────────┘  └──────────┘  └───────────────────┘  │
└─────────────────────────────────────────────────────┘
```

## Repo Structure

```
xing-core/
├── specs/          # RFC specifications (normative)
│   ├── RFC-0001-Core-Architecture.md
│   ├── RFC-0002-Execution-Model.md
│   ├── RFC-0003-XCAP-Protocol.md
│   └── RFC-0004-Memory-Knowledge.md
├── docs/           # Architectural documentation
│   └── XING-Architecture-Specification-v1.0.md
├── kernel/         # Core orchestration (Planner, Scheduler)
├── runtime/        # Execution engine & WASM sandbox
├── memory/         # Cognitive storage (working, episodic, semantic)
├── fabric/         # Communication layer (MCP, events, APIs)
├── observatory/    # Observability, tracing, provenance
├── sdk/            # Client SDKs (Python, Dart, Rust)
└── tests/          # Conformance tests
```

## Quick Start

```bash
# Install
pip install -e .

# Run the walking skeleton validation
python runtime/walking_skeleton.py
```

## Status (v0.1.0)

Implemented and tested:

- Kernel: `Intent`, `Task` state machine, `Planner`, `Scheduler` (capability matching)
- Runtime: `ExecutionEngine` + `ExecutionContext`
- Memory: tri-temporal records, `Evidence`, episodic memory, knowledge graph
- Fabric: event bus · Observatory: tracer, audit log, trust computer
- Walking-skeleton validation (`python runtime/walking_skeleton.py`) and 11 unit tests

Planned (stubs today, not implemented):

- WASM sandbox manager
- MCP bus and API gateway
- Dart and Rust SDKs

## Design Principles

1. **AI-Native** — conceived for agents from the ground up
2. **Edge-First** — local-first, cloud-optional
3. **Language-Agnostic** — any agent, any language, via defined interfaces
4. **WASM-Native** — portable, sandboxed execution of critical modules
5. **Event-Driven** — loose coupling via events and messages
6. **Cryptographically Verifiable** — critical operations are signed
7. **Observable by Design** — every decision leaves a trace

## License

MIT
