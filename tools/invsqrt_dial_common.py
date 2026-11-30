"""Shared helpers for the invsqrt dial-angle tools (H54).

The kmx text stores Z_POW angles as EXACT dyadic rationals (denominators 2^k,
k up to 126).  Printing them with float formatting destroys the low bits, which
changes the circuit's carry behaviour -- that is why H53's refit probe and the
first H54 model run saw nonsense responses.  `fmt_angle_exact` prints the exact
decimal expansion (a dyadic rational has a terminating decimal expansion).
"""
from __future__ import annotations

import sys
from fractions import Fraction

sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/kickmix')
sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/verifiers')

from invsqrt.verify_submission_invsqrt import z_pow_class  # noqa: E402,F401


def fmt_angle_exact(a: Fraction) -> str:
    """Exact decimal text for a Fraction whose denominator is a power of two."""
    a = Fraction(a)
    num, den = a.numerator, a.denominator
    m = 0
    d = den
    while d % 2 == 0:
        d //= 2
        m += 1
    if d == 1:
        # num/2^m == (num * 5^m) / 10^m  -> exact, m fractional digits
        scaled = num * (5 ** m)
        sign = '-' if scaled < 0 else ''
        s = str(abs(scaled)).rjust(m + 1, '0')
        ip, fp = s[:-m], s[-m:]
        fp = fp.rstrip('0')
        return f'{sign}{ip}.{fp}' if fp else f'{sign}{ip}'
    # not a dyadic: fall back to a high-precision decimal
    from decimal import Decimal, localcontext
    with localcontext() as ctx:
        ctx.prec = 160
        v = Decimal(num) / Decimal(den)
        return format(v, 'f')


def parse_op(line: str):
    toks = line.split()
    name = toks[0]
    wires, bit, cond, angle = [], None, None, None
    rest = toks[1:]
    if 'if' in rest:
        i = rest.index('if')
        cond = int(rest[i + 1][1:])
        rest = rest[:i]
    for t in rest:
        if t.startswith('q'):
            wires.append(int(t[1:]))
        elif t.startswith('b'):
            bit = int(t[1:])
        else:
            angle = Fraction(t)
    return name, tuple(wires), bit, cond, angle


def generic_rotation_lines(lines):
    """Indices (into lines) of the generic (non-Clifford, non-T) Z_POW ops."""
    out = []
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s.startswith('Z_POW'):
            continue
        try:
            o = parse_op(s)
        except Exception:
            continue
        if o[0] == 'Z_POW' and z_pow_class(o[4]) == 'rotation':
            out.append((i, o))
    return out


def perturb(lines, gen, k, delta: Fraction):
    """Return a copy of `lines` with dial angle k changed by +delta (mod 1),
    printed EXACTLY so every other bit of the angle is preserved."""
    li, o = gen[k]
    new = (o[4] + delta) % 1
    nl = list(lines)
    nl[li] = f'Z_POW q{o[1][0]} {fmt_angle_exact(new)}'
    return nl
