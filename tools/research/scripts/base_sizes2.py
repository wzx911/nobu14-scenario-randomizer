# -*- coding: utf-8 -*-
"""分析 base 记录长度分布，找出每条记录真实结束位置"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh)}
bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}
bn = {int(r[0]): r for r in brows}
order = sorted(bn)
name2seq = {}
for r in orows: name2seq.setdefault(r[1], []).append(int(r[0]))

P = {}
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
        hits = [q for q in hits if struct.unpack_from('<H', raw, q - 0x24)[0] == bid]
    P[bid] = hits[0]

def find_main(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); p0 = P[b]
    for cp in range(p0 - 0x500, p0 - 0x20, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            return cp - 0x10, cp, ids
    return None, None, None

R = {}
for b in order:
    r, cp, ids = find_main(b)
    R[b] = r
Rl = sorted((R[b], b) for b in order)
print('R count', len(Rl), 'first', hex(Rl[0][0]), 'last', hex(Rl[-1][0]))
sizes = []
for i, (r, b) in enumerate(Rl[:-1]):
    sizes.append((b, Rl[i+1][0] - r))
print('base record sizes dist:', collections.Counter(s for b, s in sizes).most_common(15))
# Relation to P: P - R
print('P-R dist:', collections.Counter(P[b]-R[b] for b in order).most_common(15))
# Compute extra = nextR - R - (some function of n)? 
# For base 75 specifically
b = 75
n = struct.unpack_from('<I', raw, R[b]+0x10)[0]
print('\nbase75', bn[b][bhi['名称']], 'R', hex(R[b]), 'n', n, 'P-R', hex(P[b]-R[b]))
print('next R at', hex(Rl[Rl.index((R[b],b))+1][0]), 'size', Rl[Rl.index((R[b],b))+1][0]-R[b])
# Is the next R actually base 76? print bases around
for i,(r,bb) in enumerate(Rl):
    if bb in (74,75,76,77):
        print('  idx', i, 'base', bb, bn[bb][bhi['名称']], 'R', hex(r))
# maybe some bases have extra blocks (e.g., 国人众 or 城下 facilities) - check tail after P+4611 for base 75
end0 = P[75] + 4611
nxt = Rl[Rl.index((R[75],75))+1][0]
print('after std tail end', hex(end0), 'to next R', hex(nxt), 'extra bytes', nxt-end0)
print(raw[end0:end0+128].hex(' '))
