"""Verify column certificates, obstruction examples, and the published totals independently."""
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import json


def check_columns(p):
    total = 0
    for r in range(1, p):
        paths = json.loads(Path(f"columns/{p}/{r}.json").read_text())["paths"]
        expected = set(combinations(range(p), r))
        for path in paths:
            assert len(path) == p
            prev = None
            for raw in path:
                v = tuple(reversed(raw))
                expected.remove(v)
                if prev is not None:
                    changes = [b-a for a, b in zip(prev, v) if a != b]
                    assert changes == [1]
                prev = v
        assert not expected
        total += len(paths)
    return total


def check_obstruction(p):
    k = p-2
    tested = 0
    for B in range(2, k-1):
        for d in range(1, min(B, k-B)+1):
            # Alternating nonempty blocks 0,1,0,1,... ending with 1.
            bits = [0]*(k-B-d+1) + [1]*(B-d+1) + [0,1]*(d-1)
            pi = sorted(range(k), key=lambda i: -bits[i])
            assert pi[B-1] == k-1
            offsets = [0]
            for u, v in zip(pi, pi[1:]):
                offsets.append(offsets[-1]+int(u > v))
            assert offsets[-1] == 1 and offsets[B-1] == 0
            s = (d-1)*p+B+2
            count = 0
            for y in combinations(range(p+1), k):
                w = [0]*k
                for i, pos in enumerate(pi):
                    w[pos] = y[i]-offsets[i]
                assert sorted(range(k), key=lambda j: (w[j],-j)) == pi
                bars = [w[0]]
                for v in w[1:]:
                    bars.append(bars[-1]+1+(v-bars[-1]-1)%p)
                accepted = 0 <= s+k-1-bars[-1] < p
                assert accepted == (tuple(range(B)) == y[:B])
                count += accepted
            assert count == comb(p+1-B, 3) and count%p != 0
            tested += 1
    return tested


def totals(p):
    cuts = json.loads(Path(f'peel{p}.json').read_text())
    n = (p-1)**2
    mass = [1]
    for _ in range(p-1):
        nxt = [0]*(len(mass)+p-1)
        for s, coefficient in enumerate(mass):
            for digit in range(p):
                nxt[s+digit] += coefficient
        mass = nxt
    assert [c['hi'] for c in cuts] == [s for s in range(1,n+1) if s%p]
    out = Counter()
    for c in cuts:
        l,h = c['lo'],c['hi']
        assert l == out['layers'] and sum(mass[l:h+1]) == c['points']
        out['layers'] = h+1
        known = h<p or n-l<p or l==h and h%p in (2,p-1)
        new = not known and l==h and h%p in (3,p-2)
        if new:
            assert c['adaptive'] == c['points']
            out['new_cuts'] += 1
            out['new_points'] += c['points']
        if not (known or new):
            assert 0 < c['chamber_loss_lower_bound'] <= c['points']-c['adaptive']
            out['remaining_cuts'] += 1
            out['uncovered'] += c['points']-c['adaptive']
        else:
            out['complete_cuts'] += 1
            out['complete_points'] += c['points']
    assert out.pop('layers') == n+1 and sum(mass)==p**(p-1)
    return dict(out)


if __name__ == '__main__':
    for p in (7,11,13):
        print(json.dumps(dict(p=p,verified_columns_paths=check_columns(p),
                              obstruction_examples=check_obstruction(p),**totals(p))))
