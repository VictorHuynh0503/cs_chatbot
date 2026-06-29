from __future__ import annotations
from typing import Any, Callable, Dict, List, Optional

Context = Dict[str, Any]


class Node:
    def __init__(self, name: str):
        self.name = name
        self._next: List[Node] = []

    def add_next(self, node: Node) -> Node:
        self._next.append(node)
        return node

    def run(self, ctx: Context) -> Context:
        raise NotImplementedError

    def execute(self, ctx: Context) -> Context:
        print(f"[node] {self.name}")
        ctx = self.run(ctx)
        for nxt in self._next:
            ctx = nxt.execute(ctx)
        return ctx


class Graph:
    def __init__(self, entry: Node):
        self.entry = entry

    def run(self, initial_ctx: Optional[Context] = None) -> Context:
        return self.entry.execute(initial_ctx or {})
