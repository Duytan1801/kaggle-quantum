#!/usr/bin/env python3
"""dqi_liveness.py — TRUE liveness of DQI workspace qubits (not use-windows).

The previous closure measured "used in a window", which over-counts: a qubit
appearing twice in a 20k-op window is not necessarily live between them. Real
liveness is: a workspace qubit q is live from its first WRITE (any op that
depends on q holding a non-zero value) until the instruction that restores it
to |0> (BIT_STORE0 / HMR / measurement-based uncompute).

If the true peak liveness over the whole assembled circuit is < 60, the
assembly's `num_qubits` can be reduced by renumbering the KMX text — worth up
to +1.58 GM (see work/CALIBRATION.md exchange rates).

Output: per-stage and whole-circuit peak liveness for q840..q899.

Usage:
  PYTHONPATH=work/toolchain/kickmix python work/tools/dqi_liveness.py <kmx.xz|kmx|...>
"""
from __future__ import annotations

import argparse
import lzma
import re
import sys
from collections import defaultdict

ANC_MIN, ANC_MAX = 840, 900


def ops_of(text: str):
    """Yield (opcode, qubits, 'if' condition bit) per KMX line."""
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        toks = line.split()
        op = toks[0]
        qs = [int(x[1:]) for x in toks[1:] if x.startswith("q")]
        cond = None
        if "if" in toks:
            i = toks.index("if")
            for x in toks[i + 1:]:
                if x.startswith("b"):
                    cond = int(x[1:])
        yield op, qs, cond


def live_qubits(op, qs, state):
    """Which of qs are read as containing a live (non-zero) value."""
    return [q for q in qs if state.get(q, 0) != 0]


def peak_liveness(text: str):
    """Sweep the KMX text, track live workspace qubits, return peak + timeline."""
    state = defaultdict(int)      # qubit -> 0 (dead) or 1 (live)  [workspace only]
    peak = 0
    peak_at = 0
    timeline = []
    n = 0
    for op, qs, cond in ops_of(text):
        n += 1
        ws = [q for q in qs if ANC_MIN <= q < ANC_MAX]
        if op in ("HMR",) or op.startswith("BIT_STORE0"):
            # uncompute / explicit zeroing: readers die, target becomes dead
            reads = live_qubits(op, qs, state)
            for q in qs:
                if ANC_MIN <= q < ANC_MAX:
                    state[q] = 0
        elif op == "PUSH_CONDITION":
            pass
        elif qs:
            # any gate that writes a workspace qubit makes it live
            tgt = qs[-1]
            if ANC_MIN <= tgt < ANC_MAX:
                state[tgt] = 1
        live = sum(1 for q, v in state.items() if v)
        if live > peak:
            peak, peak_at = live, n
        timeline.append(live)
    return peak, peak_at, n, timeline


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("sources", nargs="+", help=".kmx.xz / .kmx / .txt stage files")
    ap.add_argument("--window", type=int, default=200000)
    a = ap.parse_args()

    grand = 0
    for src in a.sources:
        p = src
        if src.endswith(".xz"):
            p = src[:-3]
            with lzma.open(src, "rb") as s, open(p, "wb") as d:
                d.write(s.read())
        text = open(p, encoding="utf-8", errors="replace").read()
        peak, at, n, tl = peak_liveness(text)
        grand = max(grand, peak)
        print(f"{src.split('/')[-1]:44} ops={n:9d}  true_peak_liveness={peak:3d} @op{at}",
              flush=True)
    print(f"\nWHOLE-CIRCUIT basis: max per-stage peak = {grand}")
    print(f"current num_qubits = 900; if peak<60, workspace could shrink to "
          f"{840 + peak} -> score effect:")
    base = 33.62270
    for peak in (grand, 40, 30, 20, 0):
        q = 840 + peak
        gm = base * (1 - (1 - (900 / q) ** 2) / 3) if q else base
        print(f"  peak={peak:3d} -> Q={q:3d}  score {gm:.5f} ({gm - base:+.5f} GM)"
              + ("  ABOVE #4" if gm > 34.16254 else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())