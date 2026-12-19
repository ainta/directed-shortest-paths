#!/usr/bin/env python3
"""Check reuse of a hierarchy built with just ordered edge classes.

The represented partitions are Python sets for transparency. This compares
combinatorial operations and distances, with no claim about Python runtime.
"""
from bisect import bisect_right
from collections import Counter
from math import inf
from argparse import ArgumentParser
from itertools import product
import random
from check import Arc, Index, binary_hierarchy, choose


class ClassIndex:
    def __init__(self, n, classes):
        self.n = n
        self.arcs = list(classes)
        levels = sorted({x for u, v, x in classes})
        self.c = len(levels)
        assert levels == list(range(1, self.c+1))
        self.nodes = binary_hierarchy(n, [Arc(u,v,c,c) for u,v,c in classes],
                                      list(range(1,self.c+2)))
        # Sets and a quadratic scan are only for storing the parent relation
        # readably in this independent test of the relabelling rule.
        self.parent = {x:min((y for y in self.nodes if x<y),key=len,default=None)
                       for x in self.nodes}

    def evaluate(self, w, seeds, b, p, stats):
        assert len(w)==len(self.arcs) and all(y>=0 for y in w)
        h = 8*p*(self.n+2).bit_length()
        base = [inf]*(self.c+1)
        for (u,v,c),y in zip(self.arcs,w):
            base[c] = min(base[c],max(y,1))
        for c in range(self.c-1,0,-1):
            base[c] = min(base[c],base[c+1])
        assert all(1 <= x < inf for x in base[1:])
        edges = [Arc(u,v,base[c],max(1,y)) for (u,v,c),y in zip(self.arcs,w)]
        r = choose(self.n, edges, b, p, h)
        stop = max([1]+[e.low.bit_length() for e in edges])+b
        scales = [1]+[1<<i for i in range(r,stop+1,b)]
        # First index with scale strictly above the lower bound.
        idx = {x:bisect_right(scales,base[c]) for x,c in self.nodes.items()}
        collapsed = {x:scales[q-1] for x,q in idx.items()
                     if idx.get(self.parent[x])!=q}
        # Independent from the prefix hierarchy, rebuild the whole graph
        # at the selected thresholds as well as by binary recursion.
        expected = binary_hierarchy(self.n,edges,scales)
        assert collapsed == expected
        stats['old merges'] += len(self.nodes)
        stats['retained merges'] += len(collapsed)
        stats['absorbed merges'] += len(self.nodes)-len(collapsed)
        stats['classes'] += self.c
        ix = Index(self.n,edges,b,p,h,r)
        assert ix.scales==scales
        result = ix.query(w,seeds,stats)
        return result


def exhaustive():
    stats = Counter()
    endpoints = [(x,y) for x in range(3) for y in range(3) if x!=y]
    count = 0
    for states in product(range(4),repeat=6):
        present = sorted({s for s in states if s})
        classes = [(x,y,present.index(c)+1) for (x,y),c in zip(endpoints,states) if c]
        oracle = ClassIndex(3,classes)
        count += 1
        for j,base in enumerate([(0,0,0),(1,2,3),(3,16,250),(0,1,1<<19),(253,253,511)]):
            w = [base[c-1]+(i%2 if j==2 else 0) for i,(x,y,c) in enumerate(classes)]
            oracle.evaluate(w,[j,inf,7 if j==2 else inf],3,2,stats)
    print('Exhaustive class graphs:',count,dict(stats),flush=True)


def sweep(trials,seed):
    rg = random.Random(seed)
    stats = Counter()
    for case in range(trials):
        n = rg.randint(2,40)
        m = rg.randrange(5*n)
        arcs = [(rg.randrange(n),rg.randrange(n)) for i in range(m)]
        if case%2==0:
            arcs.extend((i,(i+1)%n) for i in range(n))
        m = len(arcs)
        num = rg.randint(1,m) if m else 0
        ranks = list(range(1,num+1))+[rg.randint(1,num) for _ in range(m-num)]
        rg.shuffle(ranks)
        classes = [(x,y,c) for (x,y),c in zip(arcs,ranks)]
        oracle = ClassIndex(n,classes)
        for rep in range(3):
            b = rg.randint(1,10)
            p = rg.randint(1,4)
            # Include strictly nondecreasing costs, inversions within the
            # distortion allowance, repeated scales, zeros and heavier tails.
            scales = [None]+sorted(rg.choice([1,1,2,1<<rg.randrange(30),
                                              rg.randrange(1,1<<20)]) for _ in range(num))
            weights = []
            for x,y,c in classes:
                z = scales[c]
                w = z if rep==0 else z*rg.randint(1,b)
                if rep==2 and rg.randrange(25)==0:
                    w *= 25
                if z==1 and rg.randrange(4)==0:
                    w = 0
                weights.append(w)
            labels = [inf]*n
            for v in rg.sample(range(n),[1,rg.randrange(n+1),n][rep]):
                labels[v] = 0 if not rep else rg.randrange(1<<27)
            oracle.evaluate(weights,labels,b,p,stats)
    print('Random class graphs:',trials,'seed:',seed,dict(stats),flush=True)


if __name__=='__main__':
    ap = ArgumentParser()
    ap.add_argument('--trials',type=int,default=10000)
    ap.add_argument('--seed',type=int,default=179283)
    opts = ap.parse_args()
    exhaustive()
    sweep(opts.trials,opts.seed)
