#!/usr/bin/env python3
"""rot_hier_probe.py -- probe kickmix's rotation pricing.

The official invsqrt verifier charges:
  * Z_POW at Clifford-hierarchy level < 4  -> FREE (not counted as a rotation)
  * Z_POW at level >= 4                   -> a "generic rotation", priced at
        0.56*log2(1/eps) + 5.3  T each   (eps = pi*margin/(2^64*n_rot))
  * Z_POW exactly at a T angle (level 1)  -> 1 T (i.e. 0.25 Toffoli-equivalent)

This script asks kickmix directly which angles are free, so that we know the
exact free-angle ring instead of guessing.

Usage: rot_hier_probe.py
"""
from __future__ import annotations

import sys
from fractions import Fraction

sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/kickmix')
import kickmix as km  # noqa: E402

S2 = 2 ** 0.5

HEADER = 'APPEND_TO_REGISTER q0 r0\nREGISTER r0 "x"\n'


def count(angle: float) -> tuple[int, int, int, int, int]:
    """(num_t_like, h1, h2, h3, h4) for a 1-qubit circuit with one Z_POW."""
    c = km.Circuit(HEADER + f'Z_POW q0 {angle:.60f}\n')
    st = c.operation_statistics()
    return (st.num_t_like,
            st.num_z_pow(min_clifford_hierarchy_level=1),
            st.num_z_pow(min_clifford_hierarchy_level=2),
            st.num_z_pow(min_clifford_hierarchy_level=3),
            st.num_z_pow(min_clifford_hierarchy_level=4))


def main() -> None:
    cases: list[tuple[str, float]] = [
        ('1/2 turn  (Clifford)', 0.5),
        ('1/4 turn  (T)', 0.25),
        ('3/4 turn  (T^-1)', 0.75),
        ('1/8 turn', 1 / 8),
        ('1/16 turn', 1 / 16),
        ('1/32 turn', 1 / 32),
        ('1/64 turn', 1 / 64),
        ('1/128 turn', 1 / 128),
        ('1/256 turn', 1 / 256),
        ('1/1024 turn', 1 / 1024),
        ('1/65536 turn', 1 / 65536),
        ('1/2^20 turn', 2.0 ** -20),
        ('1/2^24 turn', 2.0 ** -24),
        ('1/2^27 turn', 2.0 ** -27),
        ('1/2^31 turn', 2.0 ** -31),
        ('1/2^40 turn', 2.0 ** -40),
        ('1/2^63 turn', 2.0 ** -63),
        ('sqrt2/8', S2 / 8),
        ('sqrt2/16', S2 / 16),
        ('sqrt2/32', S2 / 32),
        ('1/8 + sqrt2/16', 1 / 8 + S2 / 16),
        ('(1+sqrt2)/8', (1 + S2) / 8),
        ('0.123456789 (generic)', 0.123456789),
        ('2 - 1/2^32 (deficit)', 2 - 2.0 ** -32),
        ('2 - 1/2^31 (deficit)', 2 - 2.0 ** -31),
        ('1/2^32 + 1/2^40', 2.0 ** -32 + 2.0 ** -40),
    ]
    print(f'{"angle":26s} {"T-like":>7s} {"h1":>4s} {"h2":>4s} {"h3":>4s} {"h4":>4s}  verdict')
    for name, ang in cases:
        try:
            t, h1, h2, h3, h4 = count(ang)
            verdict = 'FREE' if h4 == 0 else ('T' if t else 'generic-rotation')
            print(f'{name:26s} {t:7d} {h1:4d} {h2:4d} {h3:4d} {h4:4d}  {verdict}')
        except Exception as ex:  # noqa: BLE001
            print(f'{name:26s} ERROR {ex}')


if __name__ == '__main__':
    main()
