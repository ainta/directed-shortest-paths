#!/usr/bin/env python3
"""Executable specification of the query proof, independent of the paper's RAM time bound.

The default priority queues here are binary heaps. A caller may supply an epoch calendar. The split operation, range minima,
tree navigation, and several assertions deliberately use direct enumeration.
The checker compares two constructions of the hierarchy and tests many
different length assignments against an independent implementation of Dijkstra.
No packages other than Python 3's standard library are required.
"""
import argparse
import heapq
import itertools
import random
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from math import inf

@dataclass(frozen=True)
class Arc:
    tail: int
    head: int
    low: int       # Lower bound on max(1, length).
    high: int      # Upper bound on max(1, length).


def components(vertices, arcs):
    """Strong components in topological order. Pairs in arcs are directed."""
    adj = {v: [] for v in vertices}
    rev = {v: [] for v in vertices}
    for x, y in arcs:
        adj[x].append(y)
        rev[y].append(x)
    seen = set()
    post = []
    def forward(x):
        if x not in seen:
            seen.add(x)
            for y in adj[x]:
                forward(y)
            post.append(x)
    def backward(x, block):
        if x not in seen:
            seen.add(x)
            block.append(x)
            for y in rev[x]:
                backward(y, block)
    for x in adj:
        forward(x)
    seen.clear()
    blocks = []
    for x in reversed(post):
        if x not in seen:
            blocks.append([])
            backward(x, blocks[-1])
    return blocks


def binary_hierarchy(n, arcs, scales):
    """Return the (nontrivial block, lower scale) pairs by recursive splitting."""
    result = {}
    def divide(vertices, edges, i, j):
        if len(vertices) < 2 or i >= j:
            return
        if i + 1 == j:
            groups = components(vertices, ((x, y) for x, y, z in edges if z < scales[j]))
            for g in groups:
                if len(g) > 1:
                    result[frozenset().union(*g)] = scales[i]
            return
        mid = (i + j) // 2
        groups = components(vertices, ((x, y) for x, y, z in edges if z < scales[mid]))
        owner = {x: r for r, group in enumerate(groups) for x in group}
        contracted = [frozenset().union(*g) for g in groups]
        sub = [[] for g in groups]
        outer = []
        for x, y, z in edges:
            v, u = owner[x], owner[y]
            if v == u:
                if z < scales[mid]:
                    sub[v].append((x, y, z))
            else:
                outer.append((contracted[v], contracted[u], z))
        for g, e in zip(groups, sub):
            divide(g, e, i, mid)
        divide(contracted, outer, mid, j)
    vs = [frozenset({x}) for x in range(n)]
    divide(vs, [(vs[e.tail], vs[e.head], e.low) for e in arcs], 0, len(scales)-1)
    return result


def dijkstra(n, edges, weights, seeds):
    adj = [[] for _ in range(n)]
    for e, w in zip(edges, weights):
        adj[e.tail].append((e.head, w))
    d = list(seeds)
    q = [(t, v) for v, t in enumerate(d) if t != inf]
    heapq.heapify(q)
    while q:
        t, u = heapq.heappop(q)
        if d[u] != t:
            continue
        for v, w in adj[u]:
            if t+w < d[v]:
                d[v] = t+w
                heapq.heappush(q, (t+w, v))
    return d


def choose(n, edges, b, p, h):
    """Use exact integer scores. The paper uses a histogram for the same calculation."""
    stop = max([1]+[e.low.bit_length() for e in edges])+b
    candidates = []
    for r in range(1, b+1):
        score = 0
        for e in edges:
            high = 1 << e.high.bit_length()
            for t in range(r, stop+1, b):
                if 1 << t > e.low:
                    val = high << (stop-t)
                    score += val + p * min(1 << stop, 4*h*val)
        candidates.append((score, r))
    return min(candidates)[1]


class Block:
    def __init__(self, idx, vertices, children=(), a=0):
        self.idx = idx
        self.vertices = tuple(vertices)
        self.children = tuple(children)
        self.a = a
        self.parent = None
        self.rank = None
        self.arcs = []
        self.boundary = False
        self.gamma = sum(c.gamma for c in children)
        for j, c in enumerate(children):
            c.parent = self
            c.rank = j


class Index:
    """Immutable after construction. A query can choose every length and every seed anew."""
    def __init__(self, n, edges, b, p, h, r=None):
        self.n, self.e, self.p, self.h = n, tuple(edges), p, h
        if r is None:
            r = choose(n, edges, b, p, h)
        stop = max([1]+[e.low.bit_length() for e in edges])+b
        self.scales = [1]+[1 << i for i in range(r, stop+1, b)]
        nodes = self.nodes = [Block(v, [v]) for v in range(n)]
        self.out = [[] for _ in nodes]
        self.link = [None for _ in edges]
        for k, e in enumerate(edges):
            assert 1 <= e.low <= e.high
            self.out[e.tail].append(k)
        parts = nodes[:]
        for a, z in zip(self.scales, self.scales[1:]):
            owner = {v: c for c in parts for v in c.vertices}
            def rel(limit):
                return [(owner[e.tail], owner[e.head]) for e in edges if e.low < limit]
            order = components(parts, rel(a))
            assert all(len(g) == 1 for g in order)
            rank = {g[0]: i for i, g in enumerate(order)}
            new = []
            for group in components(parts, rel(z)):
                if len(group) == 1:
                    new.append(group[0])
                    continue
                group.sort(key=rank.get)
                here = Block(len(nodes), [v for c in group for v in c.vertices], group, a)
                nodes.append(here)
                new.append(here)
                for c in group:
                    c.boundary = (4*h*c.gamma >= a)
                for k, e in enumerate(edges):
                    x, y = owner[e.tail], owner[e.head]
                    if x is y or x.parent is not here or y.parent is not here:
                        continue
                    assert self.link[k] is None
                    self.link[k] = (here, x, y)
                    if e.low < z:
                        here.gamma += e.high
                    if e.low < a:
                        assert x.rank < y.rank
                        x.arcs.append(y)
                        if 4*h*e.high >= a:
                            x.boundary = True
            parts = new
        self.roots = parts
        expected = binary_hierarchy(n, edges, self.scales)
        assert {frozenset(c.vertices): c.a for c in nodes[n:]} == expected

    def query(self, weights, seeds, counts=None, calendar=None, pred=None):
        if counts is None:
            counts = Counter()
        assert len(weights) == len(self.e) and len(seeds) == self.n
        assert all(0 <= w and e.low <= max(1,w) <= e.high for e,w in zip(self.e,weights))
        truth = dijkstra(self.n, self.e, weights, seeds)   # Only used by assertions below.
        d = list(seeds)
        first = {x: min(truth[v] for v in x.vertices) for x in self.nodes}
        for x in self.nodes:
            assert all(truth[v] <= first[x]+x.gamma for v in x.vertices)
        status = {x: 'cold' for x in self.nodes}
        cold = [None] * self.n
        for x in self.roots:
            for v in x.vertices:
                cold[v] = x
        estimate = {x: min(d[v] for v in x.vertices) for x in self.roots}
        queues = defaultdict(list if calendar is None else calendar)
        current = defaultdict(lambda: -1)
        appointment = {}
        inside = set()
        transmitting = set()
        pending = {}
        stop = {}
        baseline = defaultdict(set)
        marked = {}
        mark_counts = Counter()
        cold_counts = Counter()
        def book(x, t):
            P = x.parent
            if P is None:
                return
            assert status[P] == 'open'
            if t >= (stop[P] // P.a + 1)*P.a:
                return
            i = t // P.a
            assert i >= current[P]
            if i == current[P]:
                assert P in inside
                return
            if appointment.get(x) == i:
                return
            appointment[x] = i
            if calendar is None:
                heapq.heappush(queues[P], (i, x.rank, x))
            else:
                queues[P].push(i, x)
            counts['appointments'] += 1
        def settle(x):
            u, = x.vertices
            assert d[u] == truth[u]
            status[x] = 'done'
            cold[u] = None
            counts['settled'] += 1
            for k in self.out[u]:
                e = self.e[k]
                v = e.head
                t = d[u]+weights[k]
                counts['relaxations'] += 1
                if cold[v] is None:
                    assert d[v] <= t
                    continue
                if t < d[v]:
                    d[v] = t
                    if pred is not None:
                        pred[v] = k
                    A = cold[v]
                    assert status[A] == 'cold'
                    if t < estimate[A]:
                        estimate[A] = t
                        book(A, t)
                if self.link[k] is not None:
                    P, X, Y = self.link[k]
                    assert P in inside
                    if t < (current[P]+1)*P.a:
                        if P.a == 1:
                            assert weights[k] == 0
                        else:
                            assert X.rank < Y.rank and e.low < P.a
                        if marked.get(Y) != current[P]:
                            assert P in transmitting
                            pending[P].append(Y)
        def run(x, deadline):
            assert status[x] != 'done'
            if status[x] == 'cold':
                if estimate[x] >= deadline:
                    assert first[x] >= deadline
                    return
                assert first[x] == estimate[x]
                if x in appointment:
                    del appointment[x]
                    if calendar is not None:
                        counts['earlier activations'] += 1
                if not x.children:
                    settle(x)
                    return
                status[x] = 'open'
                stop[x] = estimate[x] + x.gamma
                for y in x.children:
                    for v in y.vertices:
                        cold[v] = y
                    estimate[y] = min(d[v] for v in y.vertices)
                    book(y, estimate[y])
            q = queues[x]
            while True:
                i = (q[0][0] if q else None) if calendar is None else q.peek()
                if i is None or i*x.a >= deadline:
                    if calendar is not None and i is not None:
                        counts['deadline stops with queued records'] += 1
                    break
                assert i > current[x]
                current[x] = i
                ready = []
                if calendar is None:
                    batch = []
                    while q and q[0][0] == i:
                        batch.append(heapq.heappop(q)[2])
                else:
                    batch = q.drain(i)
                for y in batch:
                    if appointment.get(y) == i:
                        del appointment[y]
                        if status[y] != 'done':
                            ready.append(y)
                if ready:
                    interval(x, ready)
            if all(status[y]=='done' for y in x.children):
                status[x] = 'done'
            else:
                assert stop[x] >= deadline and x.parent
                book(x, deadline)
            assert all(cold[v] is None or truth[v] >= deadline for v in x.vertices)
        def interval(P, ready):
            inside.add(P)
            i = current[P]
            left, right = i*P.a, (i+1)*P.a
            assert all(cold[v] is None or truth[v] >= left for v in P.vertices)
            assert set(ready) == {x for x in P.children if status[x]=='open' or
                                  (status[x]=='cold' and estimate[x]<right)}
            pending[P] = []
            if P.a == 1:
                line = deque(ready)
                transmitting.add(P)
                while line:
                    x = line.popleft()
                    assert len(x.vertices)==1
                    if status[x]=='done':
                        continue
                    marked[x] = i
                    run(x, right)
                    if pending[P]:
                        counts['unit notifications'] += len(pending[P])
                        line.extend(pending[P])
                        pending[P].clear()
                transmitting.remove(P)
            else:
                pq = []
                rev = defaultdict(list)
                evaluated = set()
                internal = []
                active = deque(sorted(baseline[P], key=lambda z:z.rank))
                counts['persistent uses'] += len(active)
                assert set(active)=={x for x in ready if status[x]=='open' and x.boundary}
                stamps = []
                def on_frontier(x):
                    if x not in baseline[P]:
                        heapq.heappush(pq, (x.rank,x))
                        counts['boundary insertions' if x.boundary else 'layer insertions'] += 1
                def expose(starts):
                    layer = starts
                    volume = depth = 0
                    while layer:
                        ordinary = []
                        for x in layer:
                            if status[x]=='done' or marked.get(x) == i:
                                continue
                            marked[x] = i
                            stamps.append(x)
                            mark_counts[x] += 1
                            if status[x] == 'cold':
                                cold_counts[x] += 1
                            assert left-x.gamma <= first[x] < right+P.a
                            if x.boundary:
                                on_frontier(x)
                            else:
                                ordinary.append(x)
                        if len(ordinary)*self.p <= volume:
                            for x in ordinary:
                                on_frontier(x)
                            break
                        volume += len(ordinary)
                        depth += 1
                        assert depth <= self.h
                        layer = []
                        for x in ordinary:
                            internal.append(x)
                            for y in x.arcs:
                                if status[y] != 'done':
                                    layer.append(y)
                                    rev[y].append(x)
                def visit(x, frontier=False):
                    if x in evaluated:
                        return
                    for y in rev[x]:
                        visit(y)
                    if frontier:
                        transmitting.add(P)
                    run(x, right)
                    if frontier:
                        transmitting.remove(P)
                    evaluated.add(x)
                expose(ready)
                while active or pq:
                    if active and (not pq or active[0].rank < pq[0][0]):
                        x = active.popleft()
                    else:
                        _, x = heapq.heappop(pq)
                    visit(x, True)
                    expose(pending[P])
                    counts['arrivals'] += len(pending[P])
                    pending[P].clear()
                for x in internal:
                    visit(x)
                assert len(stamps)==len(evaluated)
                for x in stamps:
                    if x.boundary:
                        if status[x]=='open':
                            baseline[P].add(x)
                        else:
                            baseline[P].discard(x)
            assert all(cold[v] is None or truth[v] >= right for v in P.vertices)
            inside.remove(P)
        for x in self.roots:
            run(x, inf)
        for x, num in mark_counts.items():
            assert num <= 3+x.gamma//x.parent.a and cold_counts[x] <= 2
        assert d == truth
        counts['queries'] += 1
        return d


def sweep():
    stats=Counter()
    options=[None, (1,1), (1,4), (3,7), (32,2048)]
    pairs=[p for p in itertools.product(range(3),repeat=2) if p[0]!=p[1]]
    configs=0
    for choice in itertools.product(options,repeat=6):
        e=[Arc(u,v,*iv) for (u,v),iv in zip(pairs,choice) if iv is not None]
        ix=Index(3,e,b=3,p=2,h=16)
        configs+=1
        for rep,seeds in enumerate([[0,inf,inf],[511,0,32],[512,513,514],[inf,7,inf]]):
            w=[(0 if a.low==1 else a.low,a.high,a.low,(a.high+a.low)//2)[rep] for a in e]
            ix.query(w,seeds,stats)
    print('Exhaustive interval graphs:',configs,dict(stats),flush=True)


def random_sweep(repetitions,seed=123820):
    rg=random.Random(seed)
    stats=Counter()
    for num in range(repetitions):
        n=rg.randint(1,48)
        e=[]
        b=rg.randint(1,10)
        p=rg.randint(1,4)
        h=8*p*(n+2).bit_length()
        m=rg.randint(0,5*n)
        for j in range(m):
            u,v=rg.randrange(n),rg.randrange(n)
            low=rg.choice([1,1,2,3,4,rg.randint(1,20),1 << rg.randrange(24),rg.randint(1,1<<rg.randrange(24))])
            high=low*rg.choice([1,1,2,b,rg.randint(1,10)])
            e.append(Arc(u,v,low,high))
        if num%3==0:
            for i in range(n):
                low=1 << rg.randrange(18)
                e.append(Arc(i,(i+1)%n,low,low*rg.randint(1,b)))
        r=rg.choice([None,rg.randint(1,b)])
        index=Index(n,e,b,p,h,r)
        for rep in range(3):
            seeds=[inf]*n
            numsrc=[1,rg.randint(0,n),n][rep]
            for v in rg.sample(range(n),numsrc):
                seeds[v]=0 if rep==0 else rg.randrange(1 << rg.randrange(24))
            w=[rg.randint(0 if a.low==1 else a.low,a.high) for a in e]
            index.query(w,seeds,stats)
    print('Random interval graphs:',repetitions,'seed:',seed,dict(stats),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--trials',type=int,default=10000)
    parser.add_argument('--seed',type=int,default=123820)
    parser.add_argument('--skip-exhaustive',action='store_true')
    args=parser.parse_args()
    if not args.skip_exhaustive:
        sweep()
    random_sweep(args.trials,args.seed)
