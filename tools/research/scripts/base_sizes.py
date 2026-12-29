# -*- coding: utf-8 -*-
"""检查据点记录长度与武将数量关系；确定记录真实边界与布局"""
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

pop_pos = {}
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
    pop_pos[bid] = hits[0]
P = [pop_pos[b] for b in order]
print('obs: n (general officers at base), diff to next pop, 2n')
for i, b in enumerate(order[:20]):
    n = sum(1 for sq, r in byseq.items() if r[hi['身分']] == '一般' and r[hi['所在']] == bn[b][bhi['名称']])
    d = P[i+1] - P[i] if i + 1 < len(P) else None
    print(b, bn[b][bhi['名称']], 'n', n, 'diff', d, '2n', 2*n, 'diff-2n', (d - 2*n) if d else None)
# fit diff = a + 2*n
pairs = []
for i, b in enumerate(order[:-1]):
    n = sum(1 for sq, r in byseq.items() if r[hi['身分']] == '一般' and r[hi['所在']] == bn[b][bhi['名称']])
    pairs.append((n, P[i+1] - P[i]))
c = collections.Counter(d - 2*n for n, d in pairs)
print('diff-2n distribution:', c.most_common(10))
c2 = collections.Counter(d for n, d in pairs)
print('diff distribution:', c2.most_common(10))
# maybe diff depends on total officers at base (all statuses)
pairs2 = []
for i, b in enumerate(order[:-1]):
    n = sum(1 for sq, r in byseq.items() if r[hi['所在']] == bn[b][bhi['名称']])
    pairs2.append((n, P[i+1] - P[i]))
print('all-officers diff-2n:', collections.Counter(d - 2*n for n, d in pairs2).most_common(10))
