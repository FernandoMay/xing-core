"""End-to-end XING demo with a real, read-only repository audit."""

import datetime
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kernel import Intent, Task, TaskState, Planner, Scheduler
from runtime import ExecutionEngine, ExecutionContext
from runtime.operations import audit_utf8
from memory import TriTemporalRecord, Evidence, EpisodicMemory
from fabric import EventBus, Event
from observatory import Tracer, AuditLog, TrustComputer


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    event_bus = EventBus()
    tracer = Tracer()
    audit = AuditLog()
    planner = Planner()
    scheduler = Scheduler()
    engine = ExecutionEngine()
    episodic = EpisodicMemory()

    agent_uri = "xing://agent/repository-auditor/001"
    scheduler.register_agent(agent_uri, {"Read", "Execute"})

    intent = Intent(
        goal="Audit repository text files for strict UTF-8 compliance",
        constraints=["read-only", "max-file-size:1MiB", "exclude-generated-directories"],
        context={"repo_root": str(root)},
        resources=[f"xing://resource/local/{root.name}"],
        policies=["read-only-local-filesystem"],
        priority=0.8,
    )
    event_bus.publish(Event("IntentCreated", intent.uri, intent.to_dict()))

    tasks = planner.plan(intent)
    task = tasks[0]
    event_bus.publish(Event("TaskPlanned", task.uri, task.to_dict()))

    agent = scheduler.schedule(task)
    if agent is None:
        print(f"[SCHEDULER] No capable agent: {task.error}", file=sys.stderr)
        return 2
    event_bus.publish(Event("TaskScheduled", task.uri, task.to_dict()))

    context = ExecutionContext(
        task_uri=task.uri,
        memory={"repo_root": str(root)},
        resources=intent.resources,
        policies=intent.policies,
        env={"XING_MODE": "read-only-demo", "REPO_ROOT": str(root)},
    )

    def run_repository_audit(_task: Task, ctx: ExecutionContext) -> dict:
        return audit_utf8(ctx.env["REPO_ROOT"])

    engine.register_operation("execute_plan", run_repository_audit)
    span = tracer.start_span(task.uri, None, "repository.utf8_audit")
    result = engine.execute(task, context)
    span.tags.update({"agent_uri": agent, "status": result["status"]})
    span.finish()

    if result["status"] != "completed":
        event_bus.publish(Event("TaskFailed", task.uri, {"result": result}))
        print(f"[ENGINE] Audit failed: {result.get('error')}", file=sys.stderr)
        return 1

    report = result["outputs"]
    event_bus.publish(Event("TaskCompleted", task.uri, {"scan_id": report["scan_id"]}))

    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    record = TriTemporalRecord(
        uri=f"xing://memory/episodic/{report['scan_id'].split(':', 1)[1]}",
        data={"intent_uri": intent.uri, "task_uri": task.uri, "agent_uri": agent, "result": report},
        valid_time=now,
    )
    episodic.append(record)
    record.mark_reasoned()

    compliance = (
        report["utf8_compliant"] / report["files_scanned"]
        if report["files_scanned"] else 1.0
    )
    trust = TrustComputer.compute(
        evidence_quality=compliance,
        verification_consensus=1.0 if report["issues_found"] == 0 else 0.0,
        policy_compliance=1.0,
        memory_consistency=1.0,
    )
    evidence = Evidence(
        uri=f"xing://evidence/utf8/{report['scan_id'].split(':', 1)[1]}",
        source_uri=f"xing://resource/local/{root.name}",
        observation_uri=f"xing://observation/{task.uri.rsplit('/', 1)[-1]}",
        verification_method="sha256_checksum_and_strict_utf8_decode",
        trust_vector=trust,
    )

    task.transition(TaskState.ARCHIVED)
    audit.record({
        "entity_uri": task.uri,
        "action": "ARCHIVED",
        "final_state": task.state.value,
        "scan_id": report["scan_id"],
        "issues_found": report["issues_found"],
        "evidence_uri": evidence.uri,
        "trust": trust,
    })

    print("XING — REAL AGENT EXECUTION")
    print(f"Repository:       {root}")
    print(f"Agent:            {agent}")
    print(f"Task state:       {task.state.value}")
    print(f"Files scanned:    {report['files_scanned']}")
    print(f"UTF-8 compliant:  {report['utf8_compliant']}")
    print(f"Issues found:     {report['issues_found']}")
    print(f"Skipped files:    {report['skipped_files']}")
    print(f"Scan ID:          {report['scan_id']}")
    print(f"Evidence:         {evidence.uri}")
    print(f"Trust:            {trust['overall']:.3f}")
    print(f"Trace spans:      {len(tracer.get_trace())}")
    print(f"Audit entries:    {len(audit.query(task.uri))}")
    print("Mode:             READ-ONLY")
    return 0 if report["issues_found"] == 0 else 3


if __name__ == "__main__":
    raise SystemExit(main())
