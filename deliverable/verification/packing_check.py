"""Finite checks for the offset and serial number representation of Lemma 7.

A record uses d bits for the offset followed by d bits for the serial number.
The first record in a block is at its least significant end. Integer
comparisons of the unpacked fields give the lexicographic record order.
Python integers and dictionaries are used solely for correctness checks.
"""
from itertools import combinations_with_replacement, product
from random import Random


def pack(rows, width):
    return sum(key << (i*width) for i, key in enumerate(rows))


def split(word, count, width):
    return [(word >> (i*width)) & ((1 << width) - 1) for i in range(count)]


def table_entry(a, m, b, n, d):
    """One output block and the two consumption counts."""
    w = 2*d
    mask = (1 << w)-1
    i = j = z = 0
    for t in range(min(m+n, d)):
        if j == n or (i < m and (a & mask) <= (b & mask)):
            z |= (a & mask) << (t*w)
            a >>= w
            i += 1
        else:
            z |= (b & mask) << (t*w)
            b >>= w
            j += 1
    return z, i, j


def heads_entry(word, d):
    """Find the least live head. A set high bit indicates a valid entry."""
    w = 2*d
    valid = 1 << w
    best = pos = None
    for k in range(d+1):
        cur = word & (valid-1)
        if (word & valid) and (best is None or cur < best):
            best, pos = cur, k
        word >>= w+1
    return pos


def exhaustive():
    merges = heads = 0
    for d in (1,2):
        w = 2*d
        space = 1 << w
        blocks = [list(b) for n in range(d+1)
                  for b in combinations_with_replacement(range(space), n)]
        for a,b in product(blocks, repeat=2):
            z,i,j = table_entry(pack(a,w),len(a),pack(b,w),len(b),d)
            expected = sorted([(x,0) for x in a]+[(x,1) for x in b])[:d]
            assert i == sum(k==0 for x,k in expected)
            assert j == len(expected)-i
            assert split(z,i+j,w) == [x for x,k in expected] and z >> (w*(i+j)) == 0
            merges += 1
        for row in product([None]+list(range(space)), repeat=d+1):
            word = pack([space+x if x is not None else 0 for x in row],w+1)
            want = min(((x,i) for i,x in enumerate(row) if x is not None),
                       default=(None,None))[1]
            assert heads_entry(word,d) == want
            heads += 1
    print('All live block pairs and canonical head states at d=1,2 passed',
          'merges',merges,'heads',heads)


def random_merges():
    seed = 12037
    g = Random(seed)
    cases = 0
    for d in range(3,14):
        w = 2*d
        mask = (1 << (w*d))-1
        for _ in range(500):
            n = g.randrange(min(1<<d, 13*d)+1)
            slots = [g.randrange(1<<d) for _ in range(n)]
            rows = [[],[]]
            for i,slot in enumerate(slots):
                rows[g.randrange(2)].append((slot<<d)+i)
            a,b = [sorted(row) for row in rows]
            a,b = a[g.randrange(len(a)+1):],b[g.randrange(len(b)+1):]
            x,y = pack(a,w),pack(b,w)
            m,n = len(a),len(b)
            got=[]
            while m+n:
                z,i,j = table_entry(x & mask,min(m,d),y & mask,min(n,d),d)
                assert i+j == min(m+n,d)
                got.extend(split(z,i+j,w))
                x >>= w*i
                y >>= w*j
                m,n = m-i,n-j
            assert got == sorted(a+b)
            assert [(k>>d,k% (1<<d)) for k in got] == sorted((slots[k % (1<<d)],k % (1<<d)) for k in a+b)
            cases += 1
    print('Random packed run merges including partial heads passed',cases,'seed',seed)


if __name__ == '__main__':
    exhaustive()
    random_merges()
