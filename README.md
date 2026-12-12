# XING — Cognitive Infrastructure Architecture

**XING** (eXecutable INtelligent Graph) is an open-source cognitive infrastructure for building, deploying, and auditing multi-agent systems. XING provides a formal specification framework (RFCs), a reference runtime, and SDKs for constructing agentic workflows with deterministic execution semantics, tri-temporal memory, and provenance tracking.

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
├── kernel/         # Core orchestration (Planner, Scheduler)
├── runtime/        # Execution engine and operations
├── memory/         # Cognitive storage (working, episodic, semantic)
├── fabric/         # Communication layer
├── observatory/    # Tracing, audit, trust and provenance
├── sdk/            # Client SDKs (Python, Dart, Rust)
└── tests/          # Conformance and operation tests
```

## Quick Start

```bash
# Install
pip install -e .

# Run the read-only repository audit
python runtime/walking_skeleton.py
```

## Status (v0.1.0)

Implemented:

- Kernel: `Intent`, `Task` state machine, `Planner`, and capability-based `Scheduler`
- Runtime: `ExecutionEngine` and `ExecutionContext`
- Memory: tri-temporal records, `Evidence`, episodic memory, and knowledge graph
- Fabric: event bus
- Observatory: tracer, audit log, and trust computation
- Real read-only UTF-8 repository audit in `runtime.operations.audit_utf8`
- End-to-end flow: Intent → Planner → Scheduler → ExecutionEngine → filesystem audit → episodic memory → Evidence/Trust → Observatory/AuditLog
- 12 core architecture tests and 5 focused repository-audit tests

Planned (stubs today, not implemented):

- WASM sandbox manager
- MCP bus and API gateway
- Dart and Rust SDKs

## Real Repository Audit

Run from the repository root:

```bash
python runtime/walking_skeleton.py
```

The demo scans the repository containing the script in read-only mode. It skips symlinks, common generated directories, binary files detected by a NUL byte, and files larger than 1 MiB. Candidate text files are decoded with strict UTF-8; compliant files receive a SHA-256 digest. Invalid UTF-8 is reported with its relative path and byte offset. A deterministic scan ID is derived from the sorted file and issue manifests.

Exit codes:

- `0`: scan completed with no reported issues
- `1`: execution failed
- `2`: no capable agent was scheduled
- `3`: scan completed and reported one or more issues

Run the focused operation tests:

```bash
python -m unittest discover -s tests -p 'test_real_agent.py' -v
```

Run the full test suite:

```bash
python -m unittest discover -s tests -v
```

## Design Principles

1. **AI-Native** — conceived for agents from the ground up
2. **Edge-First** — local-first, cloud-optional
3. **Language-Agnostic** — any agent, any language, via defined interfaces
4. **WASM-Native** — portable, sandboxed execution of critical modules (planned)
5. **Event-Driven** — loose coupling via events and messages
6. **Cryptographically Verifiable** — critical operations are designed to leave verifiable evidence
7. **Observable by Design** — every decision leaves a trace

## License

MIT
