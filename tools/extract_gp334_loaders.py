#!/usr/bin/env python3
"""extract_gp334_loaders.py -- decode goodpjw2008's embedded chemistry loaders
and measure them against our shipped ones.

WHY
---
goodpjw2008 published "QCC | Shorter Chemistry Loaders | LB 33.40544"
(2026-12-02T04:08Z) -- the first public release above the 33.40543 frontier.
Its notebook embeds a COMPACT DESCRIPTION of its own loader plans (a base85
blob, sha256 112333d2d868d360876d9c31367cbccb61bf6926f7267849b760ee9f3923fa98)
instead of the .kmb bytes, so the only way to measure the gain is to decode the
blob and re-emit the circuits.

This script does exactly what the kernel does, standalone and verified:
  1. extract the PACK literal from the notebook,
  2. base85-decode it and split it with the kernel's own KS/BS tables,
  3. rebuild every loader circuit with the kernel's own build_loader /
     build_window code (copied verbatim from the notebook's cell 5),
  4. chain the loaders on all 1,219 addresses to reconstruct the word table and
     check it against the kernel's pinned WORDS_SHA,
  5. count the CCX per loader and compare against our shipped 3,304/pass,
  6. optionally write the rebuilt .kmb files.

Usage:
    work/toolchain/venv/bin/python work/tools/extract_gp334_loaders.py \
        --notebook /tmp/opencode/pull/gp334/qcc-shorter-chemistry-loaders-lb-33-40544.ipynb \
        --out /tmp/opencode/gp334_out
"""
from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import io
import json
import pathlib
import re
import sys
import zlib

import numpy as np

ROOT = pathlib.Path('/home/bandoc/Downloads/opencode')
OUR_TREE = ROOT / 'work/trees/v160_yalickj_inv/dfthcsos'
OUR_SHIPPED_CCX = [245, 240, 213, 212, 212, 240, 213, 240, 205, 212, 212, 240, 209, 206, 205]
WORDS_SHA_GP334 = '9b6c3f72f205219ec1c94b7aed5bb4c9dfb9eb9093f4448611f37adb79fdffa9'
PACK_SHA = '112333d2d868d360876d9c31367cbccb61bf6926f7267849b760ee9f3923fa98'

# --- constants copied verbatim from the kernel's cell 5 -----------------------
NV, OUTS = 1219, [o for o in range(35) if o % 7 != 6]
ADDR = np.arange(NV); BANK, LOW = ADDR >> 4, ADDR & 15
LOW_ANDS = [((2,), 3), ((0, 1), 2), ((0, 1), 3), ((0, 2), 3), ((1, 2), 3), ((0, 1, 2), 3)]
QUADS = [(0, 1), (0, 2), (1, 2), (0, 3), (1, 3)]
fun = lambda f: int.from_bytes(np.packbits(np.asarray(f, bool), bitorder='little').tobytes(), 'little')


class Lin:
    """write a function of the address as an XOR of tracked qubits"""

    def __init__(self): self.b = {}; self.add(fun(np.ones(NV, bool)), frozenset(['1']))

    def red(self, v, c):
        while v:
            t = v.bit_length() - 1
            if t not in self.b: return v, c
            pv, pc = self.b[t]; v ^= pv; c = c ^ pc
        return 0, c

    def add(self, v, c):
        v, c = self.red(v, c)
        if v: self.b[v.bit_length() - 1] = (v, c)

    def expr(self, v):
        r, c = self.red(v, frozenset()); assert r == 0
        return c - {'1'}, '1' in c


def controls(su, cu, sv, cv):
    """CNOTs that put u and v on two qubits"""
    for qa in sorted(su):
        inA = qa in sv; s2 = (sv ^ su) if inA else sv; cand = [q for q in s2 if q != qa]
        if cand: break
    qb = min(cand); pre = [('CX', q, qa) for q in sorted(su) if q != qa] + ([('X', qa)] if cu else [])
    pre += [('CX', q, qb) for q in sorted(s2) if q not in (qb, qa)] + ([('CX', qa, qb)] if inA else [])
    return pre + ([('X', qb)] if cv ^ (cu if inA else False) else []), qa, qb


def build_loader(P, sel, wq, anc0=46):
    inv = lambda s: s[::-1]; swap = P['early'] > 0
    nb, nmix = (66, 9) if swap else (68, 8)
    ops, names, recs, L = [], ['1'], [], Lin(); free = iter(range(anc0, 128))

    def track(q, f): names.append(q); L.add(f, frozenset([q]))
    for i, q in enumerate(sel): track(q, fun((ADDR >> i) & 1))
    for j, (x, y) in enumerate(QUADS):
        ops.append(('CX', wq[7 * j + 5], wq[7 * j + 6])); track(wq[7 * j + 6], fun((LOW >> x) & 1 & (LOW >> y)))

    def compute(u, v, q=None):
        pre, qa, qb = controls(*L.expr(u), *L.expr(v)); q = next(free) if q is None else q
        ops.extend(pre + [('CCX', qa, qb, q)] + inv(pre)); return q, pre, qa, qb

    def uncompute(q, pre, qa, qb): ops.extend(pre + [('HMR', q), ('CZ', qa, qb)] + inv(pre))
    def cache(u, v): recs.append(compute(u, v)); track(recs[-1][0], u & v)
    gens = [sum(((x >> i) & 1) << x for x in range(77)) for i in range(7)]
    up = lambda b: fun(np.array([(b >> i) & 1 for i in range(77)], bool)[BANK])

    def pair(row):
        u = v = 0
        for i in row[:3]: u ^= gens[i] if i < 255 else 0
        for i in row[3:]: v ^= gens[i] if i < 255 else 0
        return u, v
    for row in P['ands'][:nb]:
        u, v = pair(row); gens.append(u & v); cache(up(u), up(v))
    if swap:
        (u1, v1), (u3, v3) = pair(P['ands'][66]), pair(P['ands'][67])
        e1 = compute(up(u1), up(v1)); names += [e1[0], e1[0]]; i1, i3 = len(names) - 2, len(names) - 1
    lb = [fun((LOW >> i) & 1) for i in range(4)]
    for s, t in LOW_ANDS:
        u = fun(np.ones(NV, bool))
        for x in s: u &= lb[x]
        cache(u, lb[t])
    for g in range(nmix): recs.append(compute(fun(LOW == P['cols'][0 if g < nmix - 4 else 1]), fun(P['B'][g][BANK]))); names.append(recs[-1][0])
    sup = lambda bits, skip=(): (frozenset(names[i] for i in np.nonzero(bits)[0] if i and i not in skip), bool(bits[0]))

    def product(u, v, m):
        pre, qa, qb = controls(*sup(u), *sup(v)); tg = [wq[OUTS[i]] for i in np.nonzero(m)[0]]
        fan = [('CX', tg[0], q) for q in tg[1:]]
        ops.extend(pre + fan + [('CCX', qa, qb, tg[0])] + inv(fan) + inv(pre))
    prods = list(zip(P['U'], P['V'], P['M']))
    for p in prods[:P['early']]: product(*p)
    if swap:
        assert not any(p[0][i3] or p[1][i3] for p in prods[:P['early']]) and not any(p[0][i1] or p[1][i1] for p in prods[P['early']:])
        ops.extend([('CX', e1[0], wq[o]) for i, o in enumerate(OUTS) if P['R'][i][i1]]); uncompute(*e1)
        e3 = compute(up(u3), up(v3), e1[0])
    for p in prods[P['early']:]: product(*p)
    for i, o in enumerate(OUTS):
        s, c = sup(P['R'][i], (i1,) if swap else ())
        ops += [('CX', q, wq[o]) for q in sorted(s)] + ([('X', wq[o])] if c else [])
    for n, r in enumerate(reversed(recs)):
        if swap and n == nmix + 6: uncompute(*e3)
        uncompute(*r)
    ops += [('CX', wq[7 * j + 5], wq[7 * j + 6]) for j in reversed(range(5))]
    out = []
    for t in ops:
        if out and out[-1] == t and t[0] in ('CX', 'X'): out.pop()
        else: out.append(t)
    return out


def build_window(b, wq):
    """a sliding-window loader: A = compute a feature, W = add a word product, D = release a feature"""
    inv = lambda s: s[::-1]
    bits = lambda x: (lambda v: (frozenset(np.nonzero(v[:128])[0].tolist()), bool(v[128])))(np.unpackbits(np.frombuffer(x, np.uint8), bitorder='little'))
    outq = [wq[7 * j + i] for j in range(5) for i in range(6)]
    ops = [('CX', wq[7 * j + 5], wq[7 * j + 6]) for j in range(5)]; i, first = 0, None
    while b[i] != 3:
        if b[i] < 2:
            p = i + (2 if b[i] == 0 else 5)
            pre, qa, qb = controls(*bits(b[p:p + 17]), *bits(b[p + 17:p + 34]))
            if b[i] == 0:
                ops += pre + [('CCX', qa, qb, b[i + 1])] + inv(pre); first = first or (b[i + 1], qa, qb)
            else:
                m = int.from_bytes(b[i + 1:i + 5], 'little'); tg = [outq[j] for j in range(30) if m >> j & 1]
                fan = [('CX', tg[0], q) for q in tg[1:]]
                ops += pre + fan + [('CCX', qa, qb, tg[0])] + inv(fan) + inv(pre)
            i = p + 34
        else:
            q, m, n = b[i + 1], int.from_bytes(b[i + 2:i + 6], 'little'), int.from_bytes(b[i + 40:i + 42], 'little')
            ops += [('CX', q, r) for r in sorted(bits(b[i + 6:i + 23])[0])] + [('CX', q, outq[j]) for j in range(30) if m >> j & 1] + [('HMR', q)]
            ops += [('CZ', b[i + 42 + 2 * j], b[i + 43 + 2 * j]) for j in range(n)] + [('Z', r) for r in sorted(bits(b[i + 23:i + 40])[0])]
            i += 42 + 2 * n
    for j in range(30):
        s, c = bits(b[i + 1 + 17 * j:i + 18 + 17 * j])
        ops += [('CX', q, outq[j]) for q in sorted(s)] + ([('X', outq[j])] if c else [])
    ops += [('HMR', first[0]), ('CZ',) + first[1:]] + [('CX', wq[7 * j + 5], wq[7 * j + 6]) for j in reversed(range(5))]
    out = []
    for t in ops:
        if out and out[-1] == t and t[0] in ('CX', 'X'): out.pop()
        else: out.append(t)
    return out


def run_loader(ops, sel, wq, zin):
    """values of the word bits after the loader, for all 1,219 addresses"""
    S = np.zeros((1 + max(max(t[1:]) for t in ops), NV), bool); S[wq] = zin
    for i, q in enumerate(sel): S[q] = (ADDR >> i) & 1
    for t in ops:
        if t[0] == 'CX': S[t[2]] ^= S[t[1]]
        elif t[0] == 'X': S[t[1]] ^= True
        elif t[0] == 'CCX': S[t[3]] ^= S[t[1]] & S[t[2]]
        elif t[0] == 'HMR': S[t[1]] = False
        else: assert t[0] in ('CZ', 'Z'), t
    return S[wq].copy()


def word_bits(W, k):
    if k < 0: return np.zeros((35, NV), bool)
    return np.stack([((W[:, 5 * k + j] >> i) & 1).astype(bool) for j in range(5) for i in range(7)])


def shab(b): return hashlib.sha256(b).hexdigest()


def extract_pack(notebook: pathlib.Path):
    nb = json.loads(notebook.read_text())
    cell5 = "".join(c['source'] for c in nb['cells']
                    if c.get('cell_type') == 'code' and 'PACK' in "".join(c['source']))
    m = re.search(r"^PACK\s*=\s*r?'''", cell5, re.M)
    if not m: raise SystemExit('PACK literal not found')
    q = cell5.find("'''", m.start()); q2 = cell5.find("'''", q + 3)
    pack = cell5[q + 3:q2]
    i = cell5.find('KS, BS, pos, LOADER = ')
    if i < 0: raise SystemExit('KS/BS tables not found')
    j = cell5.find('], [[', i)
    k = cell5.find(']], 0, {}', j)
    KS = ast.literal_eval(cell5[i + len('KS, BS, pos, LOADER = '):j + 1])
    BS = ast.literal_eval(cell5[j + 3:k + 2])
    return pack, KS, BS


def read_header(path):
    """header lines + selection qubits + word qubits of a .kmb loader"""
    sys.path[:0] = [str(ROOT / 'work/toolchain/kickmix'), str(ROOT / 'work/toolchain/verifiers')]
    import kickmix as km
    c = km.Circuit.from_file(str(path), 'kmb')
    buf = io.BytesIO(); c.to_file(buf, format='kmx')
    hdr, regs, items, ops = [], {}, {}, []
    for line in buf.getvalue().decode().splitlines():
        t = line.split()
        if not t: continue
        if t[0] == 'REGISTER': regs[t[1]] = t[2].strip('"'); hdr.append(line)
        elif t[0] == 'APPEND_TO_REGISTER': items.setdefault(t[2], []).append(int(t[1][1:])); hdr.append(line)
        else: ops.append((t[0],) + tuple(int(x[1:]) for x in t[1:] if x[0] == 'q'))
    by = {regs[r]: items[r] for r in regs}
    sel = by['selection']
    wq = [q for j in range(5) for q in by[f'word_{j}']]
    return hdr, ops, sel, wq


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--notebook', required=True)
    ap.add_argument('--out', default='/tmp/opencode/gp334_out')
    a = ap.parse_args()
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)

    pack, KS, BS = extract_pack(pathlib.Path(a.notebook))
    blob = base64.b85decode(pack.replace('\n', ''))
    print(f'PACK decoded: {len(blob):,} bytes  sha256 {shab(blob)}')
    assert shab(blob) == PACK_SHA, 'blob corrupted'

    pos = 0

    def take(shape):
        nonlocal pos
        n = int(np.prod(shape))
        arr = np.frombuffer(blob[pos:pos + n], np.uint8).reshape(shape); pos += n
        return arr
    LOADER = {}
    for k, nP, early, c1, c2 in KS:
        nf, nm = (100, 9) if early else (99, 8)
        LOADER[k] = dict(early=early, cols=(c1, c2), ands=take((68, 6)),
                         B=np.unpackbits(take((nm, 10)), axis=1)[:, :77],
                         U=np.unpackbits(take((nP, 13)), axis=1)[:, :nf],
                         V=np.unpackbits(take((nP, 13)), axis=1)[:, :nf],
                         M=np.unpackbits(take((nP, 4)), axis=1)[:, :30],
                         R=np.unpackbits(take((30, 13)), axis=1)[:, :nf])
    for k, n in BS: LOADER[k] = zlib.decompress(bytes(take((n,))))
    assert pos == len(blob), f'blob not fully consumed: {pos} != {len(blob)}'
    print(f'LOADER plans: {sorted(LOADER)}')

    hdr0, pub_ops0, sel, wq = read_header(OUR_TREE / 'angle_k_0.kmb')
    print(f'header from our angle_k_0.kmb: selection={sel} words={wq[:7]}... ({len(wq)} word qubits)')

    # --- rebuild every loader ------------------------------------------------
    ops_by_k = {}
    ccx_by_k = {}
    for k in range(15):
        if k in LOADER:
            ops = build_window(LOADER[k], wq) if isinstance(LOADER[k], bytes) else build_loader(LOADER[k], sel, wq)
            ops_by_k[k] = ops
            ccx_by_k[k] = sum(t[0] in ('CCX', 'CCZ') for t in ops)
        else:
            ops_by_k[k] = pub_ops0 if k == 0 else None
            ccx_by_k[k] = None
    print('\n--- CCX per loader (gp334 rebuilt vs ours shipped) ---')
    print(f'{"k":>3} {"gp334":>7} {"ours":>6} {"delta":>7}')
    tot_new = 0; tot_ours = 0
    for k in range(15):
        n = ccx_by_k[k]
        o = OUR_SHIPPED_CCX[k]
        if n is None:
            print(f'{k:3} {"n/a":>7} {o:6} {"":>7}   (loader 0 = public, unchanged)')
            continue
        print(f'{k:3} {n:7} {o:6} {n - o:+7}')
        tot_new += n; tot_ours += o
    ours_total = sum(OUR_SHIPPED_CCX)
    pub_total = sum([245, 240, 217, 217, 217, 240, 217, 240, 211, 217, 217, 240, 217, 211, 211])
    print(f'\npublic (maoxin123 v4) one pass : {pub_total:,}')
    print(f'ours (v160) one pass           : {ours_total:,}')
    print(f'gp334 new loaders 1..14       : {tot_new:,}   (loader 0 = {ccx_by_k[0] if ccx_by_k[0] else 245})')
    print(f'gp334 total one pass           : {tot_new + 245:,}   delta vs ours {tot_new + 245 - ours_total:+}')

    # --- verify the chain reconstructs a word table --------------------------
    W = np.zeros((NV, 75), dtype=np.int64)
    for k in range(15):
        ops = ops_by_k[k]
        if ops is None: continue
        zin = word_bits(W, k - 1)
        zout = run_loader(ops, sel, wq, zin)
        back = run_loader(ops, sel, wq, zout)
        assert np.array_equal(back, zin), f'loader {k} is not self-inverse'
        for j in range(5):
            W[:, 5 * k + j] = sum(zout[7 * j + i].astype(np.int64) << i for i in range(7))
    ours = np.load(OUR_TREE / 'submission.npz')['angle_words']
    print(f'\nreconstructed table sha256 : {shab(W.astype("<i8").tobytes())}')
    print(f'kernel pinned WORDS_SHA     : {WORDS_SHA_GP334}')
    print(f'our shipped table sha256    : {shab(ours.astype("<i8").tobytes())}')
    print(f'reconstructed == ours ?     : {np.array_equal(W, ours)}')
    if not np.array_equal(W, ours):
        diff = (W != ours)
        print(f'  differing words: {int(diff.sum()):,} of {diff.size:,}')
        per_batch = [int(diff[:, 5 * k:5 * k + 5].sum()) for k in range(15)]
        print(f'  per batch      : {per_batch}')

    # --- write the rebuilt loaders ------------------------------------------
    import sys
    sys.path[:0] = [str(ROOT / 'work/toolchain/kickmix'), str(ROOT / 'work/toolchain/verifiers')]
    import kickmix as km
    FMT = {'CX': 'CX q%d q%d', 'X': 'X q%d', 'CCX': 'CCX q%d q%d q%d',
           'HMR': 'HMR q%d b0', 'CZ': 'CZ q%d q%d if b0', 'Z': 'Z q%d if b0'}
    (out / 'dfthcsos').mkdir(parents=True, exist_ok=True)
    written = {}
    for k in range(15):
        ops = ops_by_k[k]
        if ops is None: continue
        p = out / 'dfthcsos' / f'angle_k_{k}.kmb'
        km.Circuit.from_file(io.BytesIO(('\n'.join(hdr0 + [FMT[t[0]] % t[1:] for t in ops]) + '\n').encode()),
                             format='kmx').to_file(p, format='kmb')
        written[k] = shab(p.read_bytes())
        print(f'  wrote angle_k_{k}.kmb  sha {written[k][:12]}  ccx {ccx_by_k[k]}')
    (out / 'gp334_loaders.json').write_text(json.dumps({
        'ccx_by_k': ccx_by_k, 'sha_by_k': written,
        'ours_ccx': OUR_SHIPPED_CCX, 'ours_total': ours_total,
        'reconstructed_words_sha': shab(W.astype('<i8').tobytes()),
        'kernel_words_sha': WORDS_SHA_GP334,
        'reconstructed_matches_ours': bool(np.array_equal(W, ours)),
    }, indent=2))
    print(f'\n-> {out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
