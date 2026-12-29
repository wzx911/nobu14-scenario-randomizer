# -*- coding: utf-8 -*-
"""检查 arr3 是否就是国人众头领（按 base 归属），并检查国人众头领是否被我们的重分配改动了"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh)}
by_name = {}
for r in orows: by_name.setdefault(r[1], []).append(r)

kl = open(os.path.join(ROOT, 'work', 'kokujin07_orig.txt'), encoding='utf-8').read().splitlines()
kh = kl[0].split('\t'); krows = [l.split('\t') for l in kl[1:] if l.strip()]
khi = {n: j for j, n in enumerate(kh)}
print('kokujin header', kh)
conc = []  # (kokujin name, head name, head seqs)
for r in krows:
    head = r[khi['头领']]
    seqs = [int(x[0]) for x in by_name.get(head, [])]
    conc.append((r[khi['名称']], head, seqs))
print('kokujin total', len(conc), 'unique heads named', len(set(h for _, h, _ in conc)))
headseqs = set(s for _, _, ss in conc for s in ss)
print('head seqs', len(headseqs))
print('head statuses:', collections.Counter(byseq[s][hi['身分']] for s in headseqs))
print('head 军团:', collections.Counter(byseq[s][hi['军团']] for s in headseqs).most_common(10))
print('head 所在:', collections.Counter(byseq[s][hi['所在']] for s in headseqs).most_common(10))
# 国人众 with no officer match
noh = [(n, h) for n, h, ss in conc if not ss]
print('kokujin without matching officer:', len(noh), noh[:10])

# arr3 ids
# parse base records to get arr3 again (reuse code)
bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}
bn = {int(r[0]): r for r in brows}
order = sorted(bn)
name2seq = {}
for r in orows: name2seq.setdefault(r[1], []).append(int(r[0]))
P = {}
for r in brows:
    bid = int(r[0]); pat = struct.pack('<II', int(r[bhi['人口']]), int(r[bhi['民忠']]))
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    if len(hits) > 1:
        c = name2seq[r[bhi['城主']]][0]
        hits = [q for q in hits if struct.unpack_from('<H', raw, q - 0x24)[0] == bid]
    P[bid] = hits[0]
def parse_arr3(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); p0 = P[b]
    for cp in range(p0 - 0x500, p0 - 0x20, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            pos = cp + 4 + 2*n
            out = []
            for k in range(4):
                c = struct.unpack_from('<I', raw, pos)[0]
                l = [struct.unpack_from('<H', raw, pos + 4 + 2*j)[0] for j in range(c)]
                out.append(l); pos += 4 + 2*c
            return out[3]
    return None
arr3 = {}
for b in order: arr3[b] = parse_arr3(b)
all3 = set(i for b in order for i in arr3[b])
print('\narr3 unique', len(all3))
print('arr3 ∩ kokujin heads:', len(all3 & headseqs), 'of', len(all3))
print('kokujin heads in arr3:', len(headseqs & all3), 'of', len(headseqs))
# if overlap, inspect mapping base vs kokujin 所属
kok_base = {}
for (n, h, ss), r in zip(conc, krows):
    pass
# print some
for b in order[:6]:
    print('base', b, bn[b][bhi['名称']], 'arr3', arr3[b], 'heads', [byseq[i][hi['名称']] for i in arr3[b] if i in headseqs])
# Are arr3 maybe kokujin head? check names
print('sample arr3 names:', [byseq[i][hi['名称']] for b in order[:6] for i in arr3[b]])
print('sample kokujin heads:', [h for _, h, _ in conc[:20]])
