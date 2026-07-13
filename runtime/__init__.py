"""XING Runtime — Execution engine & WASM sandbox manager."""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from typing import Any, Dict, Optional
from kernel import Task, TaskState, ExecutionContext


class ExecutionEngine:
    """FSM-driven task execution engine."""

    def __init__(self):
        self._handlers: Dict[str, callable] = {}

    def register_operation(self, operation: str, handler: callable) -> None:
        self._handlers[operation] = handler

    def execute(self, task: Task, context: ExecutionContext) -> Dict[str, Any]:
        if task.state == TaskState.CREATED:
            task.transition(TaskState.PLANNED)
        if task.state == TaskState.PLANNED:
            task.transition(TaskState.READY)
        task.transition(TaskState.RUNNING)
        handler = self._handlers.get(task.operation)
        if not handler:
            task.state = TaskState.FAILED
            task.error = f"No handler for operation: {task.operation}"
            return {"status": "failed", "error": task.error}
        try:
            result = handler(task, context)
            task.outputs = result
            task.transition(TaskState.COMPLETED)
            return {"status": "completed", "outputs": result}
        except Exception as e:
            task.state = TaskState.FAILED
            task.error = str(e)
            return {"status": "failed", "error": str(e)}


class WASMSandbox:
    """Manages isolated WebAssembly execution (Wasmtime/WasmEdge stub)."""

    def __init__(self):
        self._modules: Dict[str, bytes] = {}

    def load_module(self, name: str, wasm_bytes: bytes) -> None:
        self._modules[name] = wasm_bytes

    def execute(self, module_name: str, function: str, args: Dict[str, Any]) -> Dict[str, Any]:
        _wasm_module = self._modules.get(module_name)
        if not _wasm_module:
            return {"status": "error", "error": f"Module {module_name} not loaded"}
        # WASM runtime integration stub (Wasmtime/WasmEdge)
        return {"status": "completed", "result": f"Executed {function} in {module_name} sandbox"}
