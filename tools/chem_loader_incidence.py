import sys, pathlib
sys.path.insert(0,'/home/bandoc/Downloads/opencode/work/toolchain/kickmix')
sys.path.insert(0,'/home/bandoc/Downloads/opencode/work/tools')
import chem_extract as CE
from collections import defaultdict

tree, k = sys.argv[1], int(sys.argv[2])
ops, sel, wq = CE.parse_kmx(pathlib.Path(tree)/f'angle_k_{k}.kmb')
NW = len(wq)
# wire -> consumers tracking: for each ancilla (>=46), which word wires (<11*?) it XORs into downstream
# word wires are the wq entries; track symbolic: for each CCX target >=46 (product ancilla),
# propagate a set of "product ids" that each wire carries.
prod_of = {}     # wire -> set of product ids it carries (only for >=46 ancillas)
out_cnt = defaultdict(int)   # product id -> number of distinct word wires it reaches
per_out = defaultdict(int)   # output -> number of distinct products reaching it
nprod = 0
for idx,(t,a,c) in enumerate(ops):
    if t=='CCX' and a[2] >= 46:
        pid = nprod; nprod += 1
        prod_of.setdefault(a[2], set()).add(pid)
    elif t=='CX':
        src,dst = a[0],a[1]
        if dst < 46 and src >= 46 and src in prod_of:
            for pid in prod_of[src]: out_cnt[pid]+=1  # reaches a word wire (count once per wire? dedupe later)
        elif src >= 46 and dst >= 46 and src in prod_of:
            prod_of.setdefault(dst,set()).update(prod_of[src])
print(f'k={k}: ops={len(ops)} products(CCX->anc)={nprod} wordwires={NW}')
# recount distinct word wires per product properly: rebuild tracking wire->set(pid) then final word values
wire_pids = {}
word_pids = defaultdict(set)
for idx,(t,a,c) in enumerate(ops):
    if t=='CCX':
        u,v,tgt = a
        if tgt >= 46:
            wire_pids[tgt] = wire_pids.get(tgt,set()) | {min(wire_pids.get(tgt,set())|{'P%d'%len(word_pids)}, key=lambda x:0)} if False else wire_pids.get(tgt,set())
# simpler: assign pid at creation; propagate through CX among ancillas; record when XORed into a word wire (<46 && it's a word wire index)
wire_pids = {}
prod_hits = defaultdict(set)
pid = 0
wordset = set(wq)
for idx,(t,a,c) in enumerate(ops):
    if t=='CCX' and a[2]>=46:
        wire_pids[a[2]] = wire_pids.get(a[2],set())|{pid}; pid+=1
    elif t=='CX':
        s,d = a[0],a[1]
        if s in wire_pids:
            if d >= 46:
                wire_pids[d] = wire_pids.get(d,set())|wire_pids[s]
            elif d in wordset:
                for p in wire_pids[s]: prod_hits[p].add(d)
shared = [len(v) for v in prod_hits.values()]
import statistics
if shared:
    print('products reaching >=1 word wire:', len(shared))
    print('outputs per product: mean %.2f median %d max %d' % (statistics.mean(shared), statistics.median(shared), max(shared)))
    print('single-output products: %d/%d' % (sum(1 for x in shared if x==1), len(shared)))
    tot_inc = sum(shared)
    print('total product-output incidences:', tot_inc)
