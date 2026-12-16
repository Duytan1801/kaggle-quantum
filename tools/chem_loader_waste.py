import sys, pathlib, statistics
sys.path.insert(0,'/home/bandoc/Downloads/opencode/work/toolchain/kickmix')
sys.path.insert(0,'/home/bandoc/Downloads/opencode/work/tools')
import chem_extract as CE
import numpy as np
from collections import defaultdict
from loader_slack2 import gf2_rank_77x16

tree,k = sys.argv[1], int(sys.argv[2])
ops, sel, wq = CE.parse_kmx(pathlib.Path(tree)/f'angle_k_{k}.kmb')
NV=CE.NV; wordset=set(wq)
f={}
for i,q in enumerate(sel): f[q]=CE.fun((CE.ADDR>>i)&1)
ded_tabs=defaultdict(list)   # word wire -> dedicated product tables (in XOR order)
# first pass: find dedicated CCX (target in wordset) and their operand wires' functions AT THAT TIME
# we need functions evaluated in order; recompute with tracking
z=np.load(pathlib.Path(tree)/'submission.npz'); states=CE.chain_states(pathlib.Path(tree)/'submission.npz'); zin=states[k]
for j,q in enumerate(wq): f[q]=CE.fun(zin[j])
# track: for each wire, the accumulated XOR of dedicated tables given to it (ded_part), and its full value
ded_part={}
for (t,a,c) in ops:
    if t=='CX':
        s,d=a[0],a[1]
        f[d]=f.get(d,0)^f.get(s,0)
        if s in ded_part: ded_part[d]=ded_part.get(d,0)^ded_part[s]
    elif t=='X':
        f[a[0]]=f.get(a[0],0)^CE.ALL
    elif t=='CCX':
        u,v,tgt=f.get(a[0],0),f.get(a[1],0),a[2]
        tab=u&v
        if tgt in wordset:
            ded_part[tgt]=ded_part.get(tgt,0)^tab
        f[tgt]=f.get(tgt,0)^tab
# count dedicated CCX per wire and rank of their XOR
res=[]
for (t,a,c) in ops:
    if t=='CCX' and a[2] in wordset: res.append(a[2])
ded_cnt=defaultdict(int)
# recount properly in order
f2={}
for i,q in enumerate(sel): f2[q]=CE.fun((CE.ADDR>>i)&1)
for j,q in enumerate(wq): f2[q]=CE.fun(zin[j])
ded_part2={}; ded_cnt2=defaultdict(int)
for (t,a,c) in ops:
    if t=='CX':
        s,d=a[0],a[1]
        f2[d]=f2.get(d,0)^f2.get(s,0)
        if s in ded_part2: ded_part2[d]=ded_part2.get(d,0)^ded_part2[s]
    elif t=='X':
        f2[a[0]]=f2.get(a[0],0)^CE.ALL
    elif t=='CCX':
        u,v,tgt=f2.get(a[0],0),f2.get(a[1],0),a[2]
        tab=u&v
        if tgt in wordset:
            ded_part2[tgt]=ded_part2.get(tgt,0)^tab; ded_cnt2[tgt]+=1
        f2[tgt]=f2.get(tgt,0)^tab
rows=[]
for j,q in enumerate(wq):
    if q in ded_cnt2:
        rk=gf2_rank_77x16(ded_part2[q]); dc=ded_cnt2[q]
        rows.append((j,dc,rk,4*dc-rk))
tot_ded=sum(r[1] for r in rows); tot_rk=sum(r[2] for r in rows)
print('k=%d: wires with dedicated products: %d, total dedicated CCX=%d, sum rank(ded XOR)=%d'%(k,len(rows),tot_ded,tot_rk))
print('per-output: dedicated mean %.2f | rank(dedXOR) mean %.1f | waste (4*ded - rank) mean %.1f total %d'%(statistics.mean([r[1] for r in rows]),statistics.mean([r[2] for r in rows]),statistics.mean([r[3] for r in rows]),sum(r[3] for r in rows)))
print('outputs at full rank efficiency (waste<=1): %d/%d'%(sum(1 for r in rows if r[3]<=1),len(rows)))
print('theoretical min dedicated at rank-4 efficiency: %d (sum rank / 4)' % ((tot_rk + 3) // 4))
