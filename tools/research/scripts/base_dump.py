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

# base record true starts from previous analysis? Use S via pop/loy.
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

# expected officers at base (all statuses except '-'? include all with 所在 in base)
base_offs = {b: [] for b in order}
for sq, r in byseq.items():
    loc = r[hi['所在']]
    if loc:
        for b in order:
            if bn[b][bhi['名称']] == loc:
                base_offs[b].append(sq); break

# Look at bases 0..5 records: print their bytes from S-0x40 to S+0x40 with field labels
for bid in (0, 1, 2, 3, 4, 5):
    st = S[bid]
    print('\n==== base %d %s S=%#x' % (bid, bn[bid][bhi['名称']], st))
    for rel in range(-0x40, 0x40, 16):
        a = st + rel
        chunk = raw[a:a+16]
        print('%+04x  %s' % (rel, ' '.join(f'{x:02x}' for x in chunk)))
    print('officers', sorted(base_offs[bid]))
