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

# fixed part start S via pop/loy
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
print('S check', sum(1 for b in order if struct.unpack_from('<H', raw, S[b] + 0x3c)[0] == b), '/', len(order))

# expected general officers per base
base_gen = {b: [] for b in order}
for sq, r in byseq.items():
    if r[hi['身分']] == '一般':
        loc = r[hi['所在']]
        for b in order:
            if bn[b][bhi['名称']] == loc:
                base_gen[b].append(sq); break

# find count+list before S within 0x300
res = {}
nf = []
for b in order:
    n = len(base_gen[b]); expset = set(base_gen[b]); s = S[b]
    found = None
    for delta in range(2, 0x300, 2):
        L = s - delta
        if L - 4 < 0: break
        if struct.unpack_from('<I', raw, L - 4)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, L + 2 * i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            found = (L, delta); break
    if found: res[b] = found
    else: nf.append((b, bn[b][bhi['名称']], n, hex(S[b])))
print('found', len(res), 'notfound', len(nf), nf[:15])
print('delta dist:', collections.Counter(v[1] for v in res.values()).most_common(15))
print('prefix = S - liststart; count-position = liststart-4')
for b in order[:20]:
    if b in res:
        L, d = res[b]
        print('bid %3d %-8s n=%2d list_rel=%#x  bytes_before_count=%s' % (b, bn[b][bhi['名称']], len(base_gen[b]), L - S[b], raw[L-8:L-4].hex(' ')))
