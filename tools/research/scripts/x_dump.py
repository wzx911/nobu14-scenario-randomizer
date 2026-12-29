# -*- coding: utf-8 -*-
import os, struct
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}
bn = {int(r[0]): r for r in brows}
order = sorted(bn)
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
name2seq = {}
for r in orows: name2seq.setdefault(r[1], []).append(int(r[0]))

# pop position via (pop,loy)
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
        hits = [q for q in hits if struct.unpack_from('<H', raw, q - 0x60 + 0x40)[0] == c]
    P[bid] = hits[0]

for b in (0, 1, 2, 3):
    X = P[b] - 0x60
    print('\n=== base', b, bn[b][bhi['名称']], 'X', hex(X), 'pop', hex(P[b]))
    for rel in range(-0x10, 0x90, 16):
        a = X + rel
        print('%+04x: %s' % (rel, ' '.join(f'{x:02x}' for x in raw[a:a+16])))
    print('fields assumed: baseid@+3c=%d owner@+3e=%d castellan@+40=%d building@+42=%d' % (
        struct.unpack_from('<H', raw, X+0x3c)[0], struct.unpack_from('<H', raw, X+0x3e)[0],
        struct.unpack_from('<H', raw, X+0x40)[0], struct.unpack_from('<H', raw, X+0x42)[0]))
    print('export: baseid=%d castellan=%s(seq %d) building=%s' % (b, bn[b][bhi['城主']], name2seq[bn[b][bhi['城主']]][0], bn[b][bhi['建筑']]))
    # list count at +0x10?
    print('u32@+0x10', struct.unpack_from('<I', raw, X+0x10)[0], 'u32@+0x18', struct.unpack_from('<I', raw, X+0x18)[0])
