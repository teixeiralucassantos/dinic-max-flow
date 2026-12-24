"""Dinic's algorithm for maximum flow - built from scratch -
finding the maximum flow from a source to a sink in O(V^2 * E),
improving on Edmonds-Karp's O(V * E^2) by pushing *several*
augmenting paths per phase instead of just one.

## Level graphs and blocking flow

Each phase has two steps:

1. **Build a level graph via BFS** from the source: every node
   gets a level equal to its BFS distance from the source, and
   only residual edges that go from level `k` to level `k+1` are
   considered "usable" this phase - this is what keeps every path
   found in this phase monotonically increasing in level, so no
   phase ever finds a cycle or a long detour.
2. **Find a blocking flow via DFS** on that level graph: push flow
   along level-respecting paths until no more augmenting paths
   exist in the level graph (not until no augmenting paths exist
   in the whole residual graph - that is the point of a "blocking"
   flow, a maximal set of paths that can be found while only ever
   moving to the next level).

A classical theorem bounds the number of phases at O(V): the
shortest augmenting path's length strictly increases every phase
(the same argument Hopcroft-Karp uses for bipartite matching),
and each phase costs O(V * E) (BFS plus a DFS that uses the
**current-arc optimization** below) - giving O(V^2 * E) overall.

## The current-arc optimization

A naive DFS for the blocking flow would re-scan every edge from a
node on every DFS call, making one phase O(V * E^2) by itself.
Tracking a **current edge index per node** - only ever advancing
forward, never resetting, within a single phase - means each edge
is skipped past permanently once proven useless this phase, which
is what keeps the whole blocking-flow step down to O(V * E).
"""

from __future__ import annotations

from collections import deque

__all__ = ["DinicMaxFlow"]


class DinicMaxFlow:
    """A flow network on `n` nodes (0 to `n - 1`), built up by
    adding directed capacitated edges and solved via `max_flow`."""

    def __init__(self, n: int) -> None:
        self._n = n
        self._adjacency: list[list[int]] = [[] for _ in range(n)]
        self._edge_to: list[int] = []
        self._capacity: list[int] = []

    def add_edge(self, u: int, v: int, capacity: int) -> None:
        if capacity < 0:
            raise ValueError("capacity must be non-negative")
        self._adjacency[u].append(len(self._edge_to))
        self._edge_to.append(v)
        self._capacity.append(capacity)
        self._adjacency[v].append(len(self._edge_to))
        self._edge_to.append(u)
        self._capacity.append(0)

    def max_flow(self, source: int, sink: int) -> int:
        if source == sink:
            raise ValueError("source and sink must differ")

        total_flow = 0
        while True:
            level = self._build_level_graph(source, sink)
            if level[sink] == -1:
                break

            current_edge = [0] * self._n
            while True:
                pushed = self._send_blocking_flow(source, sink, float("inf"), level, current_edge)
                if pushed == 0:
                    break
                total_flow += pushed

        return total_flow

    def _build_level_graph(self, source: int, sink: int) -> list[int]:
        level = [-1] * self._n
        level[source] = 0
        queue = deque([source])

        while queue:
            node = queue.popleft()
            for edge_id in self._adjacency[node]:
                neighbor = self._edge_to[edge_id]
                if self._capacity[edge_id] > 0 and level[neighbor] == -1:
                    level[neighbor] = level[node] + 1
                    queue.append(neighbor)

        return level

    def _send_blocking_flow(
        self, node: int, sink: int, pushed_limit: float, level: list[int], current_edge: list[int]
    ) -> float:
        if node == sink:
            return pushed_limit

        while current_edge[node] < len(self._adjacency[node]):
            edge_id = self._adjacency[node][current_edge[node]]
            neighbor = self._edge_to[edge_id]

            if self._capacity[edge_id] > 0 and level[neighbor] == level[node] + 1:
                bottleneck = self._send_blocking_flow(
                    neighbor, sink, min(pushed_limit, self._capacity[edge_id]), level, current_edge
                )
                if bottleneck > 0:
                    self._capacity[edge_id] -= bottleneck
                    self._capacity[edge_id ^ 1] += bottleneck
                    return bottleneck

            current_edge[node] += 1

        return 0
