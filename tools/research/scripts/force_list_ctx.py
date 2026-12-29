# -*- coding: utf-8 -*-
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh)}

# context around 0x1854ea
q = 0x1854ea
for rel in range(-0x60, 0x80, 16):
    a = q + rel
    print(f'{a-0x100000:06x} ({rel:+04x}): ' + raw[a:a+16].hex(' '))
# interpret as u16/u32 around
for off in range(-0x20, 0x20, 2):
    print(hex(off), struct.unpack_from('<H', raw, q + off)[0], struct.unpack_from('<I', raw, q + off)[0] if off + 4 <= 0x20 else '')
# identify base record start for this area: maybe belongs to another base? print base starts near
# find all lists of general ids per base; we already know 278.
# check if 0x1854ea is inside a base list or a separate table
# Find the count preceding q: try u32 == 8
for back in range(2, 0x200, 2):
    if struct.unpack_from('<I', raw, q - back)[0] == 8:
        print('u32=8 at', hex(q - back), 'back', back)
# Search for all base list references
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
        q2 = raw.find(pat, p)
        if q2 < 0: break
        hits.append(q2); p = q2 + 1
    if len(hits) > 1:
        c = name2seq[r[bhi['城主']]][0]
        hits = [q2 for q2 in hits if struct.unpack_from('<H', raw, q2 - 0x60 + 0x40)[0] == c]
    pop_pos[bid] = hits[0]
# base starts and ranges
starts = {}
for b in order:
    P = pop_pos[b]
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp)
    for cp in range(P - 0x300, P + 0x10, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            starts[b] = (cp - 0x10, cp, n, 0)
            break
print('starts', len(starts))
# find which record contains q
for b in order:
    R = starts[b][0]
    nxt = min([starts[c][0] for c in order if starts[c][0] > R] or [len(raw)])
    if R <= q < nxt:
        print('q inside base record', b, bn[b][bhi['名称']], 'R', hex(R), 'R+off', hex(q - R), 'record len', nxt - R)
