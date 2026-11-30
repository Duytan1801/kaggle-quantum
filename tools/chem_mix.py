#!/usr/bin/env python3
"""chem_mix.py -- H51: the COPY-REMIX lane for the chemistry factorisation.

WHAT THE SYMMETRY IS
--------------------
The verifier scores the chemistry task from the factorisation ``w`` (R,B,C),
the one-body coefficient ``W`` (R,C) and the u-vectors recovered from the
LOADER CIRCUITS.  For every rank-r block it builds

    X_rho[c] = sum_b w_rho[b,c] u_b u_b^T          (R,C,N,N)
    s_rho[c] = sum_b w_rho[b,c]
    L_rho[c] = sum_b |w_rho[b,c]|
    z_rho[c] = W_rho[c] + s_rho[c]
    lambda_h2 = 1/4 sum_(rho c) (L_rho[c] + |z_rho[c]|)^2
    h1_prime = H1_THC - (eta/2) S + beta_1 I - sum_(rho c) W_rho[c] X_rho[c]
    error_2  = || sum_(rho c) X_rho[c] (x) X_rho[c] - tei ||_F

Let O be any ORTHOGONAL C x C matrix and mix the copies inside one block:

    w'_rho[b,c] = sum_k O[c,k] w_rho[b,k]
    W'_rho      = O W_rho                      (row-vector convention)

Then, with omega := W' O = W,

    X'_rho[c]    = sum_k O[c,k] X_rho[k]
    sum_c X'_c (x) X'_c = sum_c sum_kl O[c,k]O[c,l] X_k (x) X_l
                        = sum_k X_k (x) X_k                (O O^T = I)
    sum_c W'_c X'_c    = sum_k omega_k X_k
    s' = O s,   z' = W' + s' = O (W + s) = O z

CONSEQUENCES (all proved, all confirmed by the official verifier):

  * error_2  -- EXACTLY invariant (the two-body operator is unchanged).
  * h1_prime -- EXACTLY invariant, so error_1 and A = sum |lambda_j| are
    EXACTLY invariant.
  * E_gap    -- EXACTLY invariant (sum z^2 and sum s^2 are norms, and
    O is orthogonal).
  * lambda_h2 -- the ONLY thing that moves, because L_c is an L1 norm and
    |z_c| is paired with it coordinate by coordinate.
  * the loader circuits are untouched, so the Toffoli count T does not move.

So with omega = W held fixed, ANY reduction of lambda_h2 is a GUARANTEED,
RISK-FREE score improvement:  lambda_eff = sqrt(E_gap (2 Lambda - E_gap))
with E_gap fixed and Lambda = A + lambda_h2.

The baseline has all w of a copy with ONE sign, so L_c = |s_c| and the copy
mixing is "free" in the L1 sense only for permutations.  A rotation between
two nearly-proportional copies makes L'_i = |cos t a_i - sin t a_j| small
(the cancellation) while L'_j grows without penalty -- and the |z| can then
be anti-correlated with L, which is what the objective wants.

Modes
-----
  search <tree> [sweeps] [seed]   optimise O per block (omega = W fixed)
  apply  <tree> <out.npz> <O.npy> write the remixed factorisation
  verify <tree> <npz>            official verifier on a candidate npz
  joint  <tree> <out.npz>        re-optimise omega after the remix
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
ERROR_1_MAX = 0.02
E_GAP_FLOOR = 3.914898


# ------------------------------------------------------------------ model ---
class MixModel:
    """Fixed part of the chemistry metric (u vectors, X, h1_thc, ...)."""

    def __init__(self, tree: pathlib.Path):
        self.tree = pathlib.Path(tree)
        sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
        sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers/dfthcsos'))
        sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
        import dfthcsos.verify as V
        from dfthcsos.scoreinfra import dfthc_math as DM
        from dfthcsos.scoreinfra import circuits as C
        self.V, self.DM = V, DM

        self.inp = V.load_inputs(self.tree / 'submission.npz')
        with np.load(self.tree / 'submission.npz') as z:
            self.words = np.asarray(z['angle_words'])
            self.edges = np.asarray(z['tree_edges'])
        brot = int(C.register_layout(V.load_circuits(self.tree, format='auto')).brot)
        self.brot = brot

        self.w = np.asarray(self.inp.w, dtype=np.float64)     # (R,B,C)
        self.W = np.asarray(self.inp.W, dtype=np.float64)     # (R,C) native
        self.S = np.asarray(self.inp.S, dtype=np.float64)
        self.beta_1 = float(self.inp.beta_1)
        self.ref = self.inp.ref
        self.energy_upper = float(self.inp.energy_upper)
        self.R, self.B, self.C = self.w.shape

        u_all = DM.reconstruct_u_vectors(self.words / (1 << (brot - 1)), self.edges)
        one_body, u_b_rho = DM.split_u_vectors(
            u_all / np.linalg.norm(u_all, axis=1, keepdims=True), self.w)
        self.one_body = one_body
        self.X = DM.reconstruct_x(u_b_rho, self.w)
        self.X = np.tril(self.X) + np.swapaxes(np.tril(self.X, k=-1), -1, -2)
        self.s = self.w.sum(axis=1)                            # (R,C)
        self.L = np.abs(self.w).sum(axis=1)                    # (R,C)
        self.z = self.W + self.s                               # (R,C)
        self.h1_thc = (np.asarray(self.ref['oei'])
                       - 0.5 * np.einsum('prrq->pq', np.asarray(self.ref['tei'])))
        # error_2 is invariant under the remix -> compute once
        h2 = DM.reconstruct_h2(self.X)
        h2 -= np.asarray(self.ref['tei'])
        d = np.arange(self.h1_thc.shape[0])
        h2[:, :, d, d] -= 0.5 * self.S[:, :, None]
        h2[d, d, :, :] -= 0.5 * self.S[None, :, :]
        self.error_2 = float(np.linalg.norm(h2.ravel()))

    # ---- the metrics that depend on omega (= the native one-body W) -----
    def omega_metrics(self, om: np.ndarray) -> dict:
        """error_1, A, E_gap for a given omega (the ORIGINAL X is used)."""
        DM = self.DM
        h1p = DM.build_h1_prime(self.h1_thc, self.S, self.beta_1,
                                self.ref['electrons'], om, self.X)
        ev = np.linalg.eigvalsh(h1p)
        lam_h1 = float(np.sum(np.abs(ev)))
        err1 = DM.h1_thc_reconstruction_error(
            self.one_body, self.h1_thc, self.S, self.beta_1,
            self.ref['electrons'], om, self.X)
        e_sos = float(self.ref['ecore'] - self.ref['electrons'] * self.beta_1
                      - (lam_h1 - float(np.sum(ev)))
                      - 0.5 * float(np.sum(om ** 2)))
        gap = float(self.energy_upper - e_sos)
        return dict(error_1=err1, lambda_h1=lam_h1, E_gap=gap)

    # ---- the remix ------------------------------------------------------
    def remix(self, O: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Return (w', W', L') for the copy-remix O (R,C,C)."""
        wp = np.einsum('rbc,rck->rbk', self.w, O, optimize=True)
        Wp = np.einsum('rc,rck->rk', self.W, O, optimize=True)
        Lp = np.abs(wp).sum(axis=1)
        return wp, Wp, Lp

    def lam_h2(self, zp: np.ndarray, Lp: np.ndarray) -> float:
        return 0.25 * float(np.sum((np.abs(zp) + Lp) ** 2))

    def full(self, O: np.ndarray, om: np.ndarray | None = None) -> dict:
        """All metrics for the remix O and the native one-body omega."""
        if om is None:
            om = self.W
        wp, Wp, Lp = self.remix(O)
        zp = Wp + wp.sum(axis=1)
        lh2 = self.lam_h2(zp, Lp)
        m = self.omega_metrics(om)
        # E_gap for the remixed coefficients: the h1_prime part uses omega
        # (the ORIGINAL X), while the z/s terms use the remixed z' and s'.
        #   E_gap = K' + A + 0.5 sum z'^2 - 0.5 sum s'^2
        # K' is a constant of the system; calibrate it from the baseline.
        sp = wp.sum(axis=1)
        m['lambda_h2'] = lh2
        m['Lambda'] = m['lambda_h1'] + lh2
        m['gap_shift'] = (0.5 * float(np.sum(zp ** 2))
                          - 0.5 * float(np.sum(sp ** 2)))
        m['error_2'] = self.error_2
        return m

    def gap_and_eff(self, O: np.ndarray, om: np.ndarray, Kprime: float) -> dict:
        wp, Wp, Lp = self.remix(O)
        zp = Wp + wp.sum(axis=1)
        m = self.omega_metrics(om)
        lh2 = self.lam_h2(zp, Lp)
        gap = Kprime + m['lambda_h1'] + 0.5 * float(np.sum(zp ** 2)) \
            - 0.5 * float(np.sum(wp.sum(axis=1) ** 2))
        Lam = m['lambda_h1'] + lh2
        le = float(np.sqrt(gap * (2 * Lam - gap))) if 0 < gap <= 2 * Lam else float('nan')
        m.update(lambda_h2=lh2, Lambda=Lam, E_gap=gap, lambda_eff=le,
                 error_2=self.error_2,
                 ok=bool(m['error_1'] <= ERROR_1_MAX and self.error_2 <= ERROR_1_MAX
                         and gap > E_GAP_FLOOR and np.isfinite(le)))
        return m


# --------------------------------------------------------------- search ----
def search(md: MixModel, sweeps: int = 30, seed: int = 0,
           verbose: bool = True) -> np.ndarray:
    """Coordinate descent over 2-plane rotations, per block, omega = W fixed."""
    R, C = md.R, md.C
    O = np.tile(np.eye(C), (R, 1, 1))
    grid = np.linspace(-np.pi, np.pi, 65)

    def block_obj(r: int, Oo: np.ndarray) -> float:
        wp = np.einsum('bc,ck->bk', md.w[r], Oo, optimize=True)
        Wp = Oo @ md.W[r]
        zp = Wp + wp.sum(axis=0)
        Lp = np.abs(wp).sum(axis=0)
        return float(np.sum((np.abs(zp) + Lp) ** 2))

    def total(Oo: np.ndarray) -> float:
        return sum(block_obj(r, Oo[r]) for r in range(R))

    base = total(O)
    if verbose:
        print(f'baseline lambda_h2 = {0.25 * base:.6f}')
    t0 = time.time()
    for sweep in range(sweeps):
        improved = False
        for r in range(R):
            wr = md.w[r]                     # (B,C)
            Or = O[r]
            for i in range(C):
                for j in range(i + 1, C):
                    wi = wr[:, i]
                    wj = wr[:, j]
                    # candidate angles: all pairs (i,j) and (j,i) are covered
                    # by the sign of t because the plane rotation direction
                    # matters (wi, wj are not interchangeable).
                    ct = np.cos(grid)
                    st = np.sin(grid)
                    Li = np.abs(ct[:, None] * wi[None, :] - st[:, None] * wj[None, :]).sum(1)
                    Lj = np.abs(st[:, None] * wi[None, :] + ct[:, None] * wj[None, :]).sum(1)
                    zi = md.z[r, i]
                    zj = md.z[r, j]
                    zi_t = ct * zi - st * zj
                    zj_t = st * zi + ct * zj
                    f = (np.abs(zi_t) + Li) ** 2 + (np.abs(zj_t) + Lj) ** 2
                    k = int(np.argmin(f))
                    if f[k] < (abs(zi) + md.L[r, i]) ** 2 + (abs(zj) + md.L[r, j]) ** 2 - 1e-12:
                        t = grid[k]
                        G = np.eye(C)
                        G[i, i] = G[j, j] = np.cos(t)
                        G[i, j] = -np.sin(t)
                        G[j, i] = np.sin(t)
                        Or = Or @ G
                        O[r] = Or
                        improved = True
        cur = total(O)
        if verbose:
            print(f'  sweep {sweep:2d}: lambda_h2 = {0.25 * cur:.6f} '
                  f'({100 * (cur / base - 1):+.3f} %)  [{time.time() - t0:.0f}s]')
        if not improved:
            break
    return O


# ------------------------------------------------------------------- I/O ---
def load(tree: pathlib.Path) -> dict:
    with np.load(tree / 'submission.npz') as z:
        return {k: np.array(z[k]) for k in z.files}


def build_npz(md: MixModel, d: dict, O: np.ndarray, om: np.ndarray) -> dict:
    """Assemble the submitted npz for the remix O and the native omega."""
    wp = np.einsum('rbc,rck->rbk', md.w, O, optimize=True)
    Wp = np.einsum('rk,rck->rc', om, O, optimize=True)     # W' = O omega
    out = dict(d)
    out['W'] = wp
    out['H2_I'] = Wp + wp.sum(axis=1)                      # w_B = W' + sum_b w'
    return out


def official(tree: pathlib.Path, d: dict) -> dict:
    tmp = pathlib.Path('/tmp/opencode/mix_verify')
    tmp.mkdir(parents=True, exist_ok=True)
    np.savez(tmp / 'submission.npz', **d)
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


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    cmd = sys.argv[1]
    if cmd == 'search':
        tree = pathlib.Path(sys.argv[2])
        sweeps = int(sys.argv[3]) if len(sys.argv) > 3 else 30
        md = MixModel(tree)
        O = search(md, sweeps)
        np.save('/tmp/opencode/mix_O.npy', O)
        print('wrote /tmp/opencode/mix_O.npy')
        return 0
    if cmd == 'apply':
        tree = pathlib.Path(sys.argv[2])
        out = pathlib.Path(sys.argv[3])
        O = np.load(sys.argv[4])
        md = MixModel(tree)
        d = load(tree)
        d2 = build_npz(md, d, O, md.W)
        np.savez(out, **d2)
        wp = np.einsum('rbc,rck->rbk', md.w, O, optimize=True)
        Lp = np.abs(wp).sum(axis=1)
        zp = np.einsum('rc,rck->rk', md.W, O, optimize=True) + wp.sum(axis=1)
        print(f'wrote {out}  lambda_h2 = {md.lam_h2(zp, Lp):.6f}')
        return 0
    if cmd == 'verify':
        tree = pathlib.Path(sys.argv[2])
        npz = pathlib.Path(sys.argv[3])
        j = official(tree, dict(np.load(npz)))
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
