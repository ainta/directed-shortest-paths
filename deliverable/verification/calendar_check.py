"""Differential checker for one monotone calendar epoch.

Each run is represented by its live suffix in a Python list. Tables in the
proof are simulated explicitly, including the two-block merge with partial
last blocks. This checks the transitions, not the unit-cost performance.
"""
from collections import Counter, defaultdict
import heapq
import random


def twoway(x, y, size):
    out = []
    i = j = 0
    while i < len(x) or j < len(y):
        portion = [(z,0) for z in x[i:i+size]]+[(z,1) for z in y[j:j+size]]
        for z, side in sorted(portion)[:size]:
            out.append(z)
            if side == 0:
                i += 1
            else:
                j += 1
    assert out == sorted(x+y)
    return out


class Runs:
    def __init__(self, bits):
        self.bits = bits
        self.n = 0
        self.rows = {}
    def push(self, t):
        M = 1 << self.bits
        assert 0 <= t < M and self.n < M
        a = [(t, self.n)]
        i = 0
        while i in self.rows:
            a = twoway(a, self.rows.pop(i), self.bits)
            i += 1
        self.rows[i] = a
        self.n += 1
        assert sum(1<<j for j in self.rows) == self.n
    def peek(self):
        return min((a[0][0] for a in self.rows.values() if a), default=None)
    def pop(self):
        key, j = min((a[0], j) for j,a in self.rows.items() if a)
        del self.rows[j][0]
        return key


class Epoch:
    def __init__(self, bits):
        self.bits = bits
        self.M = 1 << bits
        self.runs = Runs(bits)
        self.dense = False
        self.refs = []
        self.floor = -1
    def push(self, t, payload):
        assert self.floor < t < self.M
        if self.dense:
            if not self.lists[t]:
                self.runs.push(t)
            self.lists[t].append(payload)
            return
        self.refs.append(payload)
        self.runs.push(t)
        if self.runs.n == self.M:
            self.dense = True
            self.lists = [[] for _ in range(self.M)]
            for a in self.runs.rows.values():
                for t, serial in a:
                    self.lists[t].append(self.refs[serial])
            self.runs = Runs(self.bits)
            self.refs.clear()
            for t, a in enumerate(self.lists):
                if a:
                    self.runs.push(t)
    def drain(self):
        t = self.runs.peek()
        assert self.floor < t
        self.floor = t
        if self.dense:
            tt, _ = self.runs.pop()
            assert tt == t
            a, self.lists[t] = self.lists[t], []
        else:
            a = []
            while self.runs.peek() == t:
                tt, serial = self.runs.pop()
                assert tt == t
                a.append(self.refs[serial])
        return t, sorted(a)


def check(seed=901347):
    rg = random.Random(seed)
    c = Counter()
    for b in range(1,10):
        for _ in range(120):
            a = Epoch(b)
            ref = defaultdict(list)
            items = rg.randrange(1, a.M * 5)
            for id_ in range(items):
                if a.floor == a.M-1:
                    break
                L = a.floor+1
                t = rg.randrange(L, min(a.M,L+a.M//4+1))
                a.push(t, id_)
                ref[t].append(id_)
                c['submissions'] += 1
                if rg.randrange(12) == 1:
                    u = min(ref)
                    assert a.drain() == (u,ref.pop(u))
                    c['drains'] += 1
            while ref:
                t = min(ref)
                assert a.drain() == (t,ref.pop(t))
                c['drains'] += 1
            c['epochs'] += 1
            c['conversions'] += a.dense
            assert a.runs.peek() is None
    print('Calendar checks:', dict(c), 'seed:', seed)

if __name__ == '__main__':
    check()
