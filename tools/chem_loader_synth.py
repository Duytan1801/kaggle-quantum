#!/usr/bin/env python3
"""chem_loader_synth.py -- synthesise the 15 ANGLE_k loaders for ANY beta=7 word table.

This is the capability the campaign had recorded as missing.  The engine is team
ThemBones' Apache-2.0 builder (already in our harvest); the driver is leotang09's
T7421 patcher.  Both are used READ-ONLY; the patched copy lives in --work.

    table (76 + R*B rows of 75 beta-7 words)
      -> chem_c4_build.py --k k            (TieKill over placed-kill, C-4 closure)
      -> angle_k_k.kmx -> angle_k_k.kmb
      -> OFFICIAL recover_words_from_circuits  (all addresses, forward + reverse)

Everything is checked: the engine checks every wire on every address, and then the
official simulator must reproduce the word table exactly or this tool raises.

Examples
--------
# synthesise for the shipped (9,127,46) table and report the per-loader counts
python work/tools/chem_loader_synth.py --table work/trees/v158_invsqrt36/dfthcsos/submission.npz \
    --out /tmp/opencode/synth_b127

# prune the shipped table to B=46 first, then synthesise and price the stage
python work/tools/chem_loader_synth.py --table work/trees/v158_invsqrt36/dfthcsos/submission.npz \
    --prune-b 46 --out /tmp/opencode/synth_b46 --price
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path("/home/bandoc/Downloads/opencode")
ENGINE = ROOT / "work/gens/q2026_v154/chemistry/repo/.cache/public_thembones_31679_2026-11-20/gen/chem/tools"
PATCHER = ROOT / "work/gens/leotang09_t7421_generators_2026-11-25/chem"
VERIFIERS = ROOT / "work/toolchain/verifiers"
KICKMIX = ROOT / "work/toolchain/kickmix"
LAMBDA_EFF = 46.91065903646806      # v158 chemistry factor; unchanged when only the circuits change
OURS_COST = 249036492.05325943
BASE_GM = 33.32780
J_WORDS = 5


def patched_engine(work: Path) -> Path:
    """Apply leotang09's four asserted substitutions and return the driver path."""
    work.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(PATCHER))
    import tb_loaders                                        # noqa: PLC0415
    return tb_loaders.patched(ENGINE, work)


def prune_table(src: Path, b: int, dst: Path) -> Path:
    """Drop the last (B - b) columns of every bank (rows are 76 one-body + r*B + col)."""
    with np.load(src) as z:
        R, B, C = z["W"].shape
        if not 0 < b <= B:
            raise ValueError(f"prune to {b} outside (0, {B}]")
        keep = np.concatenate([np.zeros(76, int),
                               np.concatenate([76 + r * B + np.arange(b) for r in range(R)])])
        np.savez_compressed(dst, angle_words=z["angle_words"][keep], tree_edges=z["tree_edges"],
                            W=z["W"][:, :b, :], H2_I=z["H2_I"])
    return dst


def synth(table: Path, out: Path, work: Path, *, seed: int = 0, tries: int = 400, jobs: int = 1) -> dict:
    """Synthesise and emit all 15 loaders; returns per-loader Toffoli counts."""
    prog = patched_engine(work)
    with np.load(table) as z:
        A, n_angles = z["angle_words"].shape
    env = {**os.environ, "CHEM_BROT": "7", "CHEM_HB": str(-(-A // 16))}
    n_load = math.ceil(n_angles / J_WORDS)
    per, fails = {}, {}
    for k in range(n_load):
        d = out / f"k{k}"
        r = subprocess.run([sys.executable, "-I", str(prog), str(table), "--k", str(k),
                            "--seed", str(seed), "--tries", str(tries), "--emit", str(d)],
                           env=env, capture_output=True, text=True)
        (out / f"k{k}.log").write_text(r.stdout + r.stderr)
        m = re.search(r"CLOSED (\d+) products, emit_c4 toffoli (\d+) \(checked\)", r.stdout)
        if not m:
            fails[k] = (r.stdout + r.stderr)[-400:]
            print(f"  k={k} FAILED: {fails[k][-160:]}", flush=True)
            continue
        per[k] = int(m.group(2))
        print(f"  k={k} products={m.group(1)} toffoli={per[k]}", flush=True)
    return {"per_loader": per, "failed": fails, "rows": A, "n_angles": n_angles}


def to_kmb(out: Path, n_load: int) -> list[Path]:
    sys.path.insert(0, str(KICKMIX))
    import kickmix as km                                        # noqa: PLC0415
    paths = []
    for k in range(n_load):
        src = out / f"k{k}" / f"angle_k_{k}.kmx"
        if not src.exists():
            continue
        circ = km.Circuit.from_file(str(src))
        if circ.num_qubits > 128:
            raise ValueError(f"loader {k}: {circ.num_qubits} qubits > 128 cap")
        dst = out / f"angle_k_{k}.kmb"
        circ.to_file(str(dst), format="kmb")
        paths.append(dst)
    return paths


def official_check(paths: list[Path], table: Path, shots: int = 4, seed: int = 7) -> dict:
    """Run the official word-recovery: exact words on every address, forward+reverse."""
    sys.path[:0] = [str(VERIFIERS), str(KICKMIX)]
    import kickmix as km                                        # noqa: PLC0415
    from dfthcsos.scoreinfra.circuits import recover_words_from_circuits  # noqa: PLC0415
    with np.load(table) as z:
        words = np.asarray(z["angle_words"])
    circs = [km.Circuit.from_file(str(p)) for p in paths]
    rec, layout, toffoli = recover_words_from_circuits(
        circs, num_vectors=words.shape[0], num_angles=words.shape[1],
        shots_per_address=shots, seed=seed)
    ok = bool(np.array_equal(rec[: words.shape[0]], words))
    if not ok:
        raise ValueError("emitted loaders do NOT reproduce the word table")
    return {"words_match": ok, "toffoli_total": toffoli, "per_pass": toffoli / 2,
            "qubits": max(c.num_qubits for c in circs), "brot": layout.brot, "J": layout.batch_size}


def price(rows: int, per_pass: float, qubits: int, *, rank_r: int = 9, ensemble_c: int = 46) -> dict:
    """Official cost model: cost = lambda_eff * T * Q with T = 2L + heuristic Toffoli."""
    sys.path.insert(0, str(VERIFIERS))
    from dfthcsos import verify as V                            # noqa: PLC0415
    n = 76
    sel = max(1, math.ceil(math.log2(rows)))
    bases_b = (rows - n) // rank_r
    h = V.heuristic_costs(n, rank_r, bases_b, ensemble_c, 7)
    a_temp = max(0, qubits - sel - J_WORDS * 7)
    Q = h["persistent_qubits"] + J_WORDS * 7 + max(h["temporary_qubits"], a_temp)
    T = 2 * per_pass + h["toffoli"]
    cost = LAMBDA_EFF * T * Q
    return {"bases_b": bases_b, "selection_bits": sel, "Q": Q, "heurT": h["toffoli"], "T": T,
            "cost": cost, "dGM": BASE_GM * (cost / OURS_COST) ** (-1 / 3) - BASE_GM}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True, help="npz with angle_words/tree_edges/W/H2_I")
    ap.add_argument("--prune-b", type=int, default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--tries", type=int, default=400)
    ap.add_argument("--price", action="store_true")
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    work = Path(a.work or (str(out) + "_work"))
    table = Path(a.table)
    if a.prune_b is not None:
        table = prune_table(table, a.prune_b, out / f"table_b{a.prune_b}.npz")
    t0 = time.monotonic()
    rep = synth(table, out, work, seed=a.seed, tries=a.tries)
    paths = to_kmb(out, math.ceil(rep["n_angles"] / J_WORDS))
    chk = official_check(paths, table) if len(paths) == math.ceil(rep["n_angles"] / J_WORDS) else None
    result = {"table": str(table), "synth": rep, "official": chk, "seconds": time.monotonic() - t0}
    if chk and a.price:
        result["price"] = price(rep["rows"], chk["per_pass"], chk["qubits"])
        result["price"]["dGM"] = round(result["price"]["dGM"], 4)
    (out / "synth_report.json").write_text(json.dumps(result, indent=2, default=float))
    print(json.dumps({k: v for k, v in result.items() if k != "synth"}, indent=2, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
