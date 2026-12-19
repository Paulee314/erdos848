#!/usr/bin/env python3
"""Rigorous enclosures of A_D, B_D, Q, K1, K2', J' (#848 note, Table tab:consts).
Partial products over primes <= P; tails bounded with tau = sum_{n>P} n^-2 < 1/(P-1):
 prod_{p>P}(1-c p^-2) lies in [1 - c*tau, 1] for c = 1, 2.
J' = 1 - A(1-Q) - Q B is decreasing in each of A, B, Q (since 0<Q<1, A<B), so
 J'(A_P, B_P, Q_P) <= J' <= J'(A_P(1-2tau), B_P(1-tau), Q_P(1-tau)).
Floating-point: products via fsum of log1p; rounding error < 1e-12, far below the tail width."""
import numpy as np, math, sys
from mpmath import mp, mpf, pi
P = int(float(sys.argv[1])) if len(sys.argv) > 1 else 5 * 10**7
s = np.ones(P + 1, dtype=bool); s[:2] = False
for i in range(2, int(P**0.5) + 1):
    if s[i]: s[i*i::i] = False
pr = np.nonzero(s)[0].astype(np.float64)
x = pr[pr >= 7] ** -2.0; p = pr[pr >= 7]
D = (p % 4 == 1) & (p >= 13); T3 = (p % 4 == 3)
A = math.exp(math.fsum(np.log1p(-2 * x[D]))); B = math.exp(math.fsum(np.log1p(-x[D]))); Q = math.exp(math.fsum(np.log1p(-x[T3])))
tau = 1.0 / (P - 1); eps = 1e-12
def J(a, b, q): return 1 - a * (1 - q) - q * b
Jlo = J(A, B, Q) - eps; Jhi = J(A * (1 - 2 * tau), B * (1 - tau), Q * (1 - tau)) + eps
K1lo = 1 - A - eps; K1hi = 1 - A * (1 - 2 * tau) + eps
mp.dps = 30; K2 = 1 - mpf('9.375') / pi**2
print("P =", P, " tau <", tau)
print("A_D in [%.10f, %.10f]" % (A * (1 - 2 * tau), A)); print("B_D in [%.10f, %.10f]" % (B * (1 - tau), B)); print("Q in [%.10f, %.10f]" % (Q * (1 - tau), Q))
print("K1 in [%.12f, %.12f]" % (K1lo, K1hi)); print("K2' = %s" % mp.nstr(K2, 15)); print("Jp in [%.12f, %.12f]" % (Jlo, Jhi))
print("72K2'+828J' <= %.6f" % (72 * float(K2) + 828 * Jhi)); print("(18-72K2')/828 = %.6f" % ((18 - 72 * float(K2)) / 828))
