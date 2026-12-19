#!/usr/bin/env python3
"""Exact re-derivation of Theorem thm:opt of the #848 stability note, from the definitions alone.
Outputs closed_pairs.tsv: one row per compatible pair (A,B) of Galois-closed signature sets, with the
integer weight counts (n1, nK, nJ) of the realized type set, so that F = (n1 + nK*K2' + nJ*J')/900 exactly.
"""
import itertools, math, json, hashlib, sys
from fractions import Fraction as Fr
M = 900
def glued(s, t):
    x = s * t + 1
    return x % 4 == 0 or x % 9 == 0 or x % 25 == 0
G = [[glued(s, t) for t in range(M)] for s in range(M)]
inC = [s % 25 in (7, 18) for s in range(M)]
cls = [7 if s % 25 == 7 else 18 if s % 25 == 18 else None for s in range(M)]
sigs = [(a, b) for a in range(4) for b in range(9)]
sid = {g: i for i, g in enumerate(sigs)}
sig = [sid[(s % 4, s % 9)] for s in range(M)]
# --- (F3) and signature reduction checks, exhaustive over 900x900 ---
assert sum(inC) == 72
for s in range(M):
    if inC[s]: assert G[s][s]
    else: assert not G[s][s]
    for t in range(M):
        if inC[s] and inC[t] and cls[s] == cls[t]: assert G[s][t]
Rrel = [[(sigs[i][0] * sigs[j][0] + 1) % 4 == 0 or (sigs[i][1] * sigs[j][1] + 1) % 9 == 0 for j in range(36)] for i in range(36)]
for s in range(M):
    for t in range(M):
        if inC[s] and (not inC[t] or cls[t] != cls[s]):   # cross-class or C vs non-C
            assert G[s][t] == Rrel[sig[s]][sig[t]], (s, t)
for g in range(36):
    assert sum(1 for s in range(M) if sig[s] == g and not inC[s]) == 23
    assert sum(1 for s in range(M) if sig[s] == g and inC[s]) == 2
FULL = frozenset(range(36))
Ri = [frozenset(j for j in range(36) if Rrel[i][j]) for i in range(36)]
def R(X):
    r = FULL
    for i in X: r = r & Ri[i]
    return r
# closed sets = {R(X)} = intersection-closure of {R(i)} together with FULL (= R(empty)); exhaustive
closed = {FULL}
frontier = [FULL]
while frontier:
    nxt = []
    for c in frontier:
        for i in range(36):
            d = c & Ri[i]
            if d not in closed: closed.add(d); nxt.append(d)
    frontier = nxt
closed = sorted(closed, key=lambda c: (len(c), sorted(c)))
for c in closed: assert R(R(c)) == c
print("closed sets:", len(closed), " sizes:", sorted(len(c) for c in closed))
pairs = [(A, B) for A in closed for B in closed if R(A) <= B]
print("compatible pairs:", len(pairs))
K_lo, K_hi = 0.05011390, 0.05011395   # paper table enclosures (re-checked by consts848.py)
J_lo, J_hi = 0.01424497, 0.01424500
rows = []
for A, B in pairs:
    Y = A & B
    S = [s for s in range(M) if (cls[s] == 7 and sig[s] in A) or (cls[s] == 18 and sig[s] in B) or (not inC[s] and sig[s] in Y)]
    in7only = all(cls[s] == 7 for s in S); in18only = all(cls[s] == 18 for s in S)
    if not S or in7only or in18only: continue          # outside Sigma
    n1 = nK = nJ = 0
    for s in S:
        if not inC[s]: nJ += 1
        elif all(G[s][t] for t in S): n1 += 1
        else: nK += 1
    rows.append((n1, nK, nJ, len(A), len(B), sorted(A), sorted(B)))
print("pairs in Sigma:", len(rows))
def hi(r): return r[0] + r[1] * K_hi + r[2] * J_hi
def lo(r): return r[0] + r[1] * K_lo + r[2] * J_lo
rows.sort(key=lambda r: -hi(r))
top = [r for r in rows if lo(r) >= 18 - 1e-12]
print("value-18 configurations:", len(top), [(r[0], r[1], r[2]) for r in top])
rest = [r for r in rows if r not in top]
assert all(hi(r) < 18 for r in rest)
r2 = rest[0]
print("runner-up (n1,nK,nJ):", r2[:3], "F in [%.7f, %.7f]" % (lo(r2) / M, hi(r2) / M))
others = [r for r in rest if r[:3] != r2[:3]]
print("next below runner-up, max hi:", max(hi(r) for r in others) / M, " runner-up lo:", lo(r2) / M,
      " separated:", lo(r2) > max(hi(r) for r in others))
withJ = [r for r in rows if r[2] > 0]
print("max over configurations with a non-C type:", max(withJ, key=hi)[:3])
print("distinct (n1,nK,nJ) triples:", len({r[:3] for r in rows}))
with open("closed_pairs.tsv", "w") as f:
    f.write("# n1\tnK\tnJ\t|A|\t|B|\tA(signature indices)\tB(signature indices)\t; signature index = 9*(s mod 4) + (s mod 9); F = (n1 + nK*K2' + nJ*J')/900\n")
    for r in rows:
        f.write("%d\t%d\t%d\t%d\t%d\t%s\t%s\n" % (r[0], r[1], r[2], r[3], r[4], ",".join(map(str, r[5])), ",".join(map(str, r[6]))))
print("sha256 closed_pairs.tsv:", hashlib.sha256(open("closed_pairs.tsv", "rb").read()).hexdigest())
# --- Proposition only-two: witnesses for the 14 inadmissible cross pairs ---
def sqf(n):
    d = 2
    while d * d <= n:
        if n % (d * d) == 0: return False
        d += 1
    return True
U = [7, 32, 57, 82]; V = [18, 43, 68, 93]
print("cross pairs mod 100:")
for u in U:
    for v in V:
        # admissible iff no a=u,v (mod 100) pair has ab+1 squarefree; search smallest witness
        w = None
        for a in range(u, 5000, 100):
            for b in range(v, 5000, 100):
                if sqf(a * b + 1): w = (a, b, a * b + 1); break
            if w: break
        print(" ", (u, v), "witness a,b,ab+1 =" if w else "NO WITNESS (obstructed)", w if w else "")
