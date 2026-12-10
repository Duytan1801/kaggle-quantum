#!/usr/bin/env python3
"""evo_seed.py — keep the build lab FED.

WHY
---
On 2026-12-06 the lab was found dead: `qcc-evo@<leg>` services ran every 4 min
and every one logged "queue empty", because `claim()` only takes candidates in
status PROPOSED and the DB held **zero** PROPOSED rows (361 of 417 stuck in
NEEDS_SPEC — that status is a terminal parking lot for intake rows with no
builder, never a work source).  `evo_intake.py` only enqueues when a *public
release* carries circuit bytes, and the frontier is saturated, so nothing flowed.

This is the missing producer. It generates REAL buildable candidates from the
sources we already own and enqueues them as PROPOSED:

  artifact  — retro-score every circuit on disk (our historical trees + the
              public-circuit cache), so the lab measures the whole pool.
  isr       — knob variants for the invsqrt generator (caps / env / stack-env).
  dqi_edit  — placeholder reserved for exact KMX rewrites once a liveness
              analysis identifies reclaimable workspace.

Everything it enqueues is deduped by `E.add` on config_hash, so re-running is
free and idempotent. It never touches submitted bytes.

Usage:
  python3 work/tools/evo_seed.py [--leg invsqrt|chemistry|dqi|all] [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path("/home/bandoc/Downloads/opencode")
sys.path.insert(0, str(ROOT / "work/tools"))
import evo_engine as E  # noqa: E402

# ---------------------------------------------------------------------------
# invsqrt knob surface (work/tools/h30_isr_caps.py --caps / --env / --stack-env)
# These are the knobs the historical SCORED rows used, plus live knobs.
# ---------------------------------------------------------------------------
ISR_BASE = {"S5LEND": "1"}
ISR_VARIANTS = [
    ("baseline_s5lend1", {}, {}, "regression keep"),
    ("s5lend0", {"S5LEND": "0"}, {}, "endpoint"),
    ("fc_xfree", {}, {"FC_XFREE": "1"}, "wire_free"),
    ("fc_relax0", {}, {"FC_RELAX_ALL": "0"}, "wire_free"),
    ("chiacc0", {}, {"CHIACC": "0"}, "h1_acc"),
    ("chiacc29", {}, {"CHIACC": "29"}, "h1_acc"),
    ("c1wide", {}, {"C1WIDE": "1"}, "h1_add"),
    ("c1init", {}, {"C1INIT": " " "1"}, "h1_add"),
    ("c1mix0", {}, {"C1MIX": "0"}, "h1_add"),
    ("c1mixbest0", {}, {"C1MIXBEST": "0"}, "h1_add"),
    ("chiprog8", {}, {"CHIPROG8": "1"}, "h1_acc"),
    ("chimode_plain", {}, {"CHIMODE": "plain"}, "h1_acc"),
    ("fc2_s57", {}, {"FC2_S": "5,7"}, "h1_split"),
    ("caps_h137", {}, {}, "caps"),
    ("caps_h137_div37", {}, {}, "caps"),
    ("keep_r56_j", {}, {}, "divider"),
]

# caps strings for the I39_CAPS variants (documented in h30_isr_caps.py)
CAPS_VARIANTS = {
    "caps_h137": "H1=37",
    "caps_h137_div37": "H1=37,DIV1=37",
}

# ---------------------------------------------------------------------------
# Continuous search: a bounded sample of the knob CROSS-PRODUCT.
#
# WHY sampling rather than the fixed list: the fixed 16 combos are consumed in
# one pass, the queue drains, and the lab starves again (that was the original
# defect — it re-happened at 14:1x when the fixed 24 mutations ran out).
# The seed advances by one every SAMPLE_LEN candidates from an on-disk counter,
# so each producer run emits genuinely new configs, and the numbering stays
# deterministic and replayable.
# ---------------------------------------------------------------------------
# Producer rate. WHY small: the qcc-evo@<leg> worker is a oneshot that the
# qcc-lab timer relaunches every 2 minutes, so with SAMPLE_LEN=20 per axis the
# producer emitted ~40 configs/cycle while a worker drained only 4 (its old
# `--max 4`), and the PROPOSED backlog grew to 475+ where nothing ever ran.
# Keep the per-cycle emit well under what one worker can drain.
SAMPLE_LEN = 6
CAP_VALUES = ["", "H1=36", "H1=37", "H1=38", "H1=38,DIV1=38,DIV2=38,END=38",
              "H1=37,DIV1=37", "H1=37,DIV1=37,DIV2=37", "H1=36,DIV1=36,DIV2=36,END=36"]
BOOL_KNOBS = ["FC_XFREE", "FC_RELAX_ALL", "CHIACC", "C1WIDE", "C1INIT", "C1MIX",
              "C1MIXBEST", "CHIPROG8", "FC2_S"]
BOOL_VALUES = ["1", "0"]
COUNTER = pathlib.Path("/home/bandoc/Downloads/opencode/work/evo/seed_counter")


def _next_seed() -> int:
    """Advancing, on-disk counter: a new slice of the cross-product each run."""
    n = 20261206
    try:
        if COUNTER.exists():
            n = int(COUNTER.read_text().strip() or n)
    except OSError:
        pass
    try:
        COUNTER.parent.mkdir(parents=True, exist_ok=True)
        COUNTER.write_text(str(n + 1))
    except OSError:
        pass
    return n


def infeasible_caps() -> set[str]:
    """Cap strings the lab has already disproved.

    WHY: H1=36 and its variants return
    `AssertionError: no schedule within N temporaries` from the generator's own
    scheduler — structurally infeasible, not a knob miss (verified directly this
    wake with `h30_isr_caps.py --caps H1=36`).  The seeder kept proposing them on
    every run, so most evals were guaranteed failures.

    Detection is structural rather than message-matching: the eval truncates the
    recorded evidence to 400 chars, which cuts off the scheduler message before
    it appears.  So a cap is declared dead when it has >= MIN_DEAD FAILED
    candidates AND zero candidates that produced a scored circuit.
    """
    import sqlite3
    MIN_DEAD = 3
    try:
        con = sqlite3.connect(str(ROOT / "work/evo/evo.sqlite3"))
        con.row_factory = sqlite3.Row
        dead: dict[str, int] = {}
        good: set[str] = set()
        for r in con.execute(
                "SELECT config,status,score_model FROM candidates "
                "WHERE leg='invsqrt' AND status IN ('FAILED','SCORED','BUILT','SEMANTICS_OK')"):
            try:
                caps = json.loads(r["config"]).get("caps") or ""
            except Exception:                                  # noqa: BLE001
                continue
            if r["score_model"] is not None or r["status"] != "FAILED":
                good.add(caps)
            else:
                dead[caps] = dead.get(caps, 0) + 1
        con.close()
    except Exception:                                          # noqa: BLE001
        return set()
    return {c for c, k in dead.items() if k >= MIN_DEAD and c not in good}


# ---------------------------------------------------------------------------
# The cfg-overlay axis: the generator's 116-leaf JSON config, which the env /
# stack-env / I39_CAPS axes never touch.
#
# WHY this matters: `cap` alone is NOT enough to go below 39 qubits.  The emit
# stage schedules each program within `budget = cap - live` temporaries; at
# cap=37 that leaves 1 and the H1 carry program asserts
# "no schedule within 1 temporaries".  So a narrower circuit needs a
# DIFFERENT PROGRAM (fewer temporaries), which is the cfg axis: the carry-in
# widths, the rowopt/sched2 pebbling choices, ep_const/ep_cap.
# This is unexplored space: the lab has only ever run env/stack-env/caps.
# ---------------------------------------------------------------------------
CFG_BUILDER = "isr"


def overlay_configs(n: int = SAMPLE_LEN) -> list[tuple[str, dict]]:
    """Sample the cfg-overlay subspace: cap crossed with program-shape knobs."""
    import random
    rng = random.Random(_next_seed())
    CAPS = [39, 38, 37, 36]
    CIN_BITS = [[9, 8, 7], [7, 8, 9], [8, 7, 9], [8, 9, 7], [7, 9, 8], [9, 7, 8],
                [7, 7, 8], [8, 7, 7], [7, 8, 8], [6, 8, 8], [8, 8, 6]]
    INTS = {
        "narrow": [0, 1],
        "ep_cap": [3, 4, 5, 6],
        "ep_const": [26, 24, 28, 22, 30],
        "fe": [0, 1],
        "nocorr": [0, 1],
        "sched2": [0, 1],
        "_k4fuse": [2, 1, 3],
        "_k4r24u": [1, 0],
        "rowopt": [0, 1],
        "_ch1r23": [0, 1],
        "_ch1r24": [1, 0],
        "_i39n25": [1, 0],
        "_uret": [1, 0],
    }
    out = []
    seen = set()
    for _ in range(600):
        if len(out) >= n:
            break
        ov = {"cap": rng.choice(CAPS)}
        if rng.random() < 0.85:
            ov.setdefault("h1c", {})["cin_bits"] = rng.choice(CIN_BITS)
        for _ in range(rng.randint(1, 4)):
            k = rng.choice(list(INTS))
            v = rng.choice(INTS[k])
            if k in ("_k4fuse",):
                ov[k] = v
            else:
                ov[k] = v
        key = json.dumps(ov, sort_keys=True)
        if key in seen:
            continue
        seen.add(key)
        name = ("seed_ov_cap%d_" % ov["cap"]
                + json.dumps({k: v for k, v in ov.items() if k != "cap"},
                             sort_keys=True, separators=(",", ":"))).replace('"', "")[:88]
        out.append((name, {
            "leg": "invsqrt", "builder": "isr",
            "source": "work/gens/q2026_v154/isr",
            "env": {"S5LEND": "1"},
            "cfg_overlay": key,
            "timeout": 2400,
        }))
    return out


def mutate_configs(n: int = SAMPLE_LEN) -> list[tuple[str, dict]]:
    import random
    rng = random.Random(_next_seed())
    dead = infeasible_caps()
    live_caps = [c for c in CAP_VALUES if c not in dead] or CAP_VALUES
    out = []
    seen = set()
    for _ in range(400):
        if len(out) >= n:
            break
        caps = rng.choice(live_caps)
        knobs = {}
        for _ in range(rng.randint(1, 3)):
            knobs[rng.choice(BOOL_KNOBS)] = rng.choice(BOOL_VALUES)
        env = {"S5LEND": rng.choice(["1", "0"])}
        key = json.dumps([caps, knobs, env], sort_keys=True)
        if key in seen:
            continue
        seen.add(key)
        name = ("seed_mx_" + json.dumps([caps, knobs, env], sort_keys=True,
                                        separators=(",", ":"))).replace('"', "")[:80]
        out.append((name, {
            "leg": "invsqrt", "builder": "isr",
            "source": "work/gens/q2026_v154/isr",
            "env": env, "stack_env": knobs, "caps": caps, "timeout": 2400,
        }))
    return out


def isr_configs() -> list[tuple[str, dict]]:
    out = []
    for name, env, stack, mech in ISR_VARIANTS:
        cfg = {
            "leg": "invsqrt",
            "builder": "isr",
            "source": "work/gens/q2026_v154/isr",
            "env": {**ISR_BASE, **env},
            "stack_env": dict(stack),
            "caps": CAPS_VARIANTS.get(name, ""),
            "timeout": 2400,
        }
        if name == "keep_r56_j":
            cfg["keep_r56"] = True
            cfg["stack_env"] = {"R56_LEV": "J"}
        out.append((f"seed_{name}", cfg))
    return out


def artifact_configs() -> list[tuple[str, dict]]:
    """Every circuit we own, for retro-scoring by the lab."""
    out = []
    seen: set[tuple[str, str]] = set()
    for kmb in sorted(ROOT.glob("work/trees/*/[a-z]*.kmb")):
        if kmb.name in ("dqi.kmb", "submission.npz"):
            pass
        leg = "dqi" if kmb.name == "dqi.kmb" else (
            "chemistry" if "angle" in kmb.name else "invsqrt")
        key = (leg, kmb.name)
        rel = str(kmb.relative_to(ROOT))
        if (leg, rel) in seen:
            continue
        seen.add((leg, rel))
        out.append((f"artifact_{leg}_{kmb.parent.name}_{leg}_{kmb.stem}",
                    {"builder": "artifact", "leg": leg, "kmb": rel}))
    # the public circuit cache (manwithacat dataset)
    for kmb in sorted((ROOT / "work/harvest/cache").glob("**/*.kmb")):
        rel = str(kmb.relative_to(ROOT))
        leg = "dqi" if "/dqi/" in rel else (
            "chemistry" if "angle" in kmb.name else "invsqrt")
        name = f"artifact_pub_{kmb.stem}"
        if any(n == name for n, _ in out):
            continue
        out.append((name, {"builder": "artifact", "leg": leg, "kmb": rel}))
    return out


# ---------------------------------------------------------------------------
# 2026-12-08: source-repo intake.  `need_search.py --source` writes GitHub
# generator/evaluator leads into work/recon/need_search_*.md; this turns those
# leads into lab candidates so a discovered mechanism gets PRICED instead of
# just noted.  A curated on-lane repo is always included (the one that was found
# a week late); dynamic leads are strongly filtered and capped so a generic
# web search cannot flood the queue with unrelated code.
# ---------------------------------------------------------------------------
SOURCE_REPOS = [
    ("andigu/uncompute", "dqi", "dqi-reed-solomon",
     "arXiv 2610.22367: 12x BM decoder gain, generator + op stream + evaluator"),
    # Surfaced by the new --source channel on 2026-12-08; named DQI generator /
    # circuit repos that no earlier sensor could see. Price their own numbers.
    ("lfd/dqi-kit", "dqi", "",
     "named DQI generator kit surfaced by need_search --source"),
    ("francescsabater/towards_dqi", "dqi", "",
     "DQI circuit source surfaced by need_search --source"),
    ("BankNatchapol/DQI-Circuit", "dqi", "",
     "DQI circuit source surfaced by need_search --source"),
]
SOURCE_STRONG = re.compile(
    r'\b(uncompute|evaluator|generator|quantum|reversible|decoder|toffoli|'
    r'berlekamp|reed.?solomon|dqi|ancilla)\b', re.I)


def source_configs(max_dynamic: int = 4) -> list[tuple[str, dict]]:
    out = []
    for ref, leg, task, why in SOURCE_REPOS:
        out.append((f"source_{ref.replace('/', '_')}", {
            "builder": "source", "leg": leg,
            "repo": f"https://github.com/{ref}", "task": task,
            "mechanism": "source-intake", "why": why, "timeout": 600,
        }))
    seen = {r for r, _, _, _ in SOURCE_REPOS}
    # A web-index hit is a lead, not a repo: need_search.py validates GitHub
    # refs against the live API and records dead ones here.  Never enqueue a
    # ref that was measured 404 (e.g. the stale `qarena-ai/rslocator` hit).
    stale: set[str] = set()
    vf = ROOT / 'work/recon/github_repo_validity.json'
    if vf.exists():
        try:
            stale = {k for k, v in json.loads(vf.read_text()).items()
                     if v.get('ok') is False}
        except Exception:                               # noqa: BLE001
            pass
    ranked: list[tuple[int, str, str]] = []          # (score, ref, line)
    for md in sorted((ROOT / 'work/recon').glob('need_search_*.md')):
        txt = md.read_text(errors='replace')
        if '## Source repos' not in txt:
            continue
        section = txt.split('## Source repos', 1)[1].split('\n## ', 1)[0]
        for line in section.splitlines():
            if not line.startswith('* ['):
                continue
            m = re.search(r'github\.com/([^/]+)/([^/\s)]+)', line)
            if not m:
                continue
            ref = f'{m.group(1)}/{m.group(2)}'
            if ref in seen or ref.lower().startswith('topics/'):
                continue
            if ref.lower() in stale:
                continue
            if not SOURCE_STRONG.search(line):
                continue
            seen.add(ref)
            # Rank: a named generator/evaluator/DQI repo outranks a generic
            # Reed-Solomon C library.  Otherwise the first need-search file
            # consumes all slots with low-value leads.
            score = sum(3 for k in ('uncompute', 'evaluator', 'generator',
                                    'dqi', 'berlekamp', 'verifiable-quantum')
                        if k in (ref + ' ' + line).lower())
            score += sum(1 for k in ('reed', 'decoder', 'quantum', 'toffoli',
                                     'circuit', 'compilation')
                         if k in (ref + ' ' + line).lower())
            ranked.append((score, ref, line))
    ranked.sort(key=lambda t: (-t[0], t[1]))
    for score, ref, line in ranked[:max_dynamic]:
        # Workers claim concrete legs only: leg='all' is NEVER claimed and sits
        # PROPOSED forever (the "busy idle" defect).  Default to dqi, the only
        # priced gap-spanning lane.
        leg = ('invsqrt' if re.search(r'invsqrt|sqrt|inverse', line, re.I)
               else 'chemistry' if re.search(r'chem|femo|hhl', line, re.I)
               else 'dqi')
        out.append((f"source_{ref.replace('/', '_')}", {
            "builder": "source", "leg": leg,
            "repo": f"https://github.com/{ref}", "task": "",
            "mechanism": "source-intake", "timeout": 600,
            "relevance": score,
        }))
    return out


def dqi_gen_configs() -> list[tuple[str, dict]]:
    """The five generator variants, as measured build candidates (2026-12-08).

    ACTIVE_BUILD's blocker ("no in-place decoder source / no KMX assembler")
    is closed: the public Apache-2.0 generator is durable and reproducible
    (`work/gens/b05204047elias_dqi_889q_generator`).  Each variant is a
    measured (Q, static Toffoli) point on the family's Q/T surface, and the
    builder (`dqi_gen`) is the path any future source edit will take.
    """
    out = []
    for variant in ("integration_v4", "integration_v5", "integration_v5b",
                    "integration_v6", "integration_v7"):
        out.append((f"dqigen_{variant}", {
            "builder": "dqi_gen", "leg": "dqi", "variant": variant,
            "mechanism": "source-intake",
            "why": "public generator variant, measured for the Q/T surface",
            "timeout": 2400,
        }))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--leg", default="all",
                    choices=["invsqrt", "chemistry", "dqi", "all"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    con = E.connect()
    E.init_db(con)
    created = skipped = 0
    new = []

    # ANTI-BUSY-IDLE (2026-12-08): the invsqrt knob space was closed by 626
    # probed circuits, but this producer emitted 6 more configs every 2 min,
    # building a 743-row backlog that the FIFO worker ground through forever
    # while real mechanism candidates starved.  Cap the backlog per leg; NEW
    # mechanisms (source-intake) are exempt so a fresh discovery always runs.
    MAX_BACKLOG = 30
    backlog = {}
    for leg_name in ("invsqrt", "chemistry", "dqi"):
        backlog[leg_name] = con.execute(
            "SELECT count(*) FROM candidates WHERE leg=? AND status='PROPOSED'",
            (leg_name,)).fetchone()[0]

    gen = []
    if a.leg in ("invsqrt", "all"):
        gen += isr_configs()
        gen += mutate_configs()
        gen += overlay_configs()
    if a.leg in ("dqi", "chemistry", "all"):
        gen += artifact_configs()
    # Source-repo intake is cross-leg (the discovered repo may be invsqrt or
    # chemistry too); enqueue it on every producer run for every leg choice.
    gen += [c for c in source_configs() if a.leg in ("all", c[1].get("leg", "all"))]
    if a.leg in ("dqi", "all"):
        gen += dqi_gen_configs()

    for name, cfg in gen:
        leg = cfg.get("leg") or a.leg
        mech = cfg.get("mechanism", "seed")
        if mech != "source-intake" and backlog.get(leg, 0) >= MAX_BACKLOG:
            skipped += 1
            continue
        if a.dry_run:
            print(f"  would enqueue {leg:10s} {name}")
            continue
        cid, made = E.add(leg, name, cfg, mechanism=mech)
        if made and mech != "source-intake":
            backlog[leg] = backlog.get(leg, 0) + 1
        if made:
            created += 1
            new.append((cid, leg, name))
        else:
            skipped += 1

    con.commit()
    print(f"evo_seed: {created} PROPOSED, {skipped} already known (dedup on config_hash)")
    for cid, leg, name in new[:40]:
        print(f"  c{cid:04d} {leg:10s} {name}")
    if len(new) > 40:
        print(f"  ... {len(new) - 40} more")

    by = {}
    for leg in ("invsqrt", "chemistry", "dqi"):
        n = con.execute(
            "SELECT count(*) FROM candidates WHERE leg=? AND status='PROPOSED'",
            (leg,)).fetchone()[0]
        by[leg] = n
    print("queue depth now:", by)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())