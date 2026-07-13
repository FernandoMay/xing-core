"""XING Kernel — Core orchestrator (Planner, Scheduler, Context Manager)."""

import datetime
import hashlib
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class TaskState(Enum):
    CREATED = "CREATED"
    PLANNED = "PLANNED"
    READY = "READY"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    COMPENSATED = "COMPENSATED"
    ARCHIVED = "ARCHIVED"


class Intent:
    """Formal intent tuple I = ⟨G, C, X, R, P, ω⟩."""

    def __init__(self, goal: str, constraints: List[str], context: Dict[str, Any],
                 resources: List[str], policies: List[str], priority: float = 0.5):
        self.uri = f"xing://intent/{datetime.datetime.utcnow().timestamp():.0f}"
        self.goal = goal
        self.constraints = constraints
        self.context = context
        self.resources = resources
        self.policies = policies
        self.priority = priority

    def to_dict(self) -> Dict[str, Any]:
        return {
            "uri": self.uri, "goal": self.goal, "constraints": self.constraints,
            "context": self.context, "resources": self.resources,
            "policies": self.policies, "priority": self.priority
        }


class Task:
    """A single node in the Task Graph DAG."""

    def __init__(self, task_id: str, capabilities: Set[str], resource_uri: str, operation: str):
        self.uri = f"xing://task/{task_id}"
        self.state = TaskState.CREATED
        self.required_capabilities = capabilities
        self.resource_uri = resource_uri
        self.operation = operation
        self.dependencies: List[str] = []
        self.inputs: Dict[str, Any] = {}
        self.outputs: Dict[str, Any] = {}
        self.agent_uri: Optional[str] = None
        self.error: Optional[str] = None

    def transition(self, new_state: TaskState) -> None:
        valid = {
            TaskState.CREATED: {TaskState.PLANNED},
            TaskState.PLANNED: {TaskState.READY},
            TaskState.READY: {TaskState.RUNNING},
            TaskState.RUNNING: {TaskState.COMPLETED, TaskState.FAILED},
            TaskState.FAILED: {TaskState.COMPENSATED, TaskState.READY},
            TaskState.COMPLETED: {TaskState.ARCHIVED},
            TaskState.COMPENSATED: {TaskState.ARCHIVED},
        }
        if new_state not in valid.get(self.state, set()):
            raise ValueError(f"Invalid transition: {self.state.value} -> {new_state.value}")
        self.state = new_state

    def to_dict(self) -> Dict[str, Any]:
        return {
            "uri": self.uri, "state": self.state.value,
            "capabilities": list(self.required_capabilities),
            "resource_uri": self.resource_uri, "operation": self.operation,
            "dependencies": self.dependencies, "agent_uri": self.agent_uri,
            "error": self.error
        }


class ExecutionContext:
    """Isolated execution context Γ = ⟨Id, M_L, R_A, P_E, Env⟩."""

    def __init__(self, task_uri: str, memory: Dict[str, Any],
                 resources: List[str], policies: List[str], env: Dict[str, str]):
        self.uri = f"xing://context/{hashlib.md5(task_uri.encode()).hexdigest()[:8]}"
        self.task_uri = task_uri
        self.memory = memory
        self.resources = resources
        self.policies = policies
        self.env = env


class Planner:
    """Transforms Intent into Task Graph."""

    def plan(self, intent: Intent) -> List[Task]:
        tasks = []
        t = Task(
            task_id=f"plan-{hashlib.md5(intent.uri.encode()).hexdigest()[:6]}",
            capabilities={"Read", "Execute"},
            resource_uri=intent.resources[0] if intent.resources else "xing://resource/unknown",
            operation="execute_plan"
        )
        t.transition(TaskState.PLANNED)
        tasks.append(t)
        return tasks


class Scheduler:
    """Matches tasks to agents via capability algebra."""

    def __init__(self):
        self.agents: Dict[str, Set[str]] = {}

    def register_agent(self, agent_uri: str, capabilities: Set[str]) -> None:
        self.agents[agent_uri] = capabilities

    def schedule(self, task: Task) -> Optional[str]:
        if task.state == TaskState.CREATED:
            task.transition(TaskState.PLANNED)
        for agent_uri, caps in self.agents.items():
            if task.required_capabilities.issubset(caps):
                task.agent_uri = agent_uri
                task.transition(TaskState.READY)
                return agent_uri
        task.state = TaskState.FAILED
        task.error = "No agent with matching capabilities"
        return None
