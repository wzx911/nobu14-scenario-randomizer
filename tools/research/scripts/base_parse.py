# -*- coding: utf-8 -*-
"""对每个 base：定位 officer 列表 (u16 count, u16 zero, ids)，打印前缀和列表后到 0x3c 的间隙"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()

ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh)}
name2seq = {}
for r in orows: name2seq.setdefault(r[1], []).append(int(r[0]))

bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}
bn = {int(r[0]): r for r in brows}
order = sorted(bn)

# base starts via pop/loy
bst = {}
for r in brows:
    bid = int(r[0])
    pat = struct.pack('<II', int(r[bhi['人口']]), int(r[bhi['民忠']]))
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    if len(hits) > 1:
        c = name2seq[r[bhi['城主']]][0]
        hits = [q for q in hits if struct.unpack_from('<H', raw, q - 0x60 + 0x40)[0] == c]
    bst[bid] = hits[0] - 0x60

# expected officers at base (all statuses with a base)
base_all = {bid: [] for bid in order}
for sq, r in byseq.items():
    loc = r[hi['所在']]
    if loc:
        for bid in order:
            if bn[bid][bhi['名称']] == loc:
                base_all[bid].append(sq); break

def find_list(bid, S):
    exp = base_all[bid]
    if not exp: return None
    n = len(exp); expset = set(exp)
    for L in range(S + 0x0a, S + 0x38, 2):
        if struct.unpack_from('<I', raw, L)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, L + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            return L
    return None

info = {}
nf = []
for bid in order:
    S = bst[bid]
    L = find_list(bid, S)
    if L is None:
        nf.append((bid, bn[bid][bhi['名称']], len(base_all[bid])))
        continue
    info[bid] = L
print('found', len(info), 'not found', len(nf), nf[:15])

for bid in order[:20]:
    if bid not in info: continue
    S = bst[bid]; L = info[bid]
    n = len(base_all[bid])
    pre = raw[S:L].hex(' ')
    gap = raw[L + 2 + 2*n:S + 0x3c].hex(' ')
    print('bid %3d %-8s n=%2d pre(%d): %s' % (bid, bn[bid][bhi['名称']], n, L - S, pre))
    print('             gap(%d): %s' % (0x3c - (L + 2 + 2*n - S), gap))
print('prefix length distribution:', collections.Counter(info[b] - bst[b] for b in info).most_common(20))
print('gap length distribution:', collections.Counter(0x3c - (info[b] + 2 + 2*len(base_all[b]) - bst[b]) for b in info).most_common(20))
