#!/usr/bin/env python3
"""chem_remix.py -- exploit the COPY-REMIX symmetry of the DFTHC factorisation.

THE SYMMETRY
------------
The verifier scores the chemistry task from the factorisation ``w`` (R,B,C),
the one-body coefficients ``W`` (R,C) and the u-vectors recovered from the
LOADER CIRCUITS.  For every rank-r block the verifier builds

    X_rho[c] = sum_b w_rho[b,c] u_b u_b^T          (R,C,N,N)
    s_rho[c] = sum_b w_rho[b,c]                     (copy sum)
    a_rho[c] = sum_b |w_rho[b,c]|                   (copy L1 norm)
    z_rho[c] = W_rho[c] + s_rho[c]
    lambda_h2 = 1/4 sum_(rho c) (a_rho[c] + |z_rho[c]|)^2

and the two-body residual is

    error_2 = || sum_(rho c) X_rho[c] (x) X_rho[c] - tei ||_F .

Now let O be any ORTHOGONAL C x C matrix and mix the copies inside one block:

    w'_rho[b,c] = sum_k O[c,k] w_rho[b,k]
    W'_rho[c]   = sum_k W_rho[k] O[c,k]      (this keeps omega = W' O = W)

Then

    X'_rho[c]  = sum_k O[c,k] X_rho[k]
    sum_c X'_c (x) X'_c = sum_c sum_kl O[c,k]O[c,l] X_k (x) X_l
                        = sum_k X_k (x) X_k          (because O O^T = I)

so **error_2 is EXACTLY invariant**.  Moreover

    h1_prime = h1_thc - (eta/2) S + beta_1 I - sum_(rho c) W'_c X'_c
             = h1_thc - (eta/2) S + beta_1 I - sum_(rho k) omega_k X_k
    with omega = W' O = W

so **h1_prime, error_1 and the eigenvalue sum A = sum |lambda_j| are exactly
invariant** as well.  Finally

    s' = O s,   z' = O (W + s) = O z

so `sum_c s_c^2`, `sum_c z_c^2` and hence **E_gap are invariant**.

THE ONLY THING THAT CHANGES IS lambda_h2

    lambda_h2 = 1/4 sum_(rho c) ( ||w'_rho[.,c]||_1 + |(O z)_c| )^2 ,

because the L1 norms are NOT linear.  The baseline has all w of a copy with
one sign (so a_c = |s_c|); mixing copies breaks that and raises a_c, while a
good O can align the big |z_c| with the small |s_c| and kill the cross term
    sum_c |s_c| |z_c| .

The loader circuits are untouched, so the Toffoli count T does not move: this
is a pure factorisation-quality improvement.

Subcommands
    apply  <tree> <out.npz> <O-spec>     build a remixed factorisation
    scan   <tree> [secs]                 random + local search over O
    verify <tree> <npz>                  official verifier on a remixed npz
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import time

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
PY = str(ROOT / 'work/toolchain/venv/bin/python')
VERIFY = str(ROOT / 'work/toolchain/verifiers/dfthcsos/verify.py')
ENV = {'PYTHONPATH': f'{ROOT}/work/toolchain/kickmix:{ROOT}/work/toolchain/verifiers',
       'PATH': '/usr/bin:/bin:/usr/local/bin'}


# ---------------------------------------------------------------- npz I/O ---
def load(tree: pathlib.Path):
    with np.load(tree / 'submission.npz') as z:
        d = {k: np.array(z[k]) for k in z.files}
    return d


def remix(d: dict, O: np.ndarray) -> dict:
    """Apply the copy-remix O (R,C,C) to a factorisation dict."""
    w = d['W'].astype(np.float64)            # (R,B,C)
    W = d['H2_I'].astype(np.float64)          # (R,C)
    R, B, C = w.shape
    assert O.shape == (R, C, C), O.shape
    out = dict(d)
    out['W'] = np.einsum('rbc,rck->rbk', w, O, optimize=True)
    out['H2_I'] = np.einsum('rc,rck->rk', W, O, optimize=True)
    return out


def lambda_h2(w: np.ndarray, W: np.ndarray) -> tuple[float, np.ndarray, np.ndarray]:
    a = np.abs(w).sum(axis=1)                 # (R,C)
    s = w.sum(axis=1)
    z = W + s
    return 0.25 * float(np.sum((a + np.abs(z)) ** 2)), a, z


def metrics_of(tree: pathlib.Path, d: dict) -> dict:
    """Run the OFFICIAL verifier on the tree with factorisation d."""
    tmp = pathlib.Path('/tmp/opencode/remix_verify')
    tmp.mkdir(parents=True, exist_ok=True)
    npz = tmp / 'submission.npz'
    np.savez(npz, **d)
    r = subprocess.run([PY, VERIFY, str(tree)], capture_output=True, text=True,
                       env=ENV, timeout=3600)
    out = r.stdout
    i = out.find('{')
    if i < 0:
        return {'status': 'FAIL', 'raw': (out[-400:] + r.stderr[-400:])}
    j = json.loads(out[i:])
    if j.get('status') != 'PASS' or 'score' not in j:
        return {'status': 'FAIL', 'raw': str(j)[:400]}
    return j


# --------------------------------------------------------------- search ----
def random_orth(R: int, C: int, rng: np.random.Generator) -> np.ndarray:
    """A random orthogonal matrix per block (Haar, via QR)."""
    O = np.empty((R, C, C))
    for r in range(R):
        A = rng.standard_normal((C, C))
        Q, Rm = np.linalg.qr(A)
        Q = Q * np.sign(np.diag(Rm))
        O[r] = Q
    return O


def obj(O: np.ndarray, w: np.ndarray, W: np.ndarray) -> float:
    """lambda_h2 after the remix (this is the ONLY thing that moves)."""
    wp = np.einsum('rbc,rck->rbk', w, O, optimize=True)
    Wp = np.einsum('rc,rck->rk', W, O, optimize=True)
    a = np.abs(wp).sum(axis=1)
    z = Wp + wp.sum(axis=1)
    return 0.25 * float(np.sum((a + np.abs(z)) ** 2))


def scan(tree: pathlib.Path, secs: float, seed: int = 0) -> dict:
    d = load(tree)
    w = d['W'].astype(np.float64)
    W = d['H2_I'].astype(np.float64)
    R, B, C = w.shape
    rng = np.random.default_rng(seed)

    base = lambda_h2(w, W)[0]
    print(f'baseline lambda_h2 = {base:.6f}   (R={R} B={B} C={C})')
    ident = np.tile(np.eye(C), (R, 1, 1))
    assert abs(obj(ident, w, W) - base) < 1e-9

    best_O = ident.copy()
    best = base
    t0 = time.time()
    n = 0
    # --- phase 1: random Haar restarts -------------------------------
    while time.time() - t0 < secs * 0.35:
        O = random_orth(R, C, rng)
        v = obj(O, w, W)
        n += 1
        if v < best:
            best, best_O = v, O
    print(f'phase 1 random: {n} trials, best lambda_h2 {best:.6f} '
          f'({100 * (best / base - 1):+.3f} %)')

    # --- phase 2: greedy 2-plane rotations around the best -----------
    # a rotation in the plane (i,j) by angle t:
    #   O' = O G,  G = I + (cos t - 1)(e_i e_i^T + e_j e_j^T)
    #          + sin t (e_j e_i^T - e_i e_j^T)
    # keeps O orthogonal.  Try all (i,j) pairs and a grid of angles.
    grid = np.linspace(-np.pi, np.pi, 33)
    improved = True
    rounds = 0
    while improved and time.time() - t0 < secs * 0.85:
        improved = False
        rounds += 1
        for r in range(R):
            for i in range(C):
                for j in range(i + 1, C):
                    cur = obj(best_O, w, W)
                    G = np.eye(C)
                    G[i, i] = G[j, j] = np.cos(grid[0]) - 1.0
                    bv, bt = cur, grid[0]
                    for t in grid:
                        G[i, i] = G[j, j] = np.cos(t) - 1.0
                        G[j, i] = np.sin(t)
                        G[i, j] = -np.sin(t)
                        O2 = best_O.copy()
                        O2[r] = best_O[r] @ G
                        v = obj(O2, w, W)
                        if v < bv:
                            bv, bt = v, t
                    if bt != grid[0]:
                        G[i, i] = G[j, j] = np.cos(bt) - 1.0
                        G[j, i] = np.sin(bt)
                        G[i, j] = -np.sin(bt)
                        best_O[r] = best_O[r] @ G
                        best = bv
                        improved = True
        print(f'phase 2 round {rounds}: lambda_h2 {best:.6f} '
              f'({100 * (best / base - 1):+.3f} %)  '
              f'[{time.time() - t0:.0f}s]')

    print(f'\nBEST lambda_h2 {best:.6f}  (base {base:.6f}, '
          f'{100 * (best / base - 1):+.3f} %)')
    out = pathlib.Path('/tmp/opencode/remix_best_O.npy')
    np.save(out, best_O)
    print('wrote', out)
    return {'base': base, 'best': best, 'O': best_O}


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    cmd = sys.argv[1]
    if cmd == 'apply':
        tree = pathlib.Path(sys.argv[2])
        out = pathlib.Path(sys.argv[3])
        O = np.load(sys.argv[4])
        d = load(tree)
        d2 = remix(d, O)
        np.savez(out, **d2)
        lh, _, _ = lambda_h2(d2['W'].astype(np.float64), d2['H2_I'].astype(np.float64))
        print(f'wrote {out}  lambda_h2 = {lh:.6f}')
        return 0
    if cmd == 'scan':
        tree = pathlib.Path(sys.argv[2])
        secs = float(sys.argv[3]) if len(sys.argv) > 3 else 300.0
        scan(tree, secs, int(sys.argv[4]) if len(sys.argv) > 4 else 0)
        return 0
    if cmd == 'verify':
        tree = pathlib.Path(sys.argv[2])
        npz = pathlib.Path(sys.argv[3])
        d = dict(np.load(npz))
        j = metrics_of(tree, d)
        if j.get('status') == 'FAIL':
            print('FAIL', j.get('raw'))
            return 1
        m = j['metrics']
        print(json.dumps({k: m[k] for k in
                          ('error_1', 'error_2', 'E_gap', 'Lambda', 'lambda_eff')},
                         indent=1))
        print('score', j['score'], ' toffoli', j['resources']['toffoli'])
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
