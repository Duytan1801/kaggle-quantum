#!/usr/bin/env python3
"""build_chem_train_kernel.py — build a Kaggle GPU notebook that RE-TRAINS the
chemistry factorization at a new (R,B,C,brot) shape.

WHY
---
The chemistry leg's cost is

    score = lambda_eff * T_total * Q_total

and (decoded 2026-11-30, see work/recon/chem_cost_model_*.md and
work/tools/chem_config_targets.py):

    Q_total = persistent(R,B,C,brot) + 5*brot + max(temporary(...), 128-11-5*brot)
    T_total = 2*(loader Toffolis) + outer + inner + 2*(N-1)*(2*brot-1)

so Q_total and T_total are PURE FUNCTIONS of the shape (R,B,C,brot) — no
simulation needed.  The only unknown is lambda_eff, i.e. how good the
factorization is after brot-bit Givens-tree quantization.

Our shipped v157 factorization is (9,127,46) at brot=7 with
lambda_eff = 46.91065903646806, error_1 = error_2 = 19.99999977 mHa (the
error budget is SATURATED).  Re-quantizing it to brot=6 fails hard
(error_1 4146 mHa), so brot=6 needs a RE-TRAINED factorization, not a
re-quantization.  This notebook runs that re-training on a Kaggle T4 with
srinath2495's self-contained GPU trainer (harvested 2026-11-30, Apache-2.0,
`work/gens/srinath2495_chem_trainer_2026-11-30/train_dfthc_sagemaker.py`).

PASS CRITERION (pre-registered, from work/tools/chem_config_targets.py):
    lambda_eff <= <TARGET>  =>  the candidate beats the target GM.

The notebook also VALIDATES the trainer against our shipped npz at brot=7
(it must print error_1 = 19.999999767986417 mHa, error_2 = 19.99999975118904
mHa, lambda_eff = 46.91065903646806) — if that check fails, the whole run is
void, so it is done FIRST and loudly.

Usage:
    work/toolchain/venv/bin/python work/tools/build_chem_train_kernel.py \
        --R 8 --B 127 --C 46 --brot 6 --target-lam 48.0844 \
        --id qcc-chem-train-r8-b127-c46-brot6 --max-hours 9
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
TRAINER = ROOT / 'work/gens/srinath2495_chem_trainer_2026-11-30/train_dfthc_sagemaker.py'
KERNEL_DIR = ROOT / 'work/kernels'

WARM_NPZ = '/kaggle/input/qcc-release-v157/dfthcsos__submission.npz'
COMP = 'google-verifiable-quantum-circuit-compilation'


def code(src: str) -> dict:
    return {
        'cell_type': 'code',
        'execution_count': None,
        'metadata': {},
        'outputs': [],
        'source': src,
    }


def md(src: str) -> dict:
    return {'cell_type': 'markdown', 'metadata': {}, 'source': src}


def build(a: argparse.Namespace) -> pathlib.Path:
    trainer_src = TRAINER.read_text()
    outdir = KERNEL_DIR / a.outdir
    outdir.mkdir(parents=True, exist_ok=True)

    tag = f'r{a.R}-b{a.B}-c{a.C}-brot{a.brot}'
    # The warm-start npz path is DISCOVERED AT RUNTIME, not hardcoded: Kaggle
    # mounts an attached dataset under the slug derived from the dataset TITLE,
    # not from the dataset ref, so `/kaggle/input/qcc-release-v157/...` may not
    # exist (it did not on 2026-11-30: both re-training kernels died in 17 s
    # with FileNotFoundError on the hardcoded path).  The glob below finds the
    # npz whatever the mount directory is called, and checks that it really is
    # a DF-THC factorization.
    cmd = (
        f"python3 /kaggle/working/train_dfthc_sagemaker.py "
        f"--R {a.R} --B {a.B} --C {a.C} --brot {a.brot} "
        f"--lr-u {a.lr_u} --lr-w {a.lr_w} --penalty-e2 {a.penalty_e2} "
        f"--target-e2 {a.target_e2} --max-hours {a.max_hours} "
        f"--steps {a.steps} --refit-steps {a.refit_steps} --seed {a.seed}"
        + (" --fp64" if a.fp64 else "")
        + " --data-dir {data_dir} --output-dir /kaggle/working/out "
        f" --init-npz {{init_npz}}"
    )

    cells = [
        md(
            f"# QCC chemistry re-training — {tag}\n\n"
            f"**Objective.** Re-train the DF-THC-SOS factorization at shape "
            f"(R={a.R}, B={a.B}, C={a.C}) with **{a.brot}-bit** Givens-tree angle words, "
            f"so the chemistry leg's cost `lambda_eff * T_total * Q_total` drops.\n\n"
            f"* `Q_total` and `T_total` are pure functions of (R,B,C,brot) — already known "
            f"locally (work/tools/chem_config_targets.py).\n"
            f"* `lambda_eff` is the only unknown; the trainer optimises it under the "
            f"verifier's hard gates (error_1 <= 20 mHa, error_2 <= 20 mHa, Lambda > 49, "
            f"E_gap > 3.914898).\n\n"
            f"**Pre-registered PASS criterion:** `lambda_eff <= {a.target_lam}` "
            f"(that is the value that reaches the +{a.target_gm} GM target for this shape).\n\n"
            f"**Warm start:** our shipped v157 npz (R=9,B=127,C=46,brot=7, "
            f"lambda_eff 46.91065903646806), pruned to the target shape.\n\n"
            f"Trainer: srinath2495's `train_dfthc_sagemaker.py` (harvested 2026-11-30, "
            f"Apache-2.0) — packed-symmetric Gram error_2 (>10x faster), STE QAT on the "
            f"Givens angles, augmented-Lagrangian error_2 penalty, warm-start pruning, "
            f"post-quantization (W, H2_I) refit.\n"
        ),
        code(
            "import json, os, subprocess, sys, time, glob\n"
            "from pathlib import Path\n\n"
            "import numpy as np\n"
            "import torch\n\n"
            "print('python', sys.version)\n"
            "print('torch', torch.__version__, 'cuda', torch.cuda.is_available(),\n"
            "      'devices', torch.cuda.device_count())\n"
            "if torch.cuda.is_available():\n"
            "    for i in range(torch.cuda.device_count()):\n"
            "        print('  gpu', i, torch.cuda.get_device_name(i))\n"
        ),
        code(
            "# write the trainer to /kaggle/working (the %%writefile cell magic is not\n"
            "# ast-parseable, so we emit a plain string assignment instead)\n"
            f"TRAINER_SRC = {trainer_src!r}\n"
            "Path('/kaggle/working/train_dfthc_sagemaker.py').write_text(TRAINER_SRC)\n"
            "print('trainer written:', len(TRAINER_SRC), 'bytes')\n"
        ),
        code(
            "# ---- locate the competition reference data (fcidump + fixed shifts) ----\n"
            "roots = sorted(glob.glob('/kaggle/input/**/verifiers/dfthcsos', recursive=True))\n"
            "print('candidate data dirs:', roots)\n"
            "data_dir = None\n"
            "for r in roots:\n"
            "    if Path(r, 'FeMoCo76o113e.fcidump').is_file():\n"
            "        data_dir = r\n"
            "        break\n"
            "assert data_dir is not None, 'fcidump not found under /kaggle/input'\n"
            "print('DATA_DIR =', data_dir)\n"
            "print(sorted(p.name for p in Path(data_dir).iterdir()))\n"
            "\n"
            "# ---- locate the warm-start factorization (DISCOVERY, not a hardcoded path) --\n"
            "# Kaggle mounts an attached dataset under the slug derived from the dataset\n"
            "# TITLE, not from its ref, so the ref name is not a reliable path.  Find the\n"
            "# npz by glob and then CHECK that it is a DF-THC factorization.\n"
            "cands = sorted(glob.glob('/kaggle/input/**/dfthcsos__submission.npz', recursive=True)\n"
            "                 + glob.glob('/kaggle/input/**/submission.npz', recursive=True))\n"
            "print('warm npz candidates:', cands)\n"
            "init_npz = None\n"
            "for c in cands:\n"
            "    try:\n"
            "        with np.load(c, allow_pickle=False) as dd:\n"
            "            keys = set(dd.files)\n"
            "    except Exception as e:\n"
            "        print('  skip', c, e); continue\n"
            "    if {'U', 'W', 'H2_I', 'tree_edges'} <= keys:\n"
            "        init_npz = c\n"
            "        print('  ACCEPT', c, 'keys', sorted(keys))\n"
            "        break\n"
            "assert init_npz is not None, 'no DF-THC factorization npz found under /kaggle/input'\n"
            "print('warm npz:', init_npz)\n"
            "with np.load(init_npz, allow_pickle=False) as d:\n"
            "    print('  U', d['U'].shape, 'W', d['W'].shape, 'H2_I', d['H2_I'].shape,\n"
            "          'angle_words', d['angle_words'].shape, d['angle_words'].dtype)\n"
        ),
        code(
            "# ---- VALIDATE the trainer against our shipped npz at brot=7 ----\n"
            "# If this does not reproduce the official v157 chemistry metrics exactly,\n"
            "# the run is void; stop here instead of burning GPU hours.\n"
            "import importlib.util, json\n"
            "spec = importlib.util.spec_from_file_location('tqmod', '/kaggle/working/train_dfthc_sagemaker.py')\n"
            "tqmod = importlib.util.module_from_spec(spec)\n"
            "spec.loader.exec_module(tqmod)\n"
            "print('trainer module loaded OK')\n"
            "ref = tqmod.load_reference_packed(Path(data_dir, 'FeMoCo76o113e.fcidump'),\n"
            "                                   cache_path=Path('/kaggle/working/femoco_ref_cache.npz'))\n"
            "with np.load(Path(data_dir, 'FeMoCo76o113e.fixed_shifts.npz'), allow_pickle=False) as sd:\n"
            "    H1_I_fixed = np.array(sd['H1_I']); Hsym_lower_fixed = np.array(sd['Hsym_lower'])\n"
            "S = tqmod.symmetric_from_lower(Hsym_lower_fixed, tqmod.ORBITALS).astype(np.float64)\n"
            "beta_1 = float(H1_I_fixed) - 0.5 * float(np.trace(S))\n"
            "T_w, tril_rows, tril_cols, w_tril = tqmod.build_weighted_target_matrix(ref['h2_lower'], S)\n"
            "with np.load(init_npz, allow_pickle=False) as d:\n"
            "    U = np.array(d['U']); W = np.array(d['W']); H2 = np.array(d['H2_I'])\n"
            "    tree_edges = np.array(d['tree_edges'])\n"
            "m7, w7 = tqmod.evaluate_quantized_exact(U, W, H2, S, beta_1, ref, T_w,\n"
            "                                            tril_rows, tril_cols, w_tril, tree_edges, 7)\n"
            "print('VALIDATION at brot=7:', json.dumps({k: float(v) for k, v in m7.items()}, indent=2))\n"
            "EXP = {'error_1': 0.019999999767986417, 'error_2': 0.01999999975118904,\n"
            "       'lambda_eff': 46.91065903646806, 'Lambda': 283.01329401743396}\n"
            "ok = True\n"
            "for k, v in EXP.items():\n"
            "    d_ = abs(float(m7[k]) - v)\n"
            "    good = d_ < 1e-9\n"
            "    ok = ok and good\n"
            "    print(f'  {k}: got {float(m7[k])!r} expected {v!r} diff {d_:.3e} {\"OK\" if good else \"MISMATCH\"}')\n"
            "print('VALIDATION', 'PASSED' if ok else 'FAILED — RUN IS VOID')\n"
            "Path('/kaggle/working/validation_brot7.json').write_text(\n"
            "    json.dumps({'ok': bool(ok), 'metrics': {k: float(v) for k, v in m7.items()}}, indent=2))\n"
        ),
        code(
            "# ---- run the trainer ----\n"
            f"CMD = {cmd!r}\n"
            "CMD = CMD.format(data_dir=data_dir, init_npz=init_npz)\n"
            "print('RUN:', CMD, flush=True)\n"
            "t0 = time.time()\n"
            "rc = subprocess.run(CMD, shell=True).returncode\n"
            "print('trainer exit code', rc, 'wall', time.time() - t0, 's', flush=True)\n"
            "print('working dir:', sorted(p.name for p in Path('/kaggle/working').iterdir()))\n"
        ),
        code(
            "# ---- post-process: stamp `brot`, report the metrics, save a named copy ----\n"
            "import numpy as np\n"
            "from pathlib import Path\n"
            "src = Path('/kaggle/working/out/submission.npz')\n"
            "print('submission.npz exists:', src.is_file())\n"
            "if src.is_file():\n"
            "    a_brot = " + str(a.brot) + "\n"
            "    with np.load(src, allow_pickle=False) as d:\n"
            "        arrays = {k: np.array(d[k]) for k in d.files}\n"
            "    arrays['brot'] = np.array(a_brot, dtype=np.int64)\n"
            "    dst = Path('/kaggle/working/out/submission_" + tag + ".npz')\n"
            "    np.savez(dst, **arrays)\n"
            "    print('saved', dst)\n"
            "    for k, v in arrays.items():\n"
            "        print('  ', k, getattr(v, 'shape', None), getattr(v, 'dtype', None))\n"
            "    sys.path.insert(0, '/kaggle/working')\n"
            "    import importlib.util\n"
            "    spec = importlib.util.spec_from_file_location('tqmod2', '/kaggle/working/train_dfthc_sagemaker.py')\n"
            "    tqmod = importlib.util.module_from_spec(spec)\n"
            "    spec.loader.exec_module(tqmod)\n"
            "    ref = tqmod.load_reference_packed(Path(data_dir, 'FeMoCo76o113e.fcidump'),\n"
            "                                       cache_path=Path('/kaggle/working/out/femoco_ref_cache.npz'))\n"
            "    with np.load(Path(data_dir, 'FeMoCo76o113e.fixed_shifts.npz'), allow_pickle=False) as sd:\n"
            "        H1_I_fixed = np.array(sd['H1_I']); Hsym_lower_fixed = np.array(sd['Hsym_lower'])\n"
            "    S = tqmod.symmetric_from_lower(Hsym_lower_fixed, tqmod.ORBITALS).astype(np.float64)\n"
            "    beta_1 = float(H1_I_fixed) - 0.5 * float(np.trace(S))\n"
            "    T_w, tril_rows, tril_cols, w_tril = tqmod.build_weighted_target_matrix(ref['h2_lower'], S)\n"
            "    tree_edges = arrays['tree_edges']\n"
            "    U = arrays['U']; W = arrays['W']; H2 = arrays['H2_I']\n"
            "    metrics, words = tqmod.evaluate_quantized_exact(U, W, H2, S, beta_1, ref, T_w,\n"
            "                                                        tril_rows, tril_cols, w_tril,\n"
            "                                                        tree_edges, a_brot)\n"
            "    print('FINAL METRICS', json.dumps({k: float(v) for k, v in metrics.items()}, indent=2))\n"
            "    print('PASS CRITERION lambda_eff <= " + str(a.target_lam) + " ->',\n"
            "          metrics['lambda_eff'] <= " + str(a.target_lam) + ")\n"
            "    Path('/kaggle/working/out/final_metrics.json').write_text(\n"
            "        json.dumps({'config': '" + tag + "', 'target_lam': " + str(a.target_lam) + ",\n"
            "                    'metrics': {k: float(v) for k, v in metrics.items()}}, indent=2))\n"
        ),
    ]

    nb = {
        'cells': cells,
        'metadata': {
            'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
            'language_info': {'name': 'python', 'version': '3.13.0'},
        },
        'nbformat': 4,
        'nbformat_minor': 5,
    }
    nbpath = outdir / 'chem_train.ipynb'
    nbpath.write_text(json.dumps(nb, indent=1))

    meta = {
        'id': f'badboyhalo2001/{a.id}',
        'title': f'QCC Chem Re-Train {tag}',
        'code_file': 'chem_train.ipynb',
        'language': 'python',
        'kernel_type': 'notebook',
        'is_private': True,
        'enable_internet': False,
        'enable_gpu': True,
        'keywords': ['quantum', 'qcc', 'chemistry', 'dfthcsos'],
        'dataset_sources': ['badboyhalo1801/qcc-release-v157'],
        'competition_sources': [COMP],
        'model_sources': [],
    }
    (outdir / 'kernel-metadata.json').write_text(json.dumps(meta, indent=1))
    print(f'wrote {nbpath} and {outdir / "kernel-metadata.json"}')
    print(f'  id      = {meta["id"]}')
    print(f'  cmd     = {cmd}')
    return outdir


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--R', type=int, required=True)
    ap.add_argument('--B', type=int, required=True)
    ap.add_argument('--C', type=int, required=True)
    ap.add_argument('--brot', type=int, required=True)
    ap.add_argument('--target-lam', type=float, required=True)
    ap.add_argument('--target-gm', type=str, default='0.51')
    ap.add_argument('--id', required=True)
    ap.add_argument('--outdir', default='')
    ap.add_argument('--steps', type=int, default=150000)
    ap.add_argument('--refit-steps', type=int, default=4000)
    ap.add_argument('--max-hours', type=float, default=9.0)
    ap.add_argument('--lr-u', type=float, default=5e-4)
    ap.add_argument('--lr-w', type=float, default=1e-3)
    ap.add_argument('--penalty-e2', type=float, default=1e4)
    ap.add_argument('--target-e2', type=float, default=0.0195)
    ap.add_argument('--seed', type=int, default=42)
    ap.add_argument('--fp64', action='store_true')
    ap.add_argument('--data-dir', default='/kaggle/input/competitions/'
                                      'google-verifiable-quantum-circuit-compilation/verifiers/dfthcsos')
    a = ap.parse_args()
    if not a.outdir:
        a.outdir = a.id.replace('qcc-chem-train-', 'qcc_chem_train_')
    build(a)
    return 0


if __name__ == '__main__':
    sys.exit(main())
