"""XING Memory — Cognitive storage subsystem."""

import datetime
from typing import Any, Dict, List, Optional


class TriTemporalRecord:
    """A record with Valid Time (Tv), Transaction Time (Tt), Reasoning Time (Tr)."""

    def __init__(self, uri: str, data: Dict[str, Any], valid_time: Optional[str] = None):
        self.uri = uri
        self.data = data
        self.valid_time = valid_time or datetime.datetime.utcnow().isoformat()
        self.transaction_time = datetime.datetime.utcnow().isoformat()
        self.reasoning_time: Optional[str] = None

    def mark_reasoned(self) -> None:
        self.reasoning_time = datetime.datetime.utcnow().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "uri": self.uri, "data": self.data,
            "valid_time": self.valid_time,
            "transaction_time": self.transaction_time,
            "reasoning_time": self.reasoning_time
        }


class Evidence:
    """First-class evidence entity with trust vector."""

    def __init__(self, uri: str, source_uri: str, observation_uri: str,
                 verification_method: str, trust_vector: Dict[str, float]):
        self.uri = uri
        self.source_uri = source_uri
        self.observation_uri = observation_uri
        self.verification_method = verification_method
        self.trust_vector = trust_vector
        self.created_at = datetime.datetime.utcnow().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "uri": self.uri, "source_uri": self.source_uri,
            "observation_uri": self.observation_uri,
            "verification_method": self.verification_method,
            "trust_vector": self.trust_vector,
            "created_at": self.created_at
        }


class WorkingMemory:
    """Ephemeral execution state."""

    def __init__(self):
        self._store: Dict[str, Any] = {}

    def write(self, key: str, value: Any) -> None:
        self._store[key] = value

    def read(self, key: str) -> Optional[Any]:
        return self._store.get(key)

    def clear(self) -> None:
        self._store.clear()


class EpisodicMemory:
    """Append-only execution history."""

    def __init__(self):
        self._log: List[TriTemporalRecord] = []

    def append(self, record: TriTemporalRecord) -> None:
        self._log.append(record)

    def query(self, limit: int = 10) -> List[TriTemporalRecord]:
        return self._log[-limit:]


class KnowledgeGraph:
    """Simple in-memory knowledge graph store."""

    def __init__(self):
        self._nodes: Dict[str, Dict[str, Any]] = {}
        self._edges: List[Dict[str, str]] = []

    def add_node(self, uri: str, properties: Dict[str, Any]) -> None:
        self._nodes[uri] = self._nodes.get(uri, {})
        self._nodes[uri].update(properties)

    def add_edge(self, source: str, target: str, relation: str) -> None:
        self._edges.append({"source": source, "target": target, "relation": relation})

    def get_node(self, uri: str) -> Optional[Dict[str, Any]]:
        return self._nodes.get(uri)

    def query_edges(self, source: Optional[str] = None, relation: Optional[str] = None) -> List[Dict[str, str]]:
        results = self._edges
        if source:
            results = [e for e in results if e["source"] == source]
        if relation:
            results = [e for e in results if e["relation"] == relation]
        return results
