#!/usr/bin/env python3
"""dream_rsi.py — DREAM-RSI replay-based exploration-policy improvement.

Ported from Zheng et al. 2609.14858v2 ("Dream-RSI: Recursive Self-Improvement
through Evolving Worlds"), section 3 and Eq. (1).  The paper's insight: a
completed discovery history is a replay simulator.  A candidate exploration
policy can be evaluated offline by tracing a different path through the
RECORDED outcomes, with no expensive online rollout, then the best policy is
redeployed online.  The paper reports harness score 0.7247 -> 0.8090 and
2.43x/1.79x fewer discovery calls on kernel tasks.

Our adaptation (differences are deliberate and documented):
* Our evo.sqlite3 records parent_id=NULL for every candidate, i.e. the realized
  history is a flat ordered attempt pool, not an explicit parent-child tree.
  A replay world is therefore the per-leg attempt chain in recorded `id` order
  (the same recorded parent->child order the paper replays).  Each node's score
  comes from the recorded evaluation ladder, never recomputed.
* Our three leg scores are COSTS (lower is better, GM uses REF/cost).  Quality
  is normalised as (worst - cost)/(worst - best) clipped to [0, 1] per world,
  so higher quality = cheaper circuit, matching the paper's "larger better".
* The budget sweep uses rho in {0, .25, .5, .75, 1} exactly as in the paper;
  rho sets the replay round budget B_i*rho.  Replay objective (Eq. 1):
      V_i = (1/B_i) sum_j (a_j - a_{j-1})(B_i - n_j) - lambda * mean_rho(k/n)
  where (n_j, a_j) is the nondominated quality-cost frontier and k/n is the
  sequential-rounds-per-call ratio (parallelism penalty).
* Policy candidates are deterministic mutations of the deployed policy (no LLM
  call): ordering key, branch bias, batch width W, stagnation stop.  The
  current policy is ALWAYS included, so selection is never worse on replay.

Artifacts (all durable, no external side effects in dry mode):
  work/recon/dream_rsi.md                 ranked policy digest (every wake)
  work/evo/replay_worlds.json             replay-world fingerprints + sizes
  work/evo/replay_policy.json             deployed policy (--apply only)
  work/evo/replay_history.jsonl           append-only selection history

Usage:
  python3 harness/dream_rsi.py                    # replay + digest, no deploy
  python3 harness/dream_rsi.py --apply            # also deploy policy JSON
  python3 harness/dream_rsi.py --max-nodes 300    # bound replay world size
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import pathlib
import sqlite3

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
DB = ROOT / 'work/evo/evo.sqlite3'
DIGEST = ROOT / 'work/recon/dream_rsi.md'
WORLDS = ROOT / 'work/evo/replay_worlds.json'
POLICY = ROOT / 'work/evo/replay_policy.json'
HISTORY = ROOT / 'work/evo/replay_history.jsonl'
LEGS = ('invsqrt', 'chemistry', 'dqi')
RHOS = (0.0, 0.25, 0.5, 0.75, 1.0)
DEFAULT_LAMBDA = 0.1                      # paper's parallelism-penalty weight

# The deployed policy is a small, auditable JSON object.  evo_worker.claim()
# reads it with a fail-safe fallback to the pre-Dream-RSI source-first FIFO.
BASE_POLICY = {
    'order': 'source_first',       # source-intake first, then recorded order
    'branch_bias': 0.0,            # 0 = continue chains, 1 = open new branches
    'batch': 2,                    # parallel workers W (replay only)
    'stagnation': 10,              # stop after N non-improving revealed nodes
    'version': 0,
}
ORDERS = ('source_first', 'recorded', 'best_first', 'worst_first',
          'diverse', 'recent_scored')


def utc() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')


def load_worlds(db_path: pathlib.Path, max_nodes: int) -> list[dict]:
    """Build replay worlds from recorded per-leg attempt chains.

    A world node = one candidate with its FINAL recorded score (or the best
    model score when no official score exists).  `cost` is the number of
    recorded evaluations (agent-call proxy).  Nodes are ordered by id, i.e.
    the realized order in which the campaign explored them.
    """
    if not db_path.exists():
        return []
    con = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
    con.row_factory = sqlite3.Row
    worlds = []
    try:
        for leg in LEGS:
            rows = con.execute(
                'SELECT c.id, c.mechanism, c.island, c.score, c.score_model, '
                'c.status, c.created, '
                '(SELECT COUNT(*) FROM evaluations e WHERE e.candidate_id=c.id) AS neval '
                'FROM candidates c WHERE c.leg=? ORDER BY c.id', (leg,)).fetchall()
            nodes = []
            for r in rows:
                cost = float(r['score'] if r['score'] is not None
                             else r['score_model'] if r['score_model'] is not None else 0.0)
                nodes.append({'id': int(r['id']), 'mechanism': r['mechanism'],
                              'island': r['island'], 'score': cost,
                              'neval': int(r['neval']), 'status': r['status']})
            if len(nodes) < 2:
                continue
            # bound replay cost; keep the most recent realized attempts
            nodes = nodes[-max_nodes:]
            lo = min(n['score'] for n in nodes)
            hi = max(n['score'] for n in nodes)
            span = hi - lo if hi > lo else 1.0
            for n in nodes:                       # cost -> quality (higher better)
                n['quality'] = max(0.0, min(1.0, (hi - n['score']) / span))
            worlds.append({'leg': leg, 'nodes': nodes, 'B': len(nodes),
                           'best_score': lo, 'worst_score': hi,
                           'sha12': hashlib.sha256(
                               json.dumps([n['id'] for n in nodes]).encode()).hexdigest()[:12]})
    finally:
        con.close()
    return worlds


def order_nodes(world: dict, policy: dict) -> list[dict]:
    """Deterministic exploration ordering for one replay world."""
    nodes = list(world['nodes'])
    key = policy['order']
    if key == 'recorded':
        return nodes
    if key == 'best_first':
        return sorted(nodes, key=lambda n: (-n['quality'], n['id']))
    if key == 'worst_first':
        return sorted(nodes, key=lambda n: (n['quality'], n['id']))
    if key == 'recent_scored':
        return sorted(nodes, key=lambda n: (n['score'] == 0.0, -n['id']))
    if key == 'source_first':
        return sorted(nodes, key=lambda n: (n['mechanism'] != 'source-intake', n['id']))
    if key == 'diverse':
        # branch bias: prefer unseen mechanisms/islands, then recorded order
        seen: set[str] = set()
        out = []
        for n in nodes:
            tag = n['mechanism'] or n['island'] or '-'
            if tag in seen and policy['branch_bias'] < 0.5:
                continue
            seen.add(tag)
            out.append(n)
        return out
    return nodes


def replay(world: dict, policy: dict, rho: float, lam: float) -> dict:
    """One deterministic replay of a policy on a recorded world (paper Eq. 1)."""
    B = world['B']
    ordered = order_nodes(world, policy)
    W = max(1, int(policy['batch']))
    max_calls = max(1, int(round(rho * B))) if rho > 0 else 1
    revealed: list[dict] = []
    rounds = 0
    stagnation = 0
    best_q = 0.0
    for i in range(0, min(len(ordered), max_calls * W), W):
        batch = ordered[i:i + W]
        prev_best = best_q
        revealed.extend(batch)
        best_q = max(best_q, max(n['quality'] for n in batch))
        rounds += 1
        stagnation = 0 if best_q > prev_best else stagnation + 1
        if stagnation >= policy['stagnation'] and policy['stagnation'] > 0:
            break
        if len(revealed) >= max_calls:
            break
    n = len(revealed)
    if n == 0:
        return {'n': 0, 'a': 0.0, 'V': -lam}
    # nondominated quality-cost points, ordered by increasing call count
    frontier: list[tuple[int, float]] = []
    cur = 0.0
    for k, node in enumerate(revealed, start=1):
        cur = max(cur, node['quality'])
        if not frontier or cur > frontier[-1][1]:
            frontier.append((k, cur))
        else:
            frontier[-1] = (k, cur)
    prev_a = 0.0
    hv = 0.0
    for n_j, a_j in frontier:
        hv += (a_j - prev_a) * (B - n_j)
        prev_a = a_j
    hv /= B
    par = rounds / n
    return {'n': n, 'a': prev_a, 'V': hv - lam * par, 'rounds': rounds,
            'k_over_n': par}


def evaluate(policy: dict, worlds: list[dict], lam: float) -> dict:
    """Average replay score V^m = (1/t) sum_i V_i^m over all worlds and rhos."""
    per_world = []
    for w in worlds:
        vs = [replay(w, policy, rho, lam)['V'] for rho in RHOS]
        per_world.append(sum(vs) / len(vs))
    return {'V': sum(per_world) / len(per_world) if per_world else 0.0,
            'per_world': [round(v, 6) for v in per_world]}


def mutations(base: dict) -> list[dict]:
    out = [dict(base)]
    for o in ORDERS:
        if o == base['order']:
            continue
        p = dict(base, order=o)
        out.append(p)
    for bias in (0.0, 0.5, 1.0):
        if bias == base['branch_bias']:
            continue
        out.append(dict(base, branch_bias=bias))
    for batch in (1, 2, 4):
        if batch == base['batch']:
            continue
        out.append(dict(base, batch=batch))
    for stop in (0, 3, 10):
        if stop == base['stagnation']:
            continue
        out.append(dict(base, stagnation=stop))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true', help='deploy the selected policy')
    ap.add_argument('--max-nodes', type=int, default=300)
    ap.add_argument('--lambda', dest='lam', type=float, default=DEFAULT_LAMBDA)
    args = ap.parse_args()

    current = json.loads(POLICY.read_text()) if POLICY.exists() else dict(BASE_POLICY)
    current = dict(BASE_POLICY, **{k: v for k, v in current.items() if k in BASE_POLICY})
    worlds = load_worlds(DB, args.max_nodes)
    lines = ['# Dream-RSI replay digest', '',
             f'- generated: {utc()}',
             f'- source: {DB} (read-only), 2609.14858v2 Eq. (1)',
             f'- worlds: {len(worlds)} | max nodes/world: {args.max_nodes} | '
             f'lambda: {args.lam} | rho sweep: {list(RHOS)}',
             '- note: leg scores are costs -> quality=(worst-cost)/(worst-best) clipped [0,1]',
             '']
    if not worlds:
        lines.append('NO REPLAY WORLDS — evo.sqlite3 missing or all legs <2 candidates; '
                     'current policy retained.')
        DIGEST.write_text('\n'.join(lines) + '\n')
        print('\n'.join(lines[-2:]))
        return 0

    WORLDS.write_text(json.dumps([{k: v for k, v in w.items() if k != 'nodes'}
                                  for w in worlds], indent=1))
    candidates = []
    for p in mutations(current):
        r = evaluate(p, worlds, args.lam)
        candidates.append((r['V'], p, r))
    candidates.sort(key=lambda x: (-x[0], str(x[1])))
    best_v, best_p, best_r = candidates[0]
    cur_v = next(r['V'] for v, p, r in candidates if p == current)

    lines += ['## Ranked candidate policies (V = mean replay score, higher better)', '',
              '| rank | order | bias | W | stop | V | vs deployed |',
              '|---|---|---|---|---|---|---|']
    for i, (v, p, _r) in enumerate(candidates[:10], start=1):
        lines.append(f'| {i} | {p["order"]} | {p["branch_bias"]} | {p["batch"]} | '
                     f'{p["stagnation"]} | {v:+.6f} | {v - cur_v:+.6f} |')
    lines += ['', f'deployed: {json.dumps(current, sort_keys=True)} V={cur_v:+.6f}',
              f'selected: {json.dumps(best_p, sort_keys=True)} V={best_v:+.6f}',
              f'world fingerprint(s): {", ".join(w["sha12"] for w in worlds)}', '']

    applied = False
    if args.apply:
        chosen = dict(best_p)
        chosen['version'] = int(current.get('version', 0)) + 1
        chosen['selected_utc'] = utc()
        chosen['replay_V'] = round(best_v, 8)
        chosen['prediction'] = ('Dream-RSI replay predicts this ordering yields '
                                f'V={best_v:.6f}; verify actual yield per 100 calls '
                                'next 24 h in CALIBRATION.md')
        POLICY.write_text(json.dumps(chosen, indent=1, sort_keys=True))
        with HISTORY.open('a') as fh:
            fh.write(json.dumps({'utc': utc(), 'from': current, 'to': chosen,
                                 'cur_V': cur_v, 'best_V': best_v,
                                 'worlds': [w['sha12'] for w in worlds]}) + '\n')
        applied = True
        lines += [f'**APPLIED** -> {POLICY} (version {chosen["version"]})']
    else:
        lines.append('DRY — no policy deployed (pass --apply to deploy).')
    DIGEST.write_text('\n'.join(lines) + '\n')
    print(f'dream_rsi: {len(worlds)} worlds, {len(candidates)} policies, '
          f'deployed V={cur_v:+.6f}, best V={best_v:+.6f}, applied={applied}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
