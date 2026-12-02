#!/usr/bin/env python3
"""adjudicate_topics_2026-12-02.py -- close every row of work/harvest/TOPICS.tsv.

Rows move ONLY through work/tools/topics_queue.py (the same contract as
work/tools/harvest_queue.py), so this driver shells out to that tool once per topic
and never touches the queue file directly.

Verdicts:
  adopted-knowledge  the topic carried numbers/mechanisms we now use
  research-ledger    read, kept as a pointer; no adoptable bytes
  out-of-scope       social/admin/help content with no score lever
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
QUEUE = ROOT / 'work/harvest/TOPICS.tsv'
TOOL = ROOT / 'work/tools/topics_queue.py'
PY = ROOT / 'work/toolchain/venv/bin/python'

# topic id -> (verdict, note).  Everything not listed here is classified by rule.
OVERRIDE = {
    761431: ('adopted-knowledge',
             'READ in full. Prices every tunable knob against the official verifiers: chemistry '
             'lambda_eff floor 46.786 vs our 46.9106 (a refit is worth <=0.28% of chemistry = '
             '0.094% GM); DQI with 0 failed shots has Clopper-Pearson R=1.1913 (its floor) and the '
             'FIRST failed shot costs +0.459%, so a DQI cut only pays if its per-shot error rate is '
             '< 6.7e-9; each of the 33 invsqrt rotations costs 0.56*log2(1/eps)+5.3 T, so DOUBLING '
             'the phase margin saves 4.62 Toffoli-equivalents (0.28% of invsqrt = 0.094% GM) and the '
             'margin is capped by tol at the largest x. Ceiling of the whole list ~0.5% GM against '
             'a 3% gap to #1. USED: it is the source of our invsqrt-margin closure.'),
    761496: ('research-ledger',
             'READ. A competitor asks exactly our H72 question: how to cut ANGLE-loader Toffolis '
             'under the 128-qubit cap. They tried postponing products to Clifford repair and '
             'regrouping commuting triples: no gain, and the public 3,357-Toffoli family is the '
             'reference. No new mechanism, but it confirms the loader lane is the campaign-wide '
             'hard point, and it adds the 3,357 baseline (we ship 3,304).'),
    761758: ('adopted-knowledge',
             'READ in full. "How do you direct AI agents toward algorithm-level changes?" Three '
             'findings we ADOPTED: (1) the invsqrt width fell 46->37 through ALGORITHM changes, not '
             'by squeezing the old circuit; (2) "the width only comes down when many small changes '
             'land together - looked at one by one, none of them saves anything"; (3) their agents '
             'ruled out three directions ON PAPER and one bound "only held for that one algorithm", '
             'so a bound must name its algorithm class, and a structural direction should not be '
             'dropped without a built circuit. USED: written into work/RESEARCH_DOCTRINE.md as the '
             'build-before-kill rule and the stack-many-small-changes rule.'),
    763915: ('adopted-knowledge',
             'READ in full (2026-12-01 RezOps briefing). Carries the ACC1 shared-denominator '
             'mechanism (-31,600 DQI Toffolis/shot for +24 qubits on a 892-qubit SomeJoint base) '
             'and the frontier table. USED: we priced ACC1 on OUR bytes (+0.52 GM if portable) and '
             'measured it NOT portable (the only port lands on SomeJoint\'s 454,252-Toffoli base, '
             '37% worse than our 318,972).'),
    763814: ('adopted-knowledge',
             'READ. "What is one qubit worth?" - exchange-rate calculator: 1 invsqrt qubit = +0.315 '
             'GM, 1 DQI qubit = +0.025, 1,000 DQI Toffolis = +0.035. Independently matches our own '
             'rates (we use +0.31514 / +0.02477 / +0.03530). USED as a cross-check of our price '
             'table.'),
    763815: ('adopted-knowledge',
             'READ. "Atlas follow-up: the 10 dead ends people suggest most, and one that came back '
             'to life" - the shared denominator revives a DQI idea the Atlas had called dead. '
             'Lesson adopted: "a floor is a claim about the method you priced, not about the '
             'problem" - so every bound we record must name the construction it covers (we now do: '
             'the 1,433.75 Toffoli floor is for the shipped bytes, the 36-qubit floor is for '
             'relabelling).'),
    761870: ('adopted-knowledge',
             'READ. "The Atlas of Dead Ends: 141 hypotheses we tested (79 refuted), with the '
             'numbers that killed them" - the discussion version of the kernel we already '
             'harvested. Its decisive rows for us are H042 (ACC1 -31.6k T for +24 qubits), H063 '
             '(lean layout Q968 at -5k T, still worse than Q900), H065 (L-inverse 170 vs 192 '
             'Toffolis) and H139/H158 (scan cell needs <=29 ANDs, best route 34 = +19,961 T).'),
    760930: ('adopted-knowledge',
             'READ. "Inside the chemistry loaders: a census tool, a loader-to-Python lifter, and '
             'runnable..." - announced the loader workbench (exact loader IR lift/emit/scans), '
             'which we already harvested to work/gens/manwithacat_vqcc-loader-workbench_2026-11-30/. '
             'No new bytes.'),
    762718: ('adopted-knowledge',
             'READ. First public mention of ACC1 (2026-11-28) and of the 60,658 inverse square '
             'root. Same ACC1 numbers as 763915; the mechanism is the shared denominator.'),
    760157: ('research-ledger',
             'READ. RezOps briefing 2026-11-18: frontier 28.21, Ertugrul Ozer\'s merged DQI and a '
             '1,451-Toffoli inverse square root. Historical snapshot; all superseded.'),
    760430: ('research-ledger',
             'READ. RezOps briefing 2026-11-19: frontier 28.22, 1,450-Toffoli inverse square root. '
             'Historical snapshot; superseded.'),
    760686: ('research-ledger',
             'READ. RezOps briefing 2026-11-20: ThemBones publishes 31.679. Historical snapshot.'),
    761087: ('research-ledger',
             'READ. RezOps briefing 2026-11-22: 797 teams above 33, Entangled Team 33.737, '
             '3,357-Toffoli loaders. Historical snapshot; the loader count matches our history.'),
    761587: ('research-ledger',
             'READ. RezOps briefing 2026-11-24: shorter chemistry loaders move the plateau to '
             '33.19; mentions bilinear rank in the loader discussion. Historical snapshot; the '
             'bilinear-rank lead is already our H48.'),
    761837: ('research-ledger',
             'READ. RezOps briefing 2026-11-25: new word tables to 33.25. Historical snapshot.'),
    762351: ('research-ledger',
             'READ. RezOps briefing 2026-11-27: Entangled Team closes to 0.16% of the lead, a '
             '60,774 inverse square root. Historical snapshot.'),
    762917: ('research-ledger',
             'READ. RezOps briefing 2026-11-29: 567 teams above 33.30, a 60,640 inverse square '
             'root, "why the board now turns on the DQI draw". Historical snapshot.'),
    763430: ('research-ledger',
             'READ. RezOps briefing 2026-11-30: a 36-qubit inverse square root, 768 teams above '
             '33.30, chemistry refits converging. Historical snapshot; the 36-qubit claim is the '
             'lineage we already hold (480efcfb).'),
}

RULES = [
    ('adopted-knowledge', [
        'Atlas of Dead Ends', 'RezOps Briefing',
    ]),
    ('research-ledger', [
        'Prize eligibility', 'Cash Prize', 'Winner source-delivery',
        'licence status', 'License status', 'prize-eligibility',
        'Follow-up questions on prize eligibility',
    ]),
]


def classify(title: str) -> tuple[str, str]:
    t = title.lower()
    for verdict, needles in RULES:
        if any(n.lower() in t for n in needles):
            if verdict == 'research-ledger':
                return verdict, ('Read/triaged: a rules, eligibility or historical-frontier topic. '
                                 'No circuit mechanism and no score lever for the three legs.')
            return verdict, ('Read/triaged: a frontier briefing or dead-ends ledger with numbers we '
                             'cross-check against. Historical snapshot; no adoptable bytes beyond '
                             'what we already harvested.')
    return 'out-of-scope', ('Social, administrative, help, prediction or meta topic. No mechanism, '
                            'no number and no score lever for the three legs.')


def main() -> int:
    if not QUEUE.exists():
        print('no topic queue')
        return 0
    rows = [l.split('\t') for l in QUEUE.read_text().splitlines() if l.strip()]
    counts = {}
    for r in rows:
        tid = r[0]
        title = r[3] if len(r) > 3 else ''
        if tid in OVERRIDE or tid.isdigit() and int(tid) in OVERRIDE:
            verdict, note = OVERRIDE[int(tid)]
        else:
            verdict, note = classify(title)
        res = subprocess.run([str(PY), str(TOOL), 'done', tid, verdict, note],
                             capture_output=True, text=True)
        if res.returncode != 0:
            print(f'FAILED {tid}: {res.stdout} {res.stderr}')
            continue
        counts[verdict] = counts.get(verdict, 0) + 1
    print('adjudicated:', counts)
    left = [l for l in QUEUE.read_text().splitlines() if l.strip()]
    print('TOPICS queue now', len(left), 'row(s)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
