# dinic-max-flow

Dinic's algorithm for maximum flow - built entirely from scratch -
finding the maximum flow from a source to a sink in O(V^2 * E),
improving on Edmonds-Karp's O(V * E^2) by pushing several
augmenting paths per phase instead of just one.

## Decisions worth knowing

- **Each phase builds a level graph via BFS** from the source,
  then finds a **blocking flow** via DFS restricted to edges that
  go from level `k` to level `k+1` - a maximal set of paths found
  while only ever moving to the next level, not just a single
  augmenting path.
- **The current-arc optimization**: a per-node edge index that
  only ever advances forward within a phase, never resetting -
  without it, a naive DFS would re-scan every edge from a node on
  every call, making a single phase O(V * E^2) by itself instead
  of O(V * E).
- **The O(V) phase bound** comes from the same kind of argument
  Hopcroft-Karp uses for bipartite matching: the shortest
  augmenting path's length strictly increases every phase.

## Usage

```python
from dinic_max_flow import DinicMaxFlow

network = DinicMaxFlow(6)
network.add_edge(0, 1, 16)
network.add_edge(0, 2, 13)
# ... more edges ...

network.max_flow(0, 5)   # maximum flow from node 0 to node 5
```

## Tests

`pytest` (9 tests) plus an end-to-end demo: the same water-pipe-
network scenario used by this corpus's Edmonds-Karp implementation
(confirming both algorithms reach the identical answer), a
dedicated test requiring two parallel level-respecting paths to
both be pushed within a single blocking-flow phase, and 30 random
small graphs matched against brute-force min-cut enumeration.

- `test_many_random_graphs_match_brute_force_min_cut` is the
  strongest available correctness check - using the max-flow
  min-cut theorem to confirm `max_flow` always equals the capacity
  of the smallest s-t cut, across many random graphs, which is
  exactly what would catch a bug in the level-graph construction
  or the current-arc optimization skipping a usable edge.

## Known limitations

- Brute-force min-cut verification is exponential in node count,
  so it is only used in tests on small graphs (up to 7 nodes) - it
  is not itself part of the production algorithm.
- Capacities and flow amounts are assumed to be non-negative
  integers.
