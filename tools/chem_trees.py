#!/usr/bin/env python3
"""chem_trees.py -- measure, compare and SPLICE public chemistry loader trees.

A chemistry submission is 15 `angle_k_*.kmb` loader circuits + one
`submission.npz` (the factorisation: word table + coefficients).  The score
is

    score = lambda_eff * T_total * Q_total,
    T_total = 2 * sum_k CCX_k + 6500,   Q_total = 405.

The loaders are CHAINED (`w_k = w_{k-1} XOR D_k`), and the chain targets `D_k`
are fixed by the word table in the npz.  Therefore:

  * two trees with the SAME npz are interchangeable batch by batch, and the
    cheapest loader for each batch can be mixed freely;
  * two trees with DIFFERENT npz have different `D_k` and cannot be mixed.

This tool measures every tree with the OFFICIAL verifier, groups them by the
npz sha, measures the per-loader Toffoli count, and builds the cheapest
mixed family for each group.

Usage:
  chem_trees.py scan   <root>                 measure every tree under <root>
  chem_trees.py loader <tree-dir>             per-loader Toffoli counts
  chem_trees.py splice <root> [out-dir]       build + verify the best mix
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers'))
sys.path.insert(0, str(ROOT / 'work/toolchain/verifiers/dfthcsos'))
sys.path.insert(0, str(ROOT / 'work/toolchain/kickmix'))

import dfthcsos.verify as V                              # noqa: E402
from dfthcsos.scoreinfra import circuits as C             # noqa: E402

OUR_CHEM = 249037627.24471757          # v154 (goodpjw V36) official PASS
PY = str(ROOT / 'work/toolchain/venv/bin/python')
VERIFY = str(ROOT / 'work/toolchain/verifiers/dfthcsos/verify.py')


def sha256(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def tree_dirs(root: pathlib.Path):
    out = []
    for d in sorted(root.rglob('*')):
        if d.is_dir() and len(list(d.glob('angle_k_*.kmb'))) >= 15:
            out.append(d)
    return out


def verify_tree(d: pathlib.Path) -> dict | None:
    """Run the OFFICIAL verifier on a tree directory (15 kmb + submission.npz)."""
    env = {'PYTHONPATH': f'{ROOT}/work/toolchain/kickmix:{ROOT}/work/toolchain/verifiers',
           'PATH': '/usr/bin:/bin:/usr/local/bin'}
    r = subprocess.run([PY, VERIFY, str(d)], capture_output=True, text=True,
                       env=env, timeout=1800)
    out = r.stdout
    i = out.find('{')
    if i < 0:
        return {'status': 'FAIL', 'raw': out[-400:] + r.stderr[-400:]}
    try:
        j = json.loads(out[i:])
    except Exception:
        return {'status': 'FAIL', 'raw': out[-400:] + r.stderr[-400:]}
    j['status'] = 'PASS'
    return j


def loader_costs(d: pathlib.Path) -> list[float]:
    """Per-loader Toffoli count (forward pass), measured with the official simulator.

    The official count is the total over the forward AND reverse traversal
    divided by the shots; the reverse traversal replays the same circuits, so
    the per-loader contribution to `toffoli_per_pass` is the forward count.
    """
    import kickmix as km
    inputs = V.load_inputs(d / 'submission.npz')
    edges = V.load_tree_edges(None, d)
    family = V.load_circuits(d, format='auto')
    layout = C.register_layout(family)
    brot, batch_size = layout.brot, layout.batch_size
    num_vectors = inputs.num_vectors
    repeats = C.SHOTS_PER_ADDRESS
    digest = C.submission_sha256(family, inputs.factorization_file or inputs.params, edges)
    base_seed = C.initial_seed(digest, '')
    sim_seed = int.from_bytes(
        np.random.SeedSequence(base_seed, pool_size=8).generate_state(4, dtype=np.uint64),
        'little')
    sim = km.Simulator(batch_size=num_vectors * repeats, debug_print=False,
                       seed=sim_seed, counting_operations=True)
    sim.use_same_registers_as(family[0])
    addresses = np.tile(np.arange(num_vectors, dtype=np.int64), repeats)
    address_bits = ((addresses[None, :] >> np.arange(len(layout.selection))[:, None]) & 1).astype(bool)
    sim.write_across_shots(layout.selection, address_bits)
    place_values = np.int64(1) << np.arange(brot, dtype=np.int64)
    counts = []
    prev = 0
    for k, circuit in enumerate(family):
        sim.do(circuit)
        total = int(sim.operation_statistics().num_toffoli_like)
        counts.append((total - prev) / (num_vectors * repeats))
        prev = total
        batch = np.stack([place_values @ sim.read_across_shots(w).astype(np.int64)
                          for w in layout.words], axis=1).reshape(repeats, num_vectors, batch_size)[0]
        sim.clear_for_shot()
        sim.write_across_shots(layout.selection, address_bits)
        tiled = np.tile(batch, (repeats, 1))
        for j, word in enumerate(layout.words):
            bits = ((tiled[:, j][None, :] >> np.arange(brot, dtype=np.int64)[:, None]) & 1).astype(bool)
            sim.write_across_shots(word, bits)
    return counts


def cmd_scan(root: pathlib.Path) -> int:
    rows = []
    for d in tree_dirs(root):
        r = verify_tree(d)
        npz = d / 'submission.npz'
        nps = sha256(npz) if npz.exists() else 'none'
        if r.get('status') == 'PASS':
            score = r['score']
            rows.append((d.name, score, r['metrics']['lambda_eff'],
                         r['resources']['toffoli'], nps, 'PASS'))
            print(f'{d.name}  score {score:,.2f}  lambda_eff {r["metrics"]["lambda_eff"]:.9f}  '
                  f'T {r["resources"]["toffoli"]:.0f}  npz {nps[:12]}  '
                  f'{"BEATS OURS" if score < OUR_CHEM else ""}')
        else:
            rows.append((d.name, float('inf'), 0, 0, nps, 'FAIL'))
            print(f'{d.name}  FAIL  {r.get("raw", "")[-200:]}')
    print('\n=== summary (sorted by chemistry score) ===')
    for name, score, le, t, nps, st in sorted(rows, key=lambda r: r[1]):
        print(f'  {name}  {score:,.2f}  lambda_eff {le:.6f}  T {t:.0f}  '
              f'{"<-- BETTER THAN OURS" if score < OUR_CHEM else ""}')
    out = ROOT / 'work/receipts/chem_trees_scan.json'
    out.write_text(json.dumps([{'tree': r[0], 'score': r[1], 'lambda_eff': r[2],
                                 'T': r[3], 'npz_sha': r[4], 'status': r[5]}
                                for r in rows], indent=1))
    print('wrote', out)
    return 0


def cmd_loader(d: pathlib.Path) -> int:
    c = loader_costs(d)
    print(f'{d}: {len(c)} loaders')
    for k, v in enumerate(c):
        print(f'  k={k:<2d} toffoli/pass {v:10.3f}   (2 x = {2 * v:10.3f})')
    print(f'  sum pass {sum(c):.3f}  -> T_angles {2 * sum(c):.3f}, '
          f'T_total {2 * sum(c) + 6500:.3f}')
    return 0


def cmd_splice(root: pathlib.Path, out: pathlib.Path | None) -> int:
    groups: dict[str, list[pathlib.Path]] = {}
    for d in tree_dirs(root):
        npz = d / 'submission.npz'
        if not npz.exists():
            continue
        groups.setdefault(sha256(npz), []).append(d)
    best_overall = None
    for nps, dirs in groups.items():
        print(f'\n=== npz {nps[:12]} : {len(dirs)} tree(s) ===')
        costs = {}
        for d in dirs:
            try:
                c = loader_costs(d)
            except Exception as exc:
                print(f'  {d.name}: cost measurement failed: {exc}')
                continue
            costs[d.name] = c
            print(f'  {d.name}: sum {sum(c):.1f}')
        if not costs:
            continue
        names = list(costs)
        kmax = len(costs[names[0]])
        best = [min(costs[n][k] for n in names) for k in range(kmax)]
        src = [min(names, key=lambda n: costs[n][k]) for k in range(kmax)]
        print(f'  best mix per batch: {src}')
        print(f'  best sum {sum(best):.1f}  (T_total {2 * sum(best) + 6500:.1f})')
        if out is None:
            continue
        mix = out / nps[:12]
        mix.mkdir(parents=True, exist_ok=True)
        for k, n in enumerate(src):
            shutil.copy(dirs[0].parent / n / f'angle_k_{k}.kmb', mix / f'angle_k_{k}.kmb')
        shutil.copy(dirs[0] / 'submission.npz', mix / 'submission.npz')
        r = verify_tree(mix)
        if r.get('status') == 'PASS':
            print(f'  VERIFIED mix: score {r["score"]:,.2f}  '
                  f'lambda_eff {r["metrics"]["lambda_eff"]:.9f}  T {r["resources"]["toffoli"]:.0f}')
            if best_overall is None or r['score'] < best_overall[0]:
                best_overall = (r['score'], mix, nps)
        else:
            print(f'  VERIFY FAILED for the mix: {r.get("raw", "")[-300:]}')
    if best_overall:
        print(f'\nBEST: {best_overall[0]:,.2f} in {best_overall[1]}')
    return 0


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    if args[0] == 'scan':
        return cmd_scan(pathlib.Path(args[1]))
    if args[0] == 'loader':
        return cmd_loader(pathlib.Path(args[1]))
    if args[0] == 'splice':
        return cmd_splice(pathlib.Path(args[1]),
                          pathlib.Path(args[2]) if len(args) > 2 else None)
    print(__doc__)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
