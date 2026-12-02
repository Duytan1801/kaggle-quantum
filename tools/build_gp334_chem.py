#!/usr/bin/env python3
"""build_gp334_chem.py -- assemble goodpjw2008's chemistry leg and run the
OFFICIAL verifier on it, against our shipped leg.

WHY
---
goodpjw2008's "QCC | Shorter Chemistry Loaders | LB 33.40544" (2026-12-02T04:08Z)
is the first public release above the 33.40543 frontier, and it is the only
release that publishes a *reproducible* chemistry leg (the loader plans are
embedded as a compact base85 blob, so anyone can rebuild the circuits).

The measurement already done (`work/tools/extract_gp334_loaders.py`):
  * all 14 embedded plans rebuild to **exactly our CCX counts** (3,304/pass)
    and 10 of 14 rebuild byte-identically to our shipped `.kmb` files,
  * the reconstructed word table matches their pinned WORDS_SHA exactly
    (9b6c3f72f205219ec1c94b7aed5bb4c9dfb9eb9093f4448611f37adb79fdffa9),
  * the word table differs from ours in 426 words, all in batches 3 and 4,
  * their weight refit W/H2_I differs from ours (max |dW| 4.98e-5).

So the *loader mechanism* is not new to us.  The open question is the one that
matters for the score: **does their word table + refit beat our lambda_eff?**
The chemistry score is `lambda_eff * T_total * Q_total`, and with the same
3,304 CCX/pass the T and Q factors are identical, so the whole difference is
lambda_eff.  Their kernel claims lambda_eff 46.910535422 (their version 47
refit) against our 46.91058217364108 -- i.e. LOWER is better and they are
*lower* by 4.68e-5.  That is a real but tiny edge.

This script builds their leg and puts it through the official verifier so the
number is measured, not inferred.

Usage:
    work/toolchain/venv/bin/python work/tools/build_gp334_chem.py \
        --gp334 /tmp/opencode/gp334_out --out /tmp/opencode/gp334_chem
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
OUR_TREE = ROOT / 'work/trees/v160_yalickj_inv/dfthcsos'
VER = ROOT / 'work/toolchain/verifiers'
KICK = ROOT / 'work/toolchain/kickmix'
PY = ROOT / 'work/toolchain/venv/bin/python'

OURS_CHEM = {
    'score': 249036084.0084954,
    'lambda_eff': 46.91058217364108,
    'toffoli_count': 13108.0,
    'num_qubits': 405,
}


def shab(b): return hashlib.sha256(b).hexdigest()


def npz_bytes(arrays) -> bytes:
    """The kernel's own npz writer (ZIP_STORED, fixed timestamps -> stable bytes)."""
    buf = io.BytesIO()
    import zipfile
    with zipfile.ZipFile(buf, 'w', compression=zipfile.ZIP_STORED) as z:
        for k, v in arrays.items():
            member = io.BytesIO()
            np.lib.format.write_array(member, np.asarray(v), allow_pickle=False)
            z.writestr(zipfile.ZipInfo(k + '.npy', date_time=(1980, 1, 1, 0, 0, 0)),
                       member.getvalue())
    return buf.getvalue()


def run_verifier(directory: pathlib.Path, timeout: int = 7200) -> dict:
    """Run the OFFICIAL dfthcsos verifier.

    NOTE: the verifier wants the directory that *contains* submission.npz and
    the angle_k_*.kmb loaders (i.e. `<tree>/dfthcsos`), NOT the tree root --
    passing the root gives "no submission.npz in ...; pass tree_edges
    explicitly" (verified 2026-12-02).
    """
    env = dict(__import__('os').environ,
               PYTHONPATH=':'.join([str(KICK), str(VER)]))
    r = subprocess.run([str(PY), 'dfthcsos/verify.py', str(directory)],
                       cwd=VER, env=env, capture_output=True, text=True, timeout=timeout)
    out = r.stdout + r.stderr
    dec = json.JSONDecoder(); payload = None
    for i, ch in enumerate(out):
        if ch == '{':
            try:
                obj, _ = dec.raw_decode(out[i:])
                if isinstance(obj, dict) and 'status' in obj: payload = obj
            except json.JSONDecodeError:
                continue
    return payload or {'status': 'NO_JSON', 'tail': out[-1500:]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--gp334', default='/tmp/opencode/gp334_out')
    ap.add_argument('--out', default='/tmp/opencode/gp334_chem')
    a = ap.parse_args()
    gp = pathlib.Path(a.gp334); out = pathlib.Path(a.out)
    (out / 'dfthcsos').mkdir(parents=True, exist_ok=True)

    # ---- 1. their word table: rebuilt by chaining their loaders -------------
    # The loader chain *is* the table (each loader XORs the batch difference
    # into the word registers), so we rebuild it from the loaders themselves.
    sys.path.insert(0, str(ROOT / 'work/tools'))
    import importlib.util
    spec = importlib.util.spec_from_file_location('gx', ROOT / 'work/tools/extract_gp334_loaders.py')
    gx = importlib.util.module_from_spec(spec); spec.loader.exec_module(gx)

    import io as _io
    sys.path[:0] = [str(KICK), str(VER)]
    import kickmix as km

    def ops_of(p):
        c = km.Circuit.from_file(str(p), 'kmb'); b = _io.BytesIO(); c.to_file(b, format='kmx')
        o = []
        for line in b.getvalue().decode().splitlines():
            t = line.split()
            if not t or t[0] in ('REGISTER', 'APPEND_TO_REGISTER'): continue
            o.append((t[0],) + tuple(int(x[1:]) for x in t[1:] if x[0] == 'q'))
        return o

    hdr0, pub_ops0, sel, wq = gx.read_header(OUR_TREE / 'angle_k_0.kmb')
    ops_by_k = {}
    for k in range(15):
        p = gp / 'dfthcsos' / f'angle_k_{k}.kmb'
        if p.exists(): ops_by_k[k] = ops_of(p)
        elif k == 0: ops_by_k[k] = pub_ops0
        else: raise SystemExit(f'missing loader {k}')
    ccx = [sum(t[0] in ('CCX', 'CCZ') for t in ops_by_k[k]) for k in range(15)]
    print('gp334 CCX per loader:', ccx, 'total', sum(ccx))

    W = np.zeros((gx.NV, 75), dtype=np.int64)
    for k in range(15):
        zin = gx.word_bits(W, k - 1)
        zout = gx.run_loader(ops_by_k[k], sel, wq, zin)
        back = gx.run_loader(ops_by_k[k], sel, wq, zout)
        assert np.array_equal(back, zin), f'loader {k} not self-inverse'
        for j in range(5):
            W[:, 5 * k + j] = sum(zout[7 * j + i].astype(np.int64) << i for i in range(7))
    words_sha = shab(W.astype('<i8').tobytes())
    print('reconstructed gp334 word table sha:', words_sha)
    assert words_sha == gx.WORDS_SHA_GP334, 'word table mismatch'

    # ---- 2. their weights ---------------------------------------------------
    gw = np.load(gp / 'gp334_weights.npz')
    Wt, H2 = gw['W'], gw['H2_I']

    # ---- 3. the rest of the factorization is task-fixed ---------------------
    ours = np.load(OUR_TREE / 'submission.npz')
    arrays = {
        'U': ours['U'],
        'W': Wt,
        'H2_I': H2,
        'H1_I': ours['H1_I'],
        'Hsym_lower': ours['Hsym_lower'],
        'tree_edges': ours['tree_edges'],
        'angle_words': W,
    }
    npz = npz_bytes(arrays)
    (out / 'dfthcsos' / 'submission.npz').write_bytes(npz)
    print('their submission.npz sha:', shab(npz))

    # ---- 4. their loaders ---------------------------------------------------
    for k in range(15):
        shutil_copy(gp / 'dfthcsos' / f'angle_k_{k}.kmb', out / 'dfthcsos' / f'angle_k_{k}.kmb')

    # ---- 5. OUR leg, rebuilt the same way, as the control -------------------
    ctl = pathlib.Path(str(out) + '_control'); (ctl / 'dfthcsos').mkdir(parents=True, exist_ok=True)
    our_arrays = {k: ours[k] for k in ours.files}
    (ctl / 'dfthcsos' / 'submission.npz').write_bytes(npz_bytes(our_arrays))
    for k in range(15):
        shutil_copy(OUR_TREE / f'angle_k_{k}.kmb', ctl / 'dfthcsos' / f'angle_k_{k}.kmb')

    # ---- 6. run the official verifier on both -------------------------------
    res = {}
    for name, d in (('gp334', out / 'dfthcsos'), ('ours_control', ctl / 'dfthcsos')):
        print(f'--- official verifier on {name} ({d}) ---', flush=True)
        r = run_verifier(d)
        res[name] = r
        print(f'{name}: status {r.get("status")} score {r.get("score")} '
              f'lambda_eff {r.get("lambda_eff")} T {r.get("toffoli_count")} '
              f'Q {r.get("num_qubits")}', flush=True)
        if r.get('status') != 'PASS':
            print('  tail:', str(r.get('tail'))[:600])

    g, o = res.get('gp334', {}), res.get('ours_control', {})
    verdict = {
        'gp334': {k: g.get(k) for k in ('status', 'score', 'lambda_eff', 'toffoli_count', 'num_qubits')},
        'ours_control': {k: o.get(k) for k in ('status', 'score', 'lambda_eff', 'toffoli_count', 'num_qubits')},
        'shipped_receipt': OURS_CHEM,
        'ccx_per_loader': ccx,
        'ccx_total': sum(ccx),
    }
    if g.get('status') == 'PASS' and o.get('status') == 'PASS':
        verdict['score_delta_gp334_minus_ours'] = g['score'] - o['score']
        verdict['lambda_eff_delta'] = g['lambda_eff'] - o['lambda_eff']
        verdict['lower_is_better'] = True
        verdict['gp334_better'] = bool(g['score'] < o['score'])
        # the board score is a geometric mean of per-task reference/cost ratios
        verdict['approx_gm_delta'] = (
            (1 / (g['score'] / o['score'])) ** (1 / 3) - 1) * 33.40535
    (out / 'gp334_chem_verdict.json').write_text(json.dumps(verdict, indent=2))
    print(json.dumps(verdict, indent=2))
    return 0


def shutil_copy(src: pathlib.Path, dst: pathlib.Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(src.read_bytes())


if __name__ == '__main__':
    raise SystemExit(main())
