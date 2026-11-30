#!/usr/bin/env python3
"""invsqrt_condstats.py — does a CONDITIONAL z-pow that does not fire count
towards the verifier's `num_z_pow` statistic?

The invsqrt verifier prices rotations with
    t_count = t_base + n_rot * rotation_t_count(eps)
where n_rot = mean over shots of `stats.num_z_pow(min_clifford_hierarchy_level=4)`.
If a conditional z-pow that does not fire is NOT counted, then re-expressing
the 33 unconditional rotations as conditional ones (one branch active per
shot) would cut the rotation cost by up to 32/33 -- worth ~+0.53 GM.

This script builds a tiny synthetic circuit and measures the statistics.
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

import kickmix as km  # noqa: E402

TEXT = """QUBIT q0
QUBIT q1
QUBIT q2
BIT b0
BIT b1
X q0
Z_POW q1 0.3 if b0
Z_POW q2 0.7
HMR q0 b0
"""


def stats_for(text: str, b0: bool, label: str) -> None:
    circuit = km.Circuit(text)
    sim = km.Simulator(batch_size=4, debug_print=False, counting_operations=True,
                       seed=7)
    sim.clear_for_shot()
    sim.do(circuit)
    st = sim.operation_statistics()
    print(f'{label}: b0={b0}')
    for attr in ('num_toffoli_like', 'num_t_like', 'num_z_pow',
                 'num_qubit_counting_gates'):
        if hasattr(st, attr):
            print(f'   {attr} = {getattr(st, attr)}')
    try:
        print('   num_z_pow(level>=4) =', st.num_z_pow(min_clifford_hierarchy_level=4))
        print('   num_z_pow(level>=1) =', st.num_z_pow(min_clifford_hierarchy_level=1))
        print('   num_z_pow(level>=0) =', st.num_z_pow(min_clifford_hierarchy_level=0))
    except Exception as exc:
        print('   num_z_pow error:', exc)


def main() -> int:
    stats_for(TEXT, False, 'branch not taken')
    # now with b0 set to 1 before the conditional gate
    text2 = """QUBIT q0
QUBIT q1
QUBIT q2
BIT b0
X q0
HMR q0 b0
X q0
Z_POW q1 0.3 if b0
Z_POW q2 0.7
"""
    stats_for(text2, True, 'branch taken (b0 set first)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
