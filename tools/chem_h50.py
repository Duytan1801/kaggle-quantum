#!/usr/bin/env python3
"""chem_h50.py -- the lambda_eff / Lambda lever (H50).

THE STRUCTURE (derived from the official verifier)
--------------------------------------------------
    X^(rho c)     = sum_b w_b^(rho c) u_b^(rho) u_b^(rho)^T      (fixed if w is fixed)
    h1_prime      = H1_THC - (eta/2) S + beta_1 I - sum_(rho c) W^(rho c) X^(rho c)
    error_1       = || rebuilt one-body rows - H1_THC ||_F          (<= 0.02)
    error_2       = || sum X (x) X - (S (x) I + I (x) S)/2 - tei ||_F (<= 0.02; depends on w ONLY)
    lambda_h2     = 0.25 sum_(rho c) ( |w_B| + sum_b |w_b| )^2,  w_B = W + sum_b w_b
    E_SOS         = ecore - eta beta_1 - (sum|lam_j| - sum lam_j) - 0.5 sum W^2
    E_gap         = E_upper - E_SOS                              (> 3.914898 strict floor)
    Lambda        = sum|lam_j| + lambda_h2
    lambda_eff    = sqrt(E_gap * (2 Lambda - E_gap))

KEY IDENTITY: the u_b^(rho) are UNIT vectors, so

    tr(X^(rho c)) = sum_b w_b^(rho c) u_b^T u_b = s_c := sum_b w_b^(rho c).

With z_c := W_c + s_c (= w_B^(rho c)) this gives

    lambda_h2 = 0.25 sum_c ( |z_c| + L_c )^2                (L_c = sum_b |w_b|, fixed)
    E_gap     = K' + sum|lam_j| + 0.5 sum_c ( z_c^2 - s_c^2 )
    h1_prime  = H1_THC - (eta/2) S + beta_1 I - sum_c (z_c - s_c) X_c

so the ENTIRE objective and the E_gap constraint depend on the ONE-BODY
coefficients only through the 414 numbers z_c.  error_2 does not depend on
them at all.

=> The 15 loader .kmb files do NOT have to change: the word table
   (angle_words / tree_edges / U) is untouched, only the factorisation
   coefficients W ("H2_I" in the npz) and w change.

Modes
-----
  probe  <tree>              diagnose the baseline and the trade-off curves
  opt    <tree> <out.npz>    maximise lambda_eff over z subject to the official
                             constraints (SLSQP), then write the new npz
"""
from __future__ import annotations

import pathlib
import time
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers/dfthcsos'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

import dfthcsos.verify as V                              # noqa: E402
from dfthcsos.scoreinfra import dfthc_math as DM         # noqa: E402

ERROR_1_MAX = 0.02
ERROR_2_MAX = 0.02
E_GAP_FLOOR = 3.914898


def detect_brot(tree: pathlib.Path) -> int:
    """The word-register width of the loader family (the verifier's `layout.brot`).

    NOTE: the word table is quantised to 2**brot values but the Givens angle is
    word / 2**(brot-1)  -- with brot=7 the words run 0..127 and the angle is
    word/64, NOT word/128.  Getting this wrong silently produces a wrong
    lambda_h1 (578 instead of 12.9) and a wrong error_1.
    """
    from dfthcsos.scoreinfra import circuits as C
    family = V.load_circuits(tree, format='auto')
    return int(C.register_layout(family).brot)


class Model:
    """Everything that is fixed when we only move the one-body coefficients."""

    def __init__(self, tree: pathlib.Path, brot: int | None = None,
                 words: np.ndarray | None = None):
        self.tree = pathlib.Path(tree)
        self.inp = V.load_inputs(self.tree / 'submission.npz')
        with np.load(self.tree / 'submission.npz') as z:
            self.words = (np.asarray(z['angle_words']) if words is None
                          else np.asarray(words))
            self.edges = np.asarray(z['tree_edges'])
        if brot is None:
            brot = detect_brot(self.tree)
        self.brot = brot
        self.w = np.asarray(self.inp.w, dtype=np.float64)          # (R,B,C)
        self.W0 = np.asarray(self.inp.W, dtype=np.float64)         # (R,C)
        self.S = np.asarray(self.inp.S, dtype=np.float64)
        self.beta_1 = float(self.inp.beta_1)
        self.ref = self.inp.ref
        self.energy_upper = float(self.inp.energy_upper)

        u_all = DM.reconstruct_u_vectors(self.words / (1 << (brot - 1)), self.edges)
        one_body, u_b_rho = DM.split_u_vectors(
            u_all / np.linalg.norm(u_all, axis=1, keepdims=True), self.w)
        self.one_body = one_body
        self.X = DM.reconstruct_x(u_b_rho, self.w)
        self.X = np.tril(self.X) + np.swapaxes(np.tril(self.X, k=-1), -1, -2)
        self.s = self.w.sum(axis=1)                               # (R,C)
        self.L = np.abs(self.w).sum(axis=1)                       # (R,C)
        self.h1_thc = (np.asarray(self.ref['oei'])
                       - 0.5 * np.einsum('prrq->pq', np.asarray(self.ref['tei'])))
        # error_2 is independent of the one-body coefficients -> compute once
        h2 = DM.reconstruct_h2(self.X)
        h2 -= np.asarray(self.ref['tei'])
        d = np.arange(self.h1_thc.shape[0])
        h2[:, :, d, d] -= 0.5 * self.S[:, :, None]
        h2[d, d, :, :] -= 0.5 * self.S[None, :, :]
        self.error_2 = float(np.linalg.norm(h2.ravel()))

    # ---- the one-body coefficients as a free variable ---------------------
    def W_from_z(self, z):
        return z - self.s

    def z_from_W(self, W):
        return W + self.s

    def metrics(self, z, want_eig=False):
        W = self.W_from_z(z)
        h1_prime = DM.build_h1_prime(self.h1_thc, self.S, self.beta_1,
                                     self.ref['electrons'], W, self.X)
        ev = np.linalg.eigvalsh(h1_prime)
        lam_h1 = float(np.sum(np.abs(ev)))
        err1 = DM.h1_thc_reconstruction_error(self.one_body, self.h1_thc, self.S,
                                               self.beta_1, self.ref['electrons'],
                                               W, self.X)
        lam_h2 = float(0.25 * np.sum((np.abs(z) + self.L) ** 2))
        Lam = lam_h1 + lam_h2
        e_sos = float(self.ref['ecore'] - self.ref['electrons'] * self.beta_1
                      - (lam_h1 - float(np.sum(ev)))
                      - 0.5 * float(np.sum(W ** 2)))
        gap = float(self.energy_upper - e_sos)
        if 0.0 < gap <= 2.0 * Lam:
            lam_eff = float(np.sqrt(gap * (2.0 * Lam - gap)))
        else:
            lam_eff = float('nan')
        out = dict(error_1=err1, error_2=self.error_2, lambda_h1=lam_h1,
                   lambda_h2=lam_h2, Lambda=Lam, E_SOS=e_sos, E_gap=gap,
                   lambda_eff=lam_eff,
                   ok=bool(err1 <= ERROR_1_MAX and self.error_2 <= ERROR_2_MAX
                           and gap > E_GAP_FLOOR and gap <= 2.0 * Lam
                           and np.isfinite(lam_eff)))
        if want_eig:
            out['eig'] = ev
        return out

    def summary(self, tag, m):
        print(f'  {tag:28s} err1 {m["error_1"]:.9f}  gap {m["E_gap"]:.9f}  '
              f'Lam {m["Lambda"]:10.4f}  lh2 {m["lambda_h2"]:10.4f}  '
              f'lambda_eff {m["lambda_eff"]:9.5f}  '
              f'{"OK" if m["ok"] else "REJECT"}')


def probe(tree: pathlib.Path) -> int:
    md = Model(tree)
    z0 = md.z_from_W(md.W0)
    print(f'tree            : {tree}')
    print(f'shapes          : w {md.w.shape}  W {md.W0.shape}  N {md.h1_thc.shape[0]}')
    print(f'|z_c| profile   : mean {np.abs(z0).mean():.6f} max {np.abs(z0).max():.6f}')
    print(f'L_c profile     : mean {md.L.mean():.6f} max {md.L.max():.6f}')
    print(f's_c profile     : mean {np.abs(md.s).mean():.6f} max {np.abs(md.s).max():.6f}')
    print(f'0.25 sum z^2    : {0.25 * float(np.sum(z0 ** 2)):.4f}   '
          f'0.25 sum L^2 : {0.25 * float(np.sum(md.L ** 2)):.4f}')
    base = md.metrics(z0)
    print('\nbaseline:')
    md.summary('baseline', base)
    print(f'  (official verifier says lambda_eff 46.910872870910524, '
          f'err1 0.01999999995976672, gap 3.914898000017274)')

    print('\n--- trade-off curve: z -> t z (w fixed) ---')
    for t in (0.0, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99, 1.0, 1.05, 1.25, 1.5, 2.0):
        md.summary(f't = {t:4.2f}', md.metrics(z0 * t))

    print('\n--- trade-off curve: z -> 0 for the k largest |z| blocks ---')
    flat = np.abs(z0).ravel()
    order = np.argsort(flat)[::-1]
    for k in (1, 5, 20, 100, 414):
        z = z0.copy().ravel()
        z[order[:k]] = 0.0
        md.summary(f'zero top {k:3d}', md.metrics(z.reshape(z0.shape)))

    print('\n--- local sensitivity: d(err1), d(gap), d(lambda_eff) / d z_c ---')
    rng = np.random.default_rng(0)
    idx = rng.choice(z0.size, 6, replace=False)
    eps = 1e-3
    for i in idx:
        zp = z0.copy().ravel()
        zm = z0.copy().ravel()
        zp[i] += eps
        zm[i] -= eps
        mp = md.metrics(zp.reshape(z0.shape))
        mm = md.metrics(zm.reshape(z0.shape))
        d1 = (mp['error_1'] - mm['error_1']) / (2 * eps)
        dg = (mp['E_gap'] - mm['E_gap']) / (2 * eps)
        dl = (mp['lambda_eff'] - mm['lambda_eff']) / (2 * eps)
        print(f'  z[{i // z0.shape[1]},{i % z0.shape[1]}] = {z0.ravel()[i]: .5f} : '
              f'd_err1 {d1:+.5f}  d_gap {dg:+.5f}  d_lam_eff {dl:+.6f}')
    return 0


def opt(tree: pathlib.Path, out: pathlib.Path, rest: list[str]) -> int:
    """Maximise lambda_eff over the 414 one-body coefficients z_c.

    The baseline sits EXACTLY on two active constraints (error_1 = 0.02 - 4e-11,
    E_gap = floor + 1.7e-11), so a plain SLSQP start is (marginally) infeasible
    and SLSQP immediately destroys the solution.  A squared-hinge penalty with
    L-BFGS-B keeps the start feasible and converges to the constrained optimum.
    """
    from scipy.optimize import minimize

    md = Model(tree)
    z0 = md.z_from_W(md.W0)
    base = md.metrics(z0)
    print('baseline lambda_eff', base['lambda_eff'], 'err1', base['error_1'],
          'gap', base['E_gap'], 'Lam', base['Lambda'])

    m1 = float(rest[0]) if rest else 1e-9        # error_1 safety margin
    mg = float(rest[1]) if len(rest) > 1 else 1e-9  # E_gap safety margin
    iters = int(rest[2]) if len(rest) > 2 else 80
    M = float(rest[3]) if len(rest) > 3 else 1e7
    lim1 = ERROR_1_MAX - m1
    limg = E_GAP_FLOOR + mg
    nev = [0]

    def obj(zv):
        nev[0] += 1
        m = md.metrics(zv.reshape(z0.shape))
        v = m['lambda_eff']
        if not np.isfinite(v):
            return 1e9
        p1 = max(0.0, m['error_1'] - lim1)
        pg = max(0.0, limg - m['E_gap'])
        # MINIMISE lambda_eff: the chemistry score is REF/(lambda_eff*T*Q),
        # so a SMALLER lambda_eff is BETTER.
        return v + M * (p1 * p1 + pg * pg)

    t0 = time.time()
    res = minimize(obj, z0.ravel(), method='L-BFGS-B',
                   options={'maxiter': iters, 'maxfun': iters * 600,
                            'ftol': 1e-16, 'gtol': 1e-12, 'maxcor': 40})
    z = res.x.reshape(z0.shape)
    m = md.metrics(z)
    print(f'\nL-BFGS-B took {time.time() - t0:.1f}s, nfev {res.nfev} '
          f'({nev[0]} model evals)')
    print('result:', res.message)
    md.summary('optimised', m)
    print(f'  d_lambda_eff {m["lambda_eff"] - base["lambda_eff"]:+.6f}  '
          f'(+{(m["lambda_eff"] / base["lambda_eff"] - 1) * 100:.3f} %)')
    if not m['ok']:
        print('  *** still infeasible -- not writing an npz ***')
        return 1
    d = dict(np.load(tree / 'submission.npz'))
    d['H2_I'] = md.W_from_z(z)
    np.savez(out, **d)
    print('wrote', out)
    return 0


def surface(tree: pathlib.Path, out: pathlib.Path, rest: list[str]) -> int:
    """Projected gradient ON the error_1 constraint surface.

    The baseline sits exactly on error_1 = 0.02 and E_gap = floor, and the
    radial direction is brutally stiff (d(err1)/dt = 9.4 per unit t).  The
    tangential freedom is what matters: at the baseline the coordinate
    gradients of (lambda_eff, error_1) differ by orders of magnitude, so a
    TANGENTIAL step buys lambda_eff almost for free.

    Method (one iteration):
      1. g_lam = grad(lambda_eff), g_1 = grad(error_1), g_G = grad(E_gap)
      2. d = g_lam - (g_lam . g_1 / |g_1|^2) g_1        (tangential part)
      3. move z += alpha*d, then RESTORE error_1 = lim1 by a 1-D line search
         along -g_1 (bisection), keeping E_gap above the floor
      4. accept only if lambda_eff improved; otherwise shrink alpha and retry
    """
    md = Model(tree)
    z0 = md.z_from_W(md.W0)
    base = md.metrics(z0)
    lim1 = ERROR_1_MAX - (float(rest[0]) if rest else 1e-9)
    limg = E_GAP_FLOOR + (float(rest[1]) if len(rest) > 1 else 1e-9)
    n_iter = int(rest[2]) if len(rest) > 2 else 60
    print(f'baseline lambda_eff {base["lambda_eff"]:.6f} err1 {base["error_1"]:.12f} '
          f'gap {base["E_gap"]:.9f}')

    def grad(fn, z, eps=1e-4):
        g = np.zeros(z.size)
        f0 = fn(z)
        for i in range(z.size):
            zp = z.copy()
            zp[i] += eps
            g[i] = (fn(zp) - f0) / eps
        return g

    def lam(zv):
        v = md.metrics(zv.reshape(z0.shape))['lambda_eff']
        return v if np.isfinite(v) else 1e9

    def err1(zv):
        return md.metrics(zv.reshape(z0.shape))['error_1']

    def gap(zv):
        return md.metrics(zv.reshape(z0.shape))['E_gap']

    z = z0.ravel().copy()
    best = base
    alpha = float(rest[3]) if len(rest) > 3 else 0.05
    t0 = time.time()

    def restore(zt, g1, gG):
        """Project a point back onto {error_1 <= lim1, E_gap >= limg}.

        The constraint surface is extremely stiff (a 1 % radial move of z
        breaks error_1 by 5.7x), so a plain rejection line search can never
        step.  Newton projection along the two constraint gradients keeps
        every iterate feasible.
        """
        for _ in range(6):
            m = md.metrics(zt.reshape(z0.shape))
            v1 = m['error_1'] - lim1
            vG = limg - m['E_gap']
            if v1 <= 0 and vG <= 0:
                return zt, m
            if v1 > 0:
                zt = zt - (v1 / (float(g1 @ g1) + 1e-300)) * g1
            if vG > 0:
                zt = zt + (vG / (float(gG @ gG) + 1e-300)) * gG
        return zt, md.metrics(zt.reshape(z0.shape))

    for it in range(n_iter):
        gl = grad(lam, z)
        g1 = grad(err1, z)
        gG = grad(gap, z)
        # tangent space of BOTH active constraints (error_1 = 0.02 AND
        # E_gap = floor are both saturated at the baseline)
        g1n = g1 / (np.linalg.norm(g1) + 1e-300)
        d = gl - float(gl @ g1n) * g1n
        gGn = gG / (np.linalg.norm(gG) + 1e-300)
        d = d - float(d @ gGn) * gGn
        nd = float(np.linalg.norm(d))
        if nd < 1e-14:
            print('no tangential direction; stop')
            break
        d /= nd
        # move, then project back onto the constraint surface
        zt, mt = restore(z + alpha * d, g1, gG)
        if not (mt['ok'] and mt['lambda_eff'] < best['lambda_eff']):
            # try smaller steps before giving up
            for _ in range(10):
                alpha *= 0.5
                zt, mt = restore(z + alpha * d, g1, gG)
                if mt['ok'] and mt['lambda_eff'] < best['lambda_eff']:
                    break
        if not (mt['ok'] and mt['lambda_eff'] < best['lambda_eff']):
            print(f'iter {it}: no feasible improvement (alpha -> {alpha}); stop')
            break
        z = zt
        best = mt
        print(f'iter {it}: alpha {alpha:.4g}  lambda_eff {best["lambda_eff"]:.6f}  '
              f'err1 {best["error_1"]:.12f}  gap {best["E_gap"]:.9f}  '
              f'Lam {best["Lambda"]:.4f}  '
              f'({(best["lambda_eff"] / base["lambda_eff"] - 1) * 100:+.3f} %)')
        alpha *= 1.6
    print(f'\nsurface search took {time.time() - t0:.1f}s')
    md.summary('best', best)
    print(f'  d_lambda_eff {best["lambda_eff"] - base["lambda_eff"]:+.6f}  '
          f'({(best["lambda_eff"] / base["lambda_eff"] - 1) * 100:+.3f} %)')
    if not best['ok']:
        print('  *** infeasible -- not writing an npz ***')
        return 1
    d = dict(np.load(tree / 'submission.npz'))
    d['H2_I'] = md.W_from_z(z.reshape(z0.shape)).astype(d['H2_I'].dtype)
    np.savez(out, **d)
    print('wrote', out)
    return 0


def minerr(tree: pathlib.Path, rest: list[str]) -> int:
    """Is the baseline the GLOBAL least-squares optimum of error_1 over z?

    If min_z error_1(z) == 0.02 - 4e-11 (the baseline), then the feasible set
    {error_1 <= 0.02} is EMPTY (up to the 4e-11 slack) and the whole z-lane
    is dead: no perturbation of the 414 one-body coefficients can be feasible,
    let alone better.
    """
    from scipy.optimize import minimize

    md = Model(tree)
    z0 = md.z_from_W(md.W0)
    base = md.metrics(z0)
    print('baseline error_1', base['error_1'], ' gap', base['E_gap'],
          ' lambda_eff', base['lambda_eff'])
    nev = [0]

    def f(zv):
        nev[0] += 1
        return md.metrics(zv.reshape(z0.shape))['error_1']

    t0 = time.time()
    res = minimize(f, z0.ravel(), method='L-BFGS-B',
                   options={'maxiter': int(rest[0]) if rest else 200,
                            'maxfun': int(rest[1]) if len(rest) > 1 else 200000,
                            'ftol': 1e-18, 'gtol': 1e-14, 'maxcor': 60})
    m = md.metrics(res.x.reshape(z0.shape))
    print(f'\nL-BFGS-B {time.time() - t0:.1f}s nfev {res.nfev} ({nev[0]} evals)')
    print('result:', res.message)
    md.summary('min error_1 point', m)
    print(f'  error_1: {base["error_1"]:.12f} -> {m["error_1"]:.12f} '
          f'(delta {m["error_1"] - base["error_1"]:+.3e})')
    print(f'  E_gap   : {base["E_gap"]:.9f} -> {m["E_gap"]:.9f}')
    print(f'  lambda_eff {base["lambda_eff"]:.6f} -> {m["lambda_eff"]:.6f}')
    if m['error_1'] < base['error_1'] - 1e-12:
        print('\n*** the baseline is NOT the least-squares optimum: there IS '
              'feasible room in the z-space ***')
    else:
        print('\n*** the baseline IS (numerically) the least-squares optimum of '
              'error_1 over the 414 one-body coefficients ***')
    if len(rest) > 2:
        d = dict(np.load(tree / 'submission.npz'))
        d['H2_I'] = md.W_from_z(res.x.reshape(z0.shape)).astype(d['H2_I'].dtype)
        np.savez(rest[2], **d)
        print('wrote', rest[2])
    return 0


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    if args[0] == 'probe':
        return probe(pathlib.Path(args[1]))
    if args[0] == 'opt':
        return opt(pathlib.Path(args[1]), pathlib.Path(args[2]), args[3:])
    if args[0] == 'surface':
        return surface(pathlib.Path(args[1]), pathlib.Path(args[2]), args[3:])
    if args[0] == 'minerr':
        return minerr(pathlib.Path(args[1]), args[2:])
    print(__doc__)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
