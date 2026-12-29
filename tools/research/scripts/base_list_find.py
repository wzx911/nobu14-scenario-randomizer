# -*- coding: utf-8 -*-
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

# fixed-part start S from pop/loy
S = {}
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
    S[bid] = hits[0] - 0x60
# verify fixed-part base id at +0x3c
print('verify base id at S+0x3c:', sum(1 for b in order if struct.unpack_from('<H', raw, S[b] + 0x3c)[0] == b), '/', len(order))

# expected officers at base (from export: any status with 所在)
base_offs = {b: [] for b in order}
for sq, r in byseq.items():
    loc = r[hi['所在']]
    if loc:
        for b in order:
            if bn[b][bhi['名称']] == loc:
                base_offs[b].append(sq); break

# find count+list before S (search back 0x200)
def find_start(bid):
    n = len(base_offs[bid])
    expset = set(base_offs[bid])
    s = S[bid]
    for delta in range(4, 0x200, 2):
        L = s - delta  # count position?
        if L < 0: break
        if struct.unpack_from('<I', raw, L)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, L + 4 + 2 * i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            return L
    return None

starts = {}
nf = []
for b in order:
    L = find_start(b)
    if L is None: nf.append((b, bn[b][bhi['名称']], len(base_offs[b]), hex(S[b])))
    else: starts[b] = L
print('found', len(starts), 'not found', len(nf), nf[:10])

for b in order[:20]:
    if b in starts:
        print('bid %3d %-8s n=%2d countpos_rel_to_S=%d rec_start=%#x' % (b, bn[b][bhi['名称']], len(base_offs[b]), starts[b] - S[b], starts[b]))
# Check record lengths vs count
print('\nsize checks:')
for b in order[:20]:
    if b in starts:
        n = len(base_offs[b])
        print('bid %3d n=%2d S-start=%d' % (b, n, S[b] - starts[b]))
# distribution of S - start
print('S-start distribution:', collections.Counter(S[b] - starts[b] for b in starts).most_common(10))
print('S-start vs n relation:', [(len(base_offs[b]), S[b] - starts[b]) for b in list(starts)[:10]])
