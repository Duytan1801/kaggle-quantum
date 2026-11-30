#!/usr/bin/env python3
"""chem_gram.py -- how far can the error_2 constraint let the GRAM move?

The chemistry objective is

    lambda_h2 = 1/4 sum_(rho c) ( L_c + |z_c| )^2 ,   L_c = sum_b |w_bc|

and the COPY-REMIX search (chem_mix2.py) proved that, GIVEN the Gram
G_rho = sum_c w_c w_c^T, the baseline is the GLOBAL optimum of the whole
decomposition freedom.  So the only remaining chemistry lever is to move the
GRAM itself, i.e. change w along the tangent space of

    error_2(G) = || sum_(rho bb') G_bb' (u_b u_b^T (x) u_b' u_b'^T)
                   - (S (x) I + I (x) S)/2 - tei ||_F   <=  0.02

with error_2 = 0.02 exactly at the baseline (saturated), so the feasible
directions satisfy  <res0, d res> + ||d res||^2/2 <= 0.

Because  sum_c s_c^2 = 1^T G 1  and  sum_c L_c^2 >= sum_c s_c^2, and
E_gap = K' + A + 0.5 sum z^2 - 0.5 sum s^2, a change in 1^T G 1 moves BOTH
lambda_h2 and E_gap.  This script measures the sensitivity

    R = max { |1^T dG 1| : ||d res|| = 1, <res0, d res> = 0 }

which bounds how much 1^T G 1 can move inside the error_2 ball.  If R is
tiny (O(1)), the whole w-space lane is closed and chemistry is done.

The gradient of ||res||^2 with respect to G is available in closed form:

    <res0, P_bb'> = (u_b^T M_b' u_b) ,  M_b[pq] = sum_rs res0[pqrs] u_b[r] u_b[s]
    P_bb' = (u_b u_b^T) (x) (u_b' u_b'^T)

so the tangent constraint is  sum_bb' dG_bb' g_bb' = 0  with g = that
gradient.  The optimum of the linear program over the tangent space is
reached by dG proportional to  -(J - (J.g / g.g) g)  in the G inner product,
where J = 1 1^T.
"""
from __future__ import annotations

import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/tools'))
import chem_mix as CM                                    # noqa: E402

sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers/dfthcsos'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))
from dfthcsos.scoreinfra import dfthc_math as DM         # noqa: E402


def main() -> int:
    tree = pathlib.Path(sys.argv[1] if len(sys.argv) > 1
                        else 'work/trees/v154_gpw36/dfthcsos')
    md = CM.MixModel(tree)
    R, B, C = md.R, md.B, md.C
    N = md.h1_thc.shape[0]

    # the u vectors per block (needed for the Gram map)
    u_all = DM.reconstruct_u_vectors(md.words / (1 << (md.brot - 1)), md.edges)
    _, u_b_rho = DM.split_u_vectors(
        u_all / np.linalg.norm(u_all, axis=1, keepdims=True), md.w)
    # u_b_rho : (R,B,N), rows are unit vectors

    # residual of error_2 (the same one the verifier uses)
    h2 = DM.reconstruct_h2(md.X)                    # (N,N,N,N) = 268 MB
    h2 -= np.asarray(md.ref['tei'])
    d = np.arange(N)
    h2[:, :, d, d] -= 0.5 * md.S[:, :, None]
    h2[d, d, :, :] -= 0.5 * md.S[None, :, :]
    res0 = h2
    print(f'residual norm (error_2) = {np.linalg.norm(res0.ravel()):.12f}')

    # ---- g_bb' = <res0, P_bb'> and the map dG -> d res --------------------
    # M_b[pq] = sum_rs res0[pqrs] u_b[r] u_b[s]
    # cost: N^4 * B  -> do it blockwise over b
    J = np.ones((B, B))
    for r in range(R):
        t0 = time.time()
        U = u_b_rho[r]                                # (B,N)
        # M[pq,b] = sum_rs res0[pqrs] U[b,r] U[b,s]
        # = einsum over the rs pair: first fold res0 with U on r,s
        # res0 is (pq,rs); contract with U[b,r]U[b,s] -> (pq,b)
        # cost N^4 * B ; chunk over pq to limit memory
        M = np.empty((N, N, B))
        for pq in range(0, N * N, N):
            block = res0.reshape(N * N, N, N)[pq:pq + N]         # (N,rs)
            M.reshape(N * N, B)[pq:pq + N] = np.einsum(
                'xrs,br,bs->xb', block, U, U, optimize=True)
        # g_bb' = u_b^T M_b' u_b'
        #       = sum_pq U[b,p] M[pq,b'] U[b',pq]
        g = np.einsum('bp,pqb,cq->bc', U, M, U, optimize=True)
        g = 0.5 * (g + g.T)
        # the map dG -> dres, applied to a symmetric dG:
        #   dres[pqrs] = sum_bb' dG_bb' U[b,p]U[b,q]U[b',r]U[b',s]
        def apply(dG: np.ndarray) -> np.ndarray:
            # T[pq,b'] = sum_b dG_bb' U[b,p]U[b,q]
            T = np.einsum('bc,bp,bq->c pq', dG, U, U, optimize=True)
            T = T.reshape(B, N, N)
            return np.einsum('c pq,cr,cs->pqrs', T, U, U, optimize=True)

        # the tangent projection of J (the gradient of 1^T G 1)
        Jg = float(np.sum(J * g))
        gg = float(np.sum(g * g))
        JJ = float(np.sum(J * J))
        if gg <= 0:
            print(f'rho {r}: gradient g is zero -> the error_2 constraint is '
                  f'locally inactive for the Gram')
            continue
        # dG direction: -(J - (J.g/g.g) g)
        dG = -(J - (Jg / gg) * g)
        dG = 0.5 * (dG + dG.T)
        dres = apply(dG)
        inner = float(np.sum(res0 * dres))
        nres = float(np.linalg.norm(dres.ravel()))
        s2 = float(np.sum(dG * dG))
        # normalise dres to unit norm and read off the S2 sensitivity
        ratio = abs(float(np.sum(dG * J))) / max(nres, 1e-300)
        print(f'rho {r}: |J.g|/|g|^2={Jg / gg:+.4e}  ||dres||={nres:.6e}  '
              f'<res0,dres>={inner:+.6e}  S2 sensitivity = {ratio:.6f} '
              f'per unit ||dres||   [{time.time() - t0:.0f}s]')
        print(f'        -> max |d(1^T G 1)| inside the error_2 ball (r=0.02): '
              f'{0.02 * ratio:.6e}   (1^T G 1 = {float(np.sum(md.s[r] ** 2)):.4f})')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
