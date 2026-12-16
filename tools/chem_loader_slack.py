import sys, pathlib, statistics
sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/toolchain/kickmix')
sys.path.insert(0, '/home/bandoc/Downloads/opencode/work/tools')
import chem_extract as CE
import numpy as np
from collections import defaultdict


def gf2_rank_77x16(d):
    rows = []
    for bank in range(77):
        v = 0
        for low in range(16):
            if (d >> (bank * 16 + low)) & 1:
                v |= 1 << low
        rows.append(v)
    piv = {}
    for v in rows:
        while v:
            b = v.bit_length() - 1
            if b in piv:
                v ^= piv[b]
            else:
                piv[b] = v
                break
    return len(piv)


def main():
    tree, k = sys.argv[1], int(sys.argv[2])
    ops, sel, wq = CE.parse_kmx(pathlib.Path(tree) / f'angle_k_{k}.kmb')
    NV = CE.NV
    wordset = set(wq)
    z = np.load(pathlib.Path(tree) / 'submission.npz')
    W = np.asarray(z['angle_words'])
    states = CE.chain_states(pathlib.Path(tree) / 'submission.npz')
    zin = states[k]

    f = {}
    for i, q in enumerate(sel):
        f[q] = CE.fun((CE.ADDR >> i) & 1)
    for j, q in enumerate(wq):
        f[q] = CE.fun(zin[j])

    ncache = 0
    nded = 0
    ded_per_wire = defaultdict(int)
    cache_hits_per_wire = defaultdict(int)
    for (t, a, c) in ops:
        if t == 'CX':
            f[a[1]] = f.get(a[1], 0) ^ f.get(a[0], 0)
            s, d = a[0], a[1]
            if s >= 46 and d in wordset:
                cache_hits_per_wire[d] += 1
        elif t == 'X':
            f[a[0]] = f.get(a[0], 0) ^ CE.ALL
        elif t == 'CCX':
            u, v, tgt = f.get(a[0], 0), f.get(a[1], 0), a[2]
            tab = u & v
            if tgt >= 46:
                ncache += 1
            elif tgt in wordset:
                nded += 1
                ded_per_wire[tgt] += 1
            f[tgt] = f.get(tgt, 0) ^ tab

    print(f'k={k}: cache CCX(->anc)={ncache} dedicated CCX(->word)={nded} total={ncache+nded}')
    ranks = []
    for j, q in enumerate(wq):
        col = 5 * k + j // 7
        b = j % 7
        bit = ((W[:, col] >> b) & 1).astype(bool)
        prev = np.zeros(NV, bool) if k == 0 else ((W[:, col - 5] >> b) & 1).astype(bool)
        d = CE.fun(bit ^ prev)
        ranks.append(gf2_rank_77x16(d))
    sr = sum(ranks)
    print('per-output delta-table ranks: mean %.1f median %d max %d sum %d (35 wires)'
          % (statistics.mean(ranks), statistics.median(ranks), max(ranks), sr))
    print('tool-style floor: 82 + sum(r)/4 = %.1f   (shipped total %d)'
          % (82 + sr / 4, ncache + nded))
    ded = [ded_per_wire.get(q, 0) for q in wq]
    ch = [cache_hits_per_wire.get(q, 0) for q in wq]
    print('dedicated per output: mean %.2f max %d | cache-hit wires per output: mean %.1f'
          % (statistics.mean(ded), max(ded), statistics.mean(ch)))
    print('outputs where dedicated*4 >= rank (per-output floor met):',
          sum(1 for o in range(35) if 4 * ded[o] >= ranks[o]), '/ 35')
    slack = sum(max(0, ranks[o] - 4 * ded[o]) for o in range(35))
    print('rank slack NOT explained by dedicated products (must come from caches/readout):', slack)


main()
