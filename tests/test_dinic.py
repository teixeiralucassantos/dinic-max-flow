import itertools
import random

import pytest

from dinic_max_flow import DinicMaxFlow


def _brute_force_min_cut(n, edges, source, sink):
    other_nodes = [i for i in range(n) if i != source and i != sink]
    best = float("inf")
    for r in range(len(other_nodes) + 1):
        for combo in itertools.combinations(other_nodes, r):
            side = set(combo) | {source}
            cut_capacity = sum(cap for u, v, cap in edges if u in side and v not in side)
            best = min(best, cut_capacity)
    return best


class TestDinicMaxFlow:
    def test_matches_the_classic_textbook_example(self):
        edges = [
            (0, 1, 16), (0, 2, 13), (1, 2, 10), (2, 1, 4), (1, 3, 12),
            (3, 2, 9), (2, 4, 14), (4, 3, 7), (3, 5, 20), (4, 5, 4),
        ]
        graph = DinicMaxFlow(6)
        for u, v, capacity in edges:
            graph.add_edge(u, v, capacity)
        assert graph.max_flow(0, 5) == 23

    def test_a_single_direct_edge_caps_the_flow_at_its_capacity(self):
        graph = DinicMaxFlow(2)
        graph.add_edge(0, 1, 7)
        assert graph.max_flow(0, 1) == 7

    def test_a_disconnected_sink_has_zero_flow(self):
        graph = DinicMaxFlow(3)
        graph.add_edge(0, 1, 10)
        assert graph.max_flow(0, 2) == 0

    def test_flow_is_bottlenecked_by_the_narrowest_edge_on_a_path(self):
        graph = DinicMaxFlow(3)
        graph.add_edge(0, 1, 100)
        graph.add_edge(1, 2, 3)
        assert graph.max_flow(0, 2) == 3

    def test_a_blocking_flow_needs_more_than_one_augmenting_path_per_phase(self):
        """Two parallel level-respecting paths of equal length
        must both be pushed within a single phase for the blocking
        flow step to be exercised meaningfully, not just a single
        augmenting path repeated."""
        graph = DinicMaxFlow(4)
        graph.add_edge(0, 1, 5)
        graph.add_edge(1, 3, 5)
        graph.add_edge(0, 2, 7)
        graph.add_edge(2, 3, 7)
        assert graph.max_flow(0, 3) == 12

    def test_the_reverse_edge_lets_an_earlier_choice_be_corrected(self):
        graph = DinicMaxFlow(4)
        graph.add_edge(0, 1, 1)
        graph.add_edge(0, 2, 1)
        graph.add_edge(1, 2, 1)
        graph.add_edge(1, 3, 1)
        graph.add_edge(2, 3, 1)
        assert graph.max_flow(0, 3) == 2

    def test_rejects_a_negative_capacity(self):
        graph = DinicMaxFlow(2)
        with pytest.raises(ValueError):
            graph.add_edge(0, 1, -5)

    def test_rejects_an_equal_source_and_sink(self):
        graph = DinicMaxFlow(3)
        with pytest.raises(ValueError):
            graph.max_flow(0, 0)


class TestRandomStressAgainstBruteForceMinCut:
    def test_many_random_graphs_match_brute_force_min_cut(self):
        """The core correctness property, via the max-flow min-cut
        theorem: max_flow must equal the capacity of the smallest
        s-t cut, found here by brute-force enumeration - across
        many random small graphs, which is exactly what would
        catch a bug in the level-graph construction or the
        current-arc optimization skipping a usable edge."""
        rng = random.Random(1)
        for _ in range(30):
            n = rng.randint(2, 7)
            source, sink = 0, n - 1
            if source == sink:
                continue

            edges = []
            graph = DinicMaxFlow(n)
            for u in range(n):
                for v in range(n):
                    if u != v and rng.random() < 0.4:
                        capacity = rng.randint(0, 10)
                        edges.append((u, v, capacity))
                        graph.add_edge(u, v, capacity)

            assert graph.max_flow(source, sink) == _brute_force_min_cut(n, edges, source, sink)
