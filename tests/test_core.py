"""Tests for XING Core architecture."""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kernel import Intent, Task, TaskState, Planner, Scheduler, ExecutionContext
from runtime import ExecutionEngine
from memory import TriTemporalRecord, Evidence, EpisodicMemory, KnowledgeGraph
from fabric import EventBus, Event
from observatory import Tracer, TrustComputer


def test_intent_creation():
    i = Intent("test", [], {}, ["res1"], ["policy1"])
    assert i.uri.startswith("xing://intent/")
    assert i.goal == "test"


def test_task_state_machine():
    t = Task("test-001", {"Read"}, "xing://resource/test", "scan")
    assert t.state == TaskState.CREATED
    t.transition(TaskState.PLANNED)
    assert t.state == TaskState.PLANNED


def test_task_invalid_transition():
    t = Task("test-002", {"Read"}, "xing://resource/test", "scan")
    try:
        t.transition(TaskState.COMPLETED)
        assert False, "Should have raised ValueError"
    except ValueError:
        pass


def test_scheduler_capability_matching():
    s = Scheduler()
    s.register_agent("xing://agent/a/001", {"Read", "Write", "Execute"})
    s.register_agent("xing://agent/b/001", {"Read"})
    t = Task("test-003", {"Read", "Execute"}, "xing://resource/test", "scan")
    agent = s.schedule(t)
    assert agent == "xing://agent/a/001"


def test_scheduler_no_match():
    s = Scheduler()
    s.register_agent("xing://agent/a/001", {"Read"})
    t = Task("test-004", {"Write"}, "xing://resource/test", "write")
    agent = s.schedule(t)
    assert agent is None


def test_execution_engine():
    engine = ExecutionEngine()
    engine.register_operation("scan", lambda t, c: {"scanned": True})
    t = Task("test-005", {"Read"}, "xing://resource/test", "scan")
    ctx = ExecutionContext(t.uri, {}, [], {}, {})
    result = engine.execute(t, ctx)
    assert result["status"] == "completed"
    assert t.state == TaskState.COMPLETED


def test_execution_engine_no_handler():
    engine = ExecutionEngine()
    t = Task("test-006", {"Read"}, "xing://resource/test", "unknown_op")
    ctx = ExecutionContext(t.uri, {}, [], {}, {})
    result = engine.execute(t, ctx)
    assert result["status"] == "failed"
    assert t.state == TaskState.FAILED


def test_tri_temporal_record():
    record = TriTemporalRecord("xing://test/001", {"key": "value"}, valid_time="2026-01-01")
    assert record.valid_time == "2026-01-01"
    assert record.transaction_time is not None
    assert record.reasoning_time is None
    record.mark_reasoned()
    assert record.reasoning_time is not None


def test_evidence_creation():
    ev = Evidence("xing://evidence/001", "xing://source/test",
                  "xing://observation/test", "checksum",
                  {"overall": 0.95})
    assert ev.uri == "xing://evidence/001"


def test_trust_computation():
    trust = TrustComputer.compute(0.9, 1.0, 0.8, 0.95)
    assert trust["evidence_quality"] == 0.9
    assert 0 < trust["overall"] < 1


def test_event_bus():
    bus = EventBus()
    received = []
    bus.subscribe("TestEvent", lambda e: received.append(e))
    bus.publish(Event("TestEvent", "xing://test/source", {"msg": "hello"}))
    assert len(received) == 1
    assert received[0].type == "TestEvent"


def test_knowledge_graph():
    kg = KnowledgeGraph()
    kg.add_node("xing://repo/test", {"language": "Python"})
    kg.add_edge("xing://repo/test", "xing://author/me", "owned_by")
    assert kg.get_node("xing://repo/test")["language"] == "Python"
    assert len(kg.query_edges(relation="owned_by")) == 1


if __name__ == "__main__":
    test_intent_creation()
    test_task_state_machine()
    test_task_invalid_transition()
    test_scheduler_capability_matching()
    test_scheduler_no_match()
    test_execution_engine()
    test_execution_engine_no_handler()
    test_tri_temporal_record()
    test_evidence_creation()
    test_trust_computation()
    test_event_bus()
    test_knowledge_graph()
    print("All tests passed.")
