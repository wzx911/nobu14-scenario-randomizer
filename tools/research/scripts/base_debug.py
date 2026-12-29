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

# base starts via pop/loy
name2seq = {}
for r in orows: name2seq.setdefault(r[1], []).append(int(r[0]))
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

# print statuses at bases 4, 8, 10
for bid in (4, 8, 10, 17, 18):
    nm = bn[bid][bhi['名称']]
    rows = [r for r in orows if r[hi['所在']] == nm]
    print('base', bid, nm, 'n', len(rows), collections.Counter(r[hi['身分']] for r in rows))
    print('   ？+0x10 u32 =', struct.unpack_from('<I', raw, bst[bid] + 0x10)[0])

# Search across all bases: check whether the list at +0x10 includes only 一般? Compare list length vs counts of 一般 at base.
# Let's find list by pattern: count + ids (any order) where list could be subset. Search for u32 count c and following ids all located at base.
for bid in (4, 8, 10, 17):
    nm = bn[bid][bhi['名称']]
    exp = {sq for sq, r in byseq.items() if r[hi['所在']] == nm}
    S = bst[bid]
    print('\n--- base', bid, nm, 'S', hex(S), 'expected', len(exp))
    # dump first 0x60 bytes
    for i in range(0, 0x60, 16):
        print(f'{i:04x}: ' + raw[S+i:S+i+16].hex(' '))
    # find any sequence of u16 where all in exp and length >= 3
    best = (0, None)
    for L in range(S, S + 0x80, 2):
        vals = []
        p = L
        while p + 2 <= S + 0x80:
            v = struct.unpack_from('<H', raw, p)[0]
            if v in exp: vals.append(v); p += 2
            else: break
        if len(vals) > best[0]: best = (len(vals), L)
    print('longest run of expected ids:', best[0], 'at rel', hex(best[1]-S) if best[1] else None)
