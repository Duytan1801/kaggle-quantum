#!/usr/bin/env python3
"""Rank-45 tower seed for GF(2^12) multiplication (kickmix modulus 0x1053).

Structure: GF(2^12) = GF(2^4)[y]/g (g = irreducible cubic over GF(2^4)).
Outer: Toom-3 (5 pointwise GF(2^4) products). Inner: polytof's verified
rank-9 GF(2^4) bilinear scheme. Interpolation + reduction are F_2-linear
(folded into W). 45 binary terms, transformed to kickmix coordinates.

Exact check over all 16.7M inputs before saving.
"""
import json
import os
import numpy as np

M4 = 0b10011  # x^4 + x + 1


def g4_mul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & 0x10:
            a ^= M4
    return r & 0xF


def g4_inv(a):
    for x in range(1, 16):
        if g4_mul(a, x) == 1:
            return x
    raise AssertionError


G_A, G_B, G_C = None, None, None


def find_g():
    for a in range(16):
        for b in range(16):
            for c in range(1, 16):
                roots = sum(1 for x in range(16)
                            if g4_mul(g4_mul(x, x), x) ^ g4_mul(a, g4_mul(x, x))
                            ^ g4_mul(b, x) ^ c == 0)
                if roots == 0:
                    return (a, b, c)
    raise AssertionError


def t_mul(u, v):
    u0, u1, u2 = u & 15, (u >> 4) & 15, (u >> 8) & 15
    v0, v1, v2 = v & 15, (v >> 4) & 15, (v >> 8) & 15
    d = [g4_mul(u0, v0),
         g4_mul(u0, v1) ^ g4_mul(u1, v0),
         g4_mul(u0, v2) ^ g4_mul(u1, v1) ^ g4_mul(u2, v0),
         g4_mul(u1, v2) ^ g4_mul(u2, v1),
         g4_mul(u2, v2)]
    A, B, C = G_A, G_B, G_C
    d[3] ^= g4_mul(d[4], A)
    d[2] ^= g4_mul(d[4], g4_mul(A, A) ^ B)
    d[1] ^= g4_mul(d[4], g4_mul(A, B) ^ C)
    d[0] ^= g4_mul(d[4], g4_mul(A, C))
    d[2] ^= g4_mul(d[3], A)
    d[1] ^= g4_mul(d[3], B)
    d[0] ^= g4_mul(d[3], C)
    return d[0] | (d[1] << 4) | (d[2] << 8)


def _pow_theta(theta, i):
    v = 1
    for _ in range(i):
        v = t_mul(v, theta)
    return v


def _gf2_rank(vecs):
    import numpy as _np
    mat = _np.array(vecs, dtype=np.int64) % 2
    rk = 0
    col = 0
    rows = mat.copy()
    for r in range(rows.shape[0]):
        piv = None
        for c in range(col, rows.shape[1]):
            if rows[r][c]:
                piv = c
                break
        if piv is None:
            continue
        rk += 1
        col = piv + 1
    return rk


def _solve_dep(vecs, dep_vec, dep):
    """c with sum c_i vecs_i = dep_vec, c_dep = 1 (vec dep is dependent on 0..dep-1)."""
    import numpy as _np
    A = _np.array(vecs[:dep], dtype=np.int64) % 2      # dep x 12
    target = _np.array(dep_vec, dtype=np.int64) % 2
    # solve A^T c = target for c in F2^dep, c has dep unknowns (rows of A^T)
    M = A.T.copy()                                     # 12 x dep
    b = target.copy()
    piv_cols = []
    r = 0
    for col in range(dep):
        piv = None
        for rr in range(r, M.shape[0]):
            if M[rr][col]:
                piv = rr
                break
        if piv is None:
            continue
        M[[r, piv]] = M[[piv, r]]
        b[r], b[piv] = b[piv], b[r]
        for rr in range(M.shape[0]):
            if rr != r and M[rr][col]:
                M[rr] ^= M[r]
                b[rr] ^= b[r]
        piv_cols.append(col)
        r += 1
    c = [0] * (dep + 1)
    for i, col in enumerate(piv_cols):
        c[col] = b[i]
    c[dep] = 1
    return c


def k_pow(x, k, k_mul):
    v = 1
    for _ in range(k):
        v = k_mul(x, v)
    return v


def build_iso():
    """phi: tower 12-bit encoding -> kickmix 12-bit encoding."""
    theta = None
    for e in range(2, 4096):
        order, v = 1, e
        while v != 1:
            v = t_mul(v, e)
            order += 1
            if order > 4095:
                break
        if order == 4095:
            theta = e
            break
    assert theta is not None, 'no primitive element found'
    tlog = {}
    v = 1
    for k in range(4095):
        tlog[v] = k
        v = t_mul(v, theta)
    MK = 4179

    def k_mul(a, b):
        r = 0
        while b:
            if b & 1:
                r ^= a
            b >>= 1
            a <<= 1
            if a & 0x1000:
                a ^= MK
        return r & 0xFFF

    # theta_k must be a ROOT OF THE SAME MINIMAL POLYNOMIAL as theta_t,
    # else the log-map is multiplicative but not F2-linear.
    # minpoly of theta_t over F2: smallest i with {1,th,..,th^i} dependent.
    import numpy as _np
    def _tower_bit(e):
        return [(e >> j) & 1 for j in range(12)]
    vecs = [_tower_bit(1)]
    dep = None
    piv = {}
    for e_vec in vecs:
        v = 0
        for j in range(12):
            if e_vec[j]:
                v ^= 1 << j
        vv = v
        while vv:
            b = vv.bit_length() - 1
            if b in piv:
                vv ^= piv[b]
            else:
                piv[b] = vv
                break
    for i in range(1, 13):
        e_vec = _tower_bit(_pow_theta(theta, i))
        v = 0
        for j in range(12):
            if e_vec[j]:
                v ^= 1 << j
        vv = v
        while vv:
            b = vv.bit_length() - 1
            if b in piv:
                vv ^= piv[b]
            else:
                piv[b] = vv
                break
        else:
            dep = i
            break
        vecs.append(e_vec)
    assert dep is not None, 'theta does not generate degree-12'
    # dependency: sum c_i theta^i = 0 with c_dep = 1; recover c from vectors
    dep_vec = _tower_bit(_pow_theta(theta, dep))
    c = _solve_dep(vecs, dep_vec, dep)
    # find root of the same minpoly in the kickmix field
    root = None
    for x in range(2, 4096):
        acc = 0
        for i, ci in enumerate(c):
            if ci:
                acc ^= k_pow(x, i, k_mul)
        if acc == 0:
            root = x
            break
    assert root is not None, 'no conjugate root found'
    phi = np.zeros(4096, dtype=np.int32)
    v = 1
    for k in range(4095):
        phi[v] = k_pow(root, k, k_mul)
        v = t_mul(v, theta)
    return phi, theta


def kexp_get(k, k_mul):
    v = 1
    for _ in range(k):
        v = k_mul(v, 2)
    return v


S9 = [(1, 1, 9), (12, 12, 3), (13, 13, 10), (14, 14, 1), (8, 8, 6),
      (6, 6, 7), (15, 15, 14), (4, 4, 2), (11, 11, 12)]


def g4_lin_solve(Amat, B):
    """Solve Amat @ X = B over GF(2^4); Amat 3x3, B 3xm."""
    A = [row[:] for row in Amat]
    X = [list(B[r]) for r in range(3)]
    for col in range(3):
        piv = next(r for r in range(col, 3) if A[r][col])
        if piv != col:
            A[col], A[piv] = A[piv], A[col]
            X[col], X[piv] = X[piv], X[col]
        iv = g4_inv(A[col][col])
        for r in range(3):
            if r != col and A[r][col]:
                f = g4_mul(A[r][col], iv)
                for c in range(3):
                    A[r][c] ^= g4_mul(f, A[col][c])
                for c in range(len(X[0])):
                    X[r][c] ^= g4_mul(f, X[col][c])
        for c in range(3):
            A[col][c] = g4_mul(A[col][c], iv)
        for c in range(len(X[0])):
            X[col][c] = g4_mul(X[col][c], iv)
    return X


def build_seed45():
    global G_A, G_B, G_C
    G_A, G_B, G_C = find_g()
    phi, theta = build_iso()
    w = next(x for x in range(2, 16) if _order15(x))
    w2 = g4_mul(w, w)
    w3 = g4_mul(w2, w)
    w4 = g4_mul(w3, w)
    w8 = g4_mul(w4, w4)
    # evaluation points (index p): 0=inf(a2), 1=y=0(a0), 2=y=1, 3=y=w, 4=y=w^2
    Xp = [[0, 0, 1], [1, 0, 0], [1, 1, 1], [1, w, w2], [1, w2, g4_mul(w2, w2)]]
    # interpolation: c0 = d1 ; c4 = d0 ;
    # [c1,c2,c3] = Vinv @ [d2+c0+c4, d3+c0+c4*w^4, d4+c0+c4*w^8]
    Vm = [[1, 1, 1], [w, w2, w3], [w2, g4_mul(w2, w2), g4_mul(w3, w3)]]
    Vinv = g4_lin_solve(Vm, [[1, 0, 0], [0, 1, 0], [0, 0, 1]])
    INT = [[0] * 5 for _ in range(5)]
    INT[0][1] = 1
    INT[4][0] = 1
    for k in range(3):
        for pi, p in enumerate((2, 3, 4)):
            INT[1 + k][p] ^= Vinv[k][pi]
        INT[1 + k][1] ^= Vinv[k][0]                    # c0 = d1 (via d2 correction)
        INT[1 + k][1] ^= Vinv[k][1]                    # c0 = d1 (via d3 correction)
        INT[1 + k][1] ^= Vinv[k][2]                    # c0 = d1 (via d4 correction)
        INT[1 + k][0] ^= Vinv[k][0]                    # c4*1   via d2
        INT[1 + k][0] ^= g4_mul(Vinv[k][1], w4)        # c4*w^4 via d3
        INT[1 + k][0] ^= g4_mul(Vinv[k][2], w8)        # c4*w^8 via d4
    # reduction: y^k mod g -> coefficients over y^0..y^2
    A, B, C = G_A, G_B, G_C
    rmul = [[1, 0, 0], [0, 1, 0], [0, 0, 1],
            [C, B, A],
            [g4_mul(A, C), g4_mul(A, B) ^ C, g4_mul(A, A) ^ B]]
    # assemble the 45 binary terms
    U = np.zeros((45, 12), dtype=np.uint8)
    V = np.zeros((45, 12), dtype=np.uint8)
    W = np.zeros((45, 12), dtype=np.uint8)
    term = 0
    for p in range(5):
        for s in range(9):
            us, vs, ws = S9[s]
            # composite F_2 form: u_s . (X_p[i] * a_i) for each coefficient i:
            # bit r of the form = <u_s, X_p[i]*2^r> (inner product over the 4 bits)
            for i in range(3):
                for r in range(4):
                    ei = g4_mul(Xp[p][i], 1 << r) if Xp[p][i] else 0
                    if ei and sum(((us >> t) & 1) & ((ei >> t) & 1) for t in range(4)) & 1:
                        U[term][4 * i + r] = 1
                    ei2 = g4_mul(Xp[p][i], 1 << r) if Xp[p][i] else 0
                    if ei2 and sum(((vs >> t) & 1) & ((ei2 >> t) & 1) for t in range(4)) & 1:
                        V[term][4 * i + r] = 1
            for k in range(5):
                ik = INT[k][p]
                if ik == 0:
                    continue
                m4 = g4_mul(ik, ws)        # this term's contribution to c_k
                for l in range(3):
                    sc = g4_mul(m4, rmul[k][l])
                    for t in range(4):
                        if (sc >> t) & 1:
                            W[term][4 * l + t] ^= 1
            term += 1
    # basis transform: kickmix = M @ tower (columns = phi of tower basis)
    M = np.zeros((12, 12), dtype=np.int64)
    for j in range(12):
        img = int(phi[1 << j])
        for t in range(12):
            M[t][j] = (img >> t) & 1

    def gf2_inv(Mx):
        nn = Mx.shape[0]
        A = np.concatenate([Mx.astype(np.int64) % 2, np.eye(nn, dtype=np.int64)], axis=1)
        for c in range(nn):
            piv = next(r for r in range(c, nn) if A[r][c])
            if piv != c:
                A[[c, piv]] = A[[piv, c]]
            for r in range(nn):
                if r != c and A[r][c]:
                    A[r] ^= A[c]
        return A[:, nn:]
    Minv = gf2_inv(M)
    U_k = ((U.astype(np.int64) @ Minv.T) % 2).astype(np.uint8)
    V_k = ((V.astype(np.int64) @ Minv.T) % 2).astype(np.uint8)
    W_k = ((W.astype(np.int64) @ M.T) % 2).astype(np.uint8)
    if os.environ.get('GF12_DEBUG'):
        import json as _j
        dbg = {'INT': INT, 'rmul': rmul, 'S9': S9,
               'Xp': Xp, 'U_tower': U.tolist(), 'V_tower': V.tolist(),
               'W_tower': W.tolist(), 'M': M.tolist(),
               'G': [G_A, G_B, G_C], 'w': w}
        with open('/tmp/opencode/gf12_debug.json', 'w') as f:
            _j.dump(dbg, f)
        print('debug dump written')
    return (U, V, W), (U_k, V_k, W_k)


def _order15(x):
    o, v = 1, x
    while v != 1:
        v = g4_mul(v, x)
        o += 1
        if o > 15:
            return False
    return o == 15


def verify_bitwise(U, V, W):
    n = 12
    N = 1 << n
    a = np.arange(N, dtype=np.uint32)
    b = np.arange(N, dtype=np.uint32)
    outs = np.zeros((12, N, N), dtype=bool)
    for t in range(U.shape[0]):
        ua = np.zeros(N, dtype=bool)
        vb = np.zeros(N, dtype=bool)
        for i in range(n):
            if U[t][i]:
                ua ^= ((a >> i) & 1).astype(bool)
            if V[t][i]:
                vb ^= ((b >> i) & 1).astype(bool)
        outer = ua[:, None] & vb[None, :]
        for l in range(n):
            if W[t][l]:
                outs[l] ^= outer
    # carry-less multiply + reduce mod 4179 (x^12+x^6+x^4+x+1), vectorized
    MK = 4179
    A = np.arange(N, dtype=np.uint32)
    prod = np.zeros((N, N), dtype=np.uint32)
    for i in range(n):
        ai = ((A >> i) & 1).astype(bool)
        sub = np.zeros((N, N), dtype=np.uint32)
        for j in range(n):
            if True:
                bj = ((A >> j) & 1).astype(bool)
                part = np.where(ai[:, None] & bj[None, :], np.uint32((1 << (i + j))), np.uint32(0))
                sub ^= part
        # reduce bits >= 12
        for bit in range(2 * n - 2, 11, -1):
            hot = (sub >> bit) & np.uint32(1)
            sub ^= np.where(hot.astype(bool), np.uint32(MK << (bit - 12)), np.uint32(0))
        prod ^= sub
    for l in range(n):
        want = ((prod >> l) & 1).astype(bool)
        if not np.array_equal(outs[l], want):
            d = int((outs[l] != want).sum())
            print(f'  bit {l}: {d} mismatches')
            return False
    return True


def tower_tensor():
    n = 12
    T = np.zeros((n, n, n), dtype=np.uint8)
    for i in range(n):
        for j in range(n):
            e = t_mul(1 << i, 1 << j)
            for l in range(n):
                if (e >> l) & 1:
                    T[i, j, l] = 1
    return T


def verify_against_tensor(U, V, W, T):
    n = 12
    N = 1 << n
    a = np.arange(N, dtype=np.uint32)
    b = np.arange(N, dtype=np.uint32)
    outs = np.zeros((n, N, N), dtype=bool)
    for t in range(U.shape[0]):
        ua = np.zeros(N, dtype=bool)
        vb = np.zeros(N, dtype=bool)
        for i in range(n):
            if U[t][i]:
                ua ^= ((a >> i) & 1).astype(bool)
            if V[t][i]:
                vb ^= ((b >> i) & 1).astype(bool)
        outer = ua[:, None] & vb[None, :]
        for l in range(n):
            if W[t][l]:
                outs[l] ^= outer
    for l in range(n):
        want = np.zeros((N, N), dtype=bool)
        for i in range(n):
            for j in range(n):
                if T[i, j, l]:
                    want ^= (((a >> i) & 1).astype(bool)[:, None]
                             & ((b >> j) & 1).astype(bool)[None, :])
        if not np.array_equal(outs[l], want):
            d = int((outs[l] != want).sum())
            print(f'  bit {l}: {d} mismatches')
            return False
    return True


if __name__ == '__main__':
    G_A, G_B, G_C = find_g()
    print(f'tower g: y^3 + {G_A} y^2 + {G_B} y + {G_C}')
    (U, V, W), (U_k, V_k, W_k) = build_seed45()
    print('seed rank:', U.shape[0])
    Tt = tower_tensor()
    ok_t = verify_against_tensor(U, V, W, Tt)
    print('TOWER-COORD verification:', 'PASS' if ok_t else 'FAIL')
    Tk = np.load('/home/bandoc/Downloads/opencode/work/scratch_polytof/polytof-main/data/tensors/0035.npy', allow_pickle=False)
    dims = Tk[0].tolist(); trips = Tk[1:].tolist()
    Tk2 = np.zeros(dims, dtype=np.uint8)
    for i, j, l in trips:
        Tk2[i, j, l] = 1
    ok_k = verify_against_tensor(U_k, V_k, W_k, Tk2)
    print('KICKMIX-COORD verification:', 'PASS' if ok_k else 'FAIL')
    if ok_t:
        out = {'m': 12, 'modulus_int': 4179, 'r': int(U.shape[0]),
               'U': [''.join(str(int(x)) for x in row) for row in U],
               'V': [''.join(str(int(x)) for x in row) for row in V],
               'W': [''.join(str(int(x)) for x in row) for row in W]}
        with open('/home/bandoc/Downloads/opencode/work/recon/gf12_seed45_tower.json', 'w') as f:
            json.dump(out, f)
        print('saved -> work/recon/gf12_seed45_tower.json')
