#!/usr/bin/env python3
"""score_h56_stage.py — price the H56 ladder artifacts against the CORRECTED model.

The running kernels write, per stage, under `out/reports/`:

    r<R>_b<B>_c<C>_initial.json      the prune's starting E2
    r<R>_b<B>_c<C>_continuous.json   E2 after L-BFGS (+GN)
    r<R>_b<B>_c<C>_deep.json         the 1,800 s retry when E2 > 25 mHa
    r<R>_b<B>_c<C>_post_beta{8,7}.json
    r<R>_b<B>_c<C>_FULL_beta{8,7}.json   the official verifier on the package
    H56_SUMMARY.json

and `PREDICTIONS.json`, which for the **coarse** kernel was written with the
falsified linear-loader model — never read its GM column.  This tool recomputes
everything from the shape: `Q`/`heurT` from the official `heuristic_costs`, `T`
from the **measured** `angles_toffoli_per_pass` when a FULL report exists (else
from our shipped 3,304/pass), and `dGM` against v158's 33.32780.

Success gate (pre-registered in work/CALIBRATION.md):
  * `passes_accuracy` on the emitted family AND an official PASS, and
  * measured `angles_toffoli_per_pass` < 4,760 (the break-even at B=46).

Usage:
    work/toolchain/venv/bin/python work/tools/score_h56_stage.py --out /tmp/opencode/h56out
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path('/home/bandoc/Downloads/opencode')
N_ORB, J, LAM = 76, 5, 46.91065903646806
OURS, BASE = 249036492.05325943, 33.32780
L_SHIPPED = 3304.0
L_CRIT = 4760.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, required=True,
                    help='the downloaded kernel output directory (contains out/reports)')
    ap.add_argument('--loader', type=float, default=None,
                    help='override the loader Toffolis/pass (default: measured, else 3,304)')
    args = ap.parse_args()

    sys.path[:0] = [str(ROOT / 'work/toolchain/verifiers'),
                    str(ROOT / 'work/toolchain/kickmix')]
    from dfthcsos.verify import heuristic_costs

    reports = args.out / 'out' / 'reports'
    if not reports.is_dir():
        reports = args.out / 'reports'
    if not reports.is_dir():
        print(f'no reports directory under {args.out}', file=sys.stderr)
        return 2

    summary_p = reports / 'H56_SUMMARY.json'
    summary = json.loads(summary_p.read_text()) if summary_p.exists() else None

    def load(p: Path):
        try:
            return json.loads(p.read_text())
        except Exception:                                  # noqa: BLE001
            return None

    print(f'reports: {reports}')
    if summary:
        print(f"warm start {summary.get('warm_npz')}  E2 {summary.get('warm_E2')}"
              f"  ladder {summary.get('ladder')}")
    print(f"{'stage':>16} {'init mHa':>9} {'cont mHa':>9} {'deep mHa':>9} "
          f"{'pass?':>6} {'L/pass':>7} {'T':>7} {'Q':>4} {'cost':>13} {'dGM':>7}")

    rows = []
    for p in sorted(reports.glob('r*_b*_c*_continuous.json')):
        stem = p.name[:-len('_continuous.json')]
        cont = load(p) or {}
        init = load(reports / f'{stem}_initial.json') or {}
        deep = load(reports / f'{stem}_deep.json') or {}
        full = {}
        passed = False
        for beta in (8, 7):
            f = load(reports / f'{stem}_FULL_beta{beta}.json')
            if not f:
                continue
            full[beta] = f
            met = f.get('metrics') or {}
            try:
                ok = (met['error_1'] <= 0.020 and met['error_2'] <= 0.020
                      and met['Lambda'] > 49.0 and met['E_gap'] > 3.914898
                      and met['gap_in_domain'])
            except KeyError:
                ok = bool(f.get('pass'))
            passed = passed or bool(ok)
        m = cont.get('shape') or init.get('shape')
        if not m:
            continue
        R, B, C = int(m[0]), int(m[1]), int(m[2])
        e_cont = cont.get('E2')
        hc = heuristic_costs(N_ORB, R, B, C, 7)
        jb = J * 7
        addr = N_ORB + R * B
        sel = max(1, math.ceil(math.log2(addr)))
        Q = hc['persistent_qubits'] + jb + max(hc['temporary_qubits'], 128 - sel - jb)
        meas, official = None, None
        for beta, f in full.items():
            v = (f.get('resources') or {}).get('angles_toffoli_per_pass')
            if v:
                meas = float(v)
            if f.get('score'):
                official = min(official or 1e300, float(f['score']))
        L = args.loader if args.loader is not None else (meas if meas else L_SHIPPED)
        T = 2 * L + hc['toffoli']
        cost = official if official else LAM * T * Q
        dgm = BASE * (cost / OURS) ** (-1 / 3) - BASE
        ok = passed and L < L_CRIT
        rows.append(dict(stage=stem, shape=[R, B, C], official_score=official,
                         init_E2=init.get('initial_E2'),
                         cont_E2=e_cont, deep_E2=deep.get('best_E2'),
                         passed=passed, loader=L, T=T, Q=Q, cost=cost, dGM=dgm,
                         gate_ok=ok))
        print(f'{stem:>16} {1000*(init.get("initial_E2") or 0):>9.1f} '
              f'{1000*(e_cont or 0):>9.3f} {1000*(deep.get("best_E2") or 0):>9.3f} '
              f'{str(passed):>6} {L:>7.0f} {T:>7.0f} {Q:>4} {cost:>13,.0f} '
              f'{dgm:>+7.3f}')

    best = [r for r in rows if r['gate_ok']]
    print()
    if best:
        b = max(best, key=lambda r: r['dGM'])
        print(f"BEST GATED STAGE: {b['stage']}  cost {b['cost']:,.2f}  "
              f"dGM {b['dGM']:+.3f}  loader {b['loader']:.0f}/pass")
        print('  -> build the tree from that candidate, run the two-receipt gate, submit.')
    else:
        print('NO GATED STAGE: no stage both PASSED the official verifier and priced '
              f'under L_crit = {L_CRIT:,.0f}/pass.')
        if rows:
            b = max(rows, key=lambda r: r['dGM'])
            print(f"  closest: {b['stage']} E2 {1000*(b['cont_E2'] or 0):.2f} mHa, "
                  f"dGM {b['dGM']:+.3f} (needs <= 20.000 mHa and L < {L_CRIT:,.0f})")
    (args.out / 'H56_SCORE.json').write_text(json.dumps(rows, indent=2))
    print(f'wrote {args.out / "H56_SCORE.json"}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
