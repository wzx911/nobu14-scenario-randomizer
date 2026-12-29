# -*- coding: utf-8 -*-
"""查找 raw 中指向 base 记录的索引/偏移表；查看 base 段前后结构。"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()

# known base starts from exact parse:
# R for base 0 = 0x143c0d, base 278? use our known list regenerated quickly
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh)}
bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}
bn = {int(r[0]): r for r in brows}; order = sorted(bn)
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
def find_main(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); p0 = P[b]
    for cp in range(p0 - 0x500, p0 - 0x20, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            R = cp - 0x10
            pos = cp + 4 + 2*n
            lists = []
            for k in range(4):
                c = struct.unpack_from('<I', raw, pos)[0]
                lists.append([struct.unpack_from('<H', raw, pos + 4 + 2*j)[0] for j in range(c)])
                pos += 4 + 2*c
            return R, ids, lists
    return None, None, None
recs = {}
for b in order:
    R, ids, lists = find_main(b)
    recs[b] = dict(R=R, ids=ids, lists=lists, F=R+0x14+2*len(ids)+4*0, P=P[b])
# F = P-0x24
for b in order: recs[b]['F'] = P[b]-0x24
print('bases', len(recs))
Rs = sorted(recs[b]['R'] for b in order)
print('base R range', hex(Rs[0]), hex(Rs[-1]))
# search for u32 == R values anywhere in raw
for r in Rs[:3] + Rs[-2:]:
    pat = struct.pack('<I', r)
    pos = []; st = 0
    while True:
        q = raw.find(pat, st)
        if q < 0: break
        pos.append(q); st = q + 1
    print('R', hex(r), 'u32 hits', [hex(x) for x in pos[:10]], 'count', len(pos))
# maybe stored as 3-byte or offset relative to section start? search u32 == R - 0x143c0d (relative)
base0 = Rs[0]
for r in Rs[:3] + Rs[-2:]:
    for label, val in (('rel-to-first', r - base0), ('rel-to-basesec', r - 0x143c0d)):
        pat = struct.pack('<I', val); pos = []; st = 0
        while True:
            q = raw.find(pat, st)
            if q < 0: break
            pos.append(q); st = q + 1
        print('R', hex(r), label, 'hits', [hex(x) for x in pos[:5]], 'count', len(pos))
# check bytes before first R
print('\nbytes before first R (64):', raw[base0-64:base0].hex(' '))
# print region after last base record (tail ~4611) to see section following
lastR = Rs[-1]
# find likely end: P for that base + 4611
last_b = [b for b in order if recs[b]['R'] == lastR][0]
end = recs[last_b]['P'] + 4611
print('last base', last_b, 'P', hex(recs[last_b]['P']), 'end', hex(end), 'next bytes:', raw[end:end+80].hex(' '))
print('raw len', hex(len(raw)), 'remaining from end', len(raw) - end)
# look for a table/pattern in the remaining region: maybe other sections
print('\nremaining section start context:')
print('first 400 bytes after end:')
print(raw[end:end+400].hex(' '))
