"""XING Fabric — Communication mesh (MCP, Event Bus, API Gateway)."""

import datetime
from typing import Any, Callable, Dict, List, Optional


class Event:
    """Structured event with provenance."""

    def __init__(self, event_type: str, source_uri: str, payload: Dict[str, Any]):
        self.id = f"xing://event/{datetime.datetime.utcnow().timestamp():.0f}"
        self.type = event_type
        self.timestamp = datetime.datetime.utcnow().isoformat()
        self.source_uri = source_uri
        self.payload = payload

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id, "type": self.type, "timestamp": self.timestamp,
            "source_uri": self.source_uri, "payload": self.payload
        }


class EventBus:
    """Publish/subscribe event bus."""

    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = {}

    def subscribe(self, event_type: str, handler: Callable) -> None:
        self._subscribers.setdefault(event_type, []).append(handler)

    def publish(self, event: Event) -> None:
        for handler in self._subscribers.get(event.type, []):
            handler(event)


class MCPBus:
    """Model Context Protocol bus for tool/resource discovery."""

    def __init__(self):
        self._resources: Dict[str, Dict[str, Any]] = {}

    def register_resource(self, uri: str, schema: Dict[str, Any]) -> None:
        self._resources[uri] = schema

    def discover(self, query: Optional[str] = None) -> Dict[str, Any]:
        if query:
            return {k: v for k, v in self._resources.items() if query in k}
        return dict(self._resources)


class APIGateway:
    """External integration endpoints."""

    def __init__(self):
        self._routes: Dict[str, Callable] = {}

    def register(self, path: str, handler: Callable) -> None:
        self._routes[path] = handler

    def call(self, path: str, params: Dict[str, Any]) -> Any:
        handler = self._routes.get(path)
        if not handler:
            raise ValueError(f"No handler for {path}")
        return handler(params)
