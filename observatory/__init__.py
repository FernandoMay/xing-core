"""XING Observatory — Observability, tracing, provenance, and trust computation."""

import sys, os, datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from typing import Any, Dict, List, Optional


class TraceSpan:
    """A single span in a distributed execution trace."""

    def __init__(self, span_id: str, parent_id: Optional[str], operation: str):
        self.span_id = span_id
        self.parent_id = parent_id
        self.operation = operation
        self.start_time = datetime.datetime.utcnow().isoformat()
        self.end_time: Optional[str] = None
        self.tags: Dict[str, str] = {}

    def finish(self) -> None:
        self.end_time = datetime.datetime.utcnow().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "span_id": self.span_id, "parent_id": self.parent_id,
            "operation": self.operation, "start_time": self.start_time,
            "end_time": self.end_time, "tags": self.tags
        }


class Tracer:
    """Distributed execution trace collector."""

    def __init__(self):
        self._spans: List[TraceSpan] = []

    def start_span(self, span_id: str, parent_id: Optional[str], operation: str) -> TraceSpan:
        span = TraceSpan(span_id, parent_id, operation)
        self._spans.append(span)
        return span

    def get_trace(self) -> List[Dict[str, Any]]:
        return [s.to_dict() for s in self._spans]


class AuditLog:
    """Immutable state transition log."""

    def __init__(self):
        self._entries: List[Dict[str, Any]] = []

    def record(self, entry: Dict[str, Any]) -> None:
        entry["recorded_at"] = datetime.datetime.utcnow().isoformat()
        self._entries.append(entry)

    def query(self, entity_uri: Optional[str] = None) -> List[Dict[str, Any]]:
        if entity_uri:
            return [e for e in self._entries if e.get("entity_uri") == entity_uri]
        return list(self._entries)


class TrustComputer:
    """Computes evidence-grounded confidence vectors."""

    @staticmethod
    def compute(evidence_quality: float, verification_consensus: float,
                policy_compliance: float, memory_consistency: float) -> Dict[str, float]:
        return {
            "evidence_quality": round(evidence_quality, 3),
            "verification_consensus": round(verification_consensus, 3),
            "policy_compliance": round(policy_compliance, 3),
            "memory_consistency": round(memory_consistency, 3),
            "overall": round(
                (evidence_quality + verification_consensus + policy_compliance + memory_consistency) / 4, 3
            )
        }
