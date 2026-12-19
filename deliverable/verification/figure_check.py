"""Reproduce the paper's two small examples, including the late predecessor.

Parameters are chosen to exhibit one slot of the algorithm. They are not
intended to implement the large-n parameter formula at n = 7.
"""
from collections import Counter
from math import inf
from check import Arc, Index


def fixed(arcs):
    return [Arc(u, v, max(1,w), max(1,w)) for u,v,w in arcs], [w for u,v,w in arcs]


def frontier_figure():
    x1,x2,y1,y2,u,z,f = range(7)
    # Cost-4096 return arcs ensure a single root. Neither belongs to D_P.
    arcs = [(x1,y1,15),(x2,y2,15),(x2,u,1),(y1,f,15),(y2,f,15),
            (u,z,16),(z,f,1),(f,x1,4096),(f,x2,4096)]
    edges, weights = fixed(arcs)
    ix = Index(7, edges, b=12, p=2, h=64, r=12)
    root, = ix.roots
    assert root.a == 4096 and len(root.children)==7
    assert {x.vertices[0] for x in root.children if x.boundary} == {u}
    assert ix.nodes[u].rank < ix.nodes[z].rank < ix.nodes[f].rank
    stats = Counter()
    pred = [None]*7
    got = ix.query(weights, [0,0,inf,inf,inf,inf,inf], stats, pred=pred)
    assert got == [0,0,15,15,1,17,18]
    assert weights[pred[f]] == 1 and edges[pred[f]].tail == z
    assert stats['arrivals'] == stats['layer insertions'] == stats['boundary insertions'] == 1
    print('Frontier example passed', got, 'final predecessor of f is z')


def last_slot():
    edges, weights = fixed([(0,1,8),(1,2,1),(2,0,1)])
    ix = Index(3, edges, b=3, p=2, h=48, r=3)
    root, = ix.roots
    assert root.a == 8 and root.gamma == 10
    got = ix.query(weights, [11,inf,22])
    assert got == [11,19,20]
    print('Last slot example passed', got)


if __name__ == '__main__':
    frontier_figure()
    last_slot()
