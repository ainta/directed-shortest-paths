"""Exercise the paper's main theorem with a reusable index and adaptive sources.

The calendar uses the run and list transitions from calendar_check.py. The map
of occupied epochs and its minimum use ordinary Python operations. The test
is about correctness. It does not implement the constant-time RAM tables.
"""
import argparse
from collections import Counter
from math import inf
from random import Random

from calendar_check import Epoch
from check import Arc, Index


class Calendar:
    def __init__(self, bits, count):
        self.bits = bits
        self.live = {}
        self.floor = -1
        self.count = count
        self.serial = 0

    def push(self, key, child):
        h, t = divmod(key, 1 << self.bits)
        assert self.floor < key
        if h not in self.live:
            self.live[h] = Epoch(self.bits)
            self.count['epochs used'] += 1
        epoch = self.live[h]
        dense = epoch.dense
        # The insertion serial breaks ties without consulting child ranks.
        epoch.push(t, (self.serial, child))
        self.serial += 1
        if epoch.dense and not dense:
            self.count['conversions'] += 1

    def peek(self):
        for h in sorted(self.live):
            t = self.live[h].runs.peek()
            if t is not None:
                return (h << self.bits) + t
        return None

    def drain(self, key):
        assert self.peek() == key and self.floor < key
        h, t = divmod(key, 1 << self.bits)
        tt, rows = self.live[h].drain()
        assert tt == t
        self.floor = key
        self.count['records drained'] += len(rows)
        return [child for i, child in rows]


def verify_tree(src, pred, dist, edges, w, count):
    assert dist[src] == 0 and pred[src] is None
    for v, length in enumerate(dist):
        if length == inf:
            assert pred[v] is None
            continue
        u = v
        seen = set()
        while u != src:
            assert u not in seen and pred[u] is not None
            seen.add(u)
            i = pred[u]
            e = edges[i]
            assert e.head == u and dist[e.tail] + w[i] == dist[u]
            u = e.tail
        count['paths traced'] += 1
    for e, weight in zip(edges, w):
        assert dist[e.head] <= dist[e.tail] + weight


def instances(g, count):
    # Pettie's broom shape with one common unit and many possible labels.
    for k in (2, 4, 8, 16):
        for unit in (1, 3, 1024, 8191):
            n = 4 * k
            arcs = [(i, i+1, unit) for i in range(k-1)]
            for v in range(k, n):
                arcs += [(k-1, v, unit), (v, 0, unit), (0, v, unit*(v % k))]
            yield n, arcs
    for j in range(count):
        n = g.randint(1, 45)
        weights = [0, 0, 1, 2, 3, 4, 7, 8, 9, 31, 32, 33, 127, 128, 255,
                   256, 257, 2**16-1, 2**16, 2**20+1]
        arcs = [(g.randrange(n), g.randrange(n), g.choice(weights))
                for _ in range(g.randint(0, 4*n))]
        if j % 2 == 0:
            arcs.extend((v, (v+1) % n, g.choice(weights)) for v in range(n))
        if j % 5 == 0:
            arcs.extend((v, v+1, 0) for v in range(n-1))
        yield n, arcs


def main(count, seed):
    g = Random(seed)
    stats = Counter()
    for j, (n, arcs) in enumerate(instances(g, count)):
        edges = [Arc(u, v, max(1, w), max(1, w)) for u, v, w in arcs]
        weights = tuple(w for u, v, w in arcs)
        b = g.randint(1, 8)
        p = g.randint(1, 4)
        ix = Index(n, edges, b, p, 8*p*(n+2).bit_length())
        stats['indexes'] += 1
        src = 0
        answers = {}
        for t in range(8):
            # Some deliberately tiny epochs exercise conversion to dense lists.
            bits = b + (b-1).bit_length() if t % 2 == 0 else g.randint(1, 4)
            pred = [None] * n
            labels = [inf] * n
            labels[src] = 0
            d = ix.query(weights, labels, stats,
                         calendar=lambda: Calendar(bits, stats), pred=pred)
            verify_tree(src, pred, d, edges, weights, stats)
            if src in answers:
                assert d == answers[src]
                stats['repeated source'] += 1
            answers[src] = d
            # No next source is selected until this vector has been returned.
            src = (sum((u+1)*x for u,x in enumerate(d) if x != inf)+t+1) % n
            if t == 6:
                src = 0
    assert stats['queries'] == 8*(16+count)
    assert stats['repeated source'] >= stats['indexes']
    print('Fixed-weight adaptive queries passed, seed', seed, dict(stats))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--trials', type=int, default=5000)
    parser.add_argument('--seed', type=int, default=126150)
    args = parser.parse_args()
    main(args.trials,args.seed)
