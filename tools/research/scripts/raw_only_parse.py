# -*- coding: utf-8 -*-
"""纯 raw 解析验证：不依赖编辑器导出，仅从剧本 bin 还原全部信息。"""
import os, struct, collections, importlib.util
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
spec = importlib.util.spec_from_file_location('lwc_simple', os.path.join(ROOT, 'nobu14_analysis', 'lwc.py'))
L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)

src = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.orig.N14'), 'rb').read()
raw = L.lwc_decode(src[src.find(b'LWC\x1a'):])
print('raw len', len(raw))

# 1) officer record starts via dummy signature
cands = [o for o in range(len(raw) - 0x40)
         if raw[o + 0x16:o + 0x1b] == b'dummy' and raw[o + 0x29:o + 0x2e] == b'dummy']
print('cand count', len(cands))
# blocks
blocks = []; cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500: blocks.append(cur); cur = [s]
    else: cur.append(s)
blocks.append(cur)
print('blocks', [(hex(b[0]), len(b)) for b in blocks])

# 2) k from spacing inside blocks
def spacing_k(starts):
    out = {}
    for i, s in enumerate(starts):
        if i + 1 < len(starts):
            gap = starts[i + 1] - s
            if 0xCC <= gap <= 0xCC + 6 and (gap - 0xCC) % 2 == 0:
                out[s] = (gap - 0xCC) // 2
    return out
kmap = {}
for b in blocks[2:]:
    kmap.update(spacing_k(b))
print('k determined', len(kmap), collections.Counter(kmap.values()))
# remaining using last-of-block -> try previous
missing = [s for b in blocks[2:] for s in b if s not in kmap]
print('missing k', len(missing), [hex(x) for x in missing[:10]])
# for each missing, maybe detect by k in {0,1,2,3} via status byte valid
for s in missing:
    for k in range(4):
        if raw[s + 0x96 + 2*k] in (3, 6, 7, 8):
            kmap[s] = k; break
print('after guess', len(kmap), collections.Counter(kmap.values()))

# 3) statuses
stat = collections.Counter(raw[s + 0x96 + 2*k] for s, k in kmap.items())
print('status dist:', stat)
# 4) bases: parse slots
START, END = 0x143c0d, 0x2b7281
slots = []; pos = START
while pos < END:
    R = pos
    n = struct.unpack_from('<I', raw, R + 0x10)[0]
    ids = [struct.unpack_from('<H', raw, R + 0x14 + 2*i)[0] for i in range(n)]
    p = R + 0x14 + 2*n; lists = []
    for kk in range(4):
        c = struct.unpack_from('<I', raw, p)[0]
        lists.append([struct.unpack_from('<H', raw, p + 4 + 2*j)[0] for j in range(c)])
        p += 4 + 2*c
    F = p
    bid = struct.unpack_from('<H', raw, F)[0]
    force = struct.unpack_from('<H', raw, F + 2)[0]
    cast = struct.unpack_from('<H', raw, F + 4)[0]
    slots.append(dict(R=R, bid=bid, n=n, ids=ids, lists=lists, F=F, force=force, cast=cast))
    pos = F + 0x24 + 4611
print('slots', len(slots), pos == END)
# seat detection: castellan status==一般 and castellan's base == bid
officer_by_seq = {}
seq_sorted = sorted(kmap)
# map seq -> start: order is block order (1910 + 30 + 80 + 66)
starts_seq = blocks[2][:1910] + blocks[3] + blocks[4] + blocks[5]
print('starts_seq len', len(starts_seq))
seat = {}
for b in slots:
    c = b['cast']
    if c == 0xFFFF: continue
    if c in starts_seq:
        s = starts_seq[c]; k = kmap[s]
        if raw[s + 0x96 + 2*k] == 7:
            base = struct.unpack_from('<H', raw, s + 0x7E + 2*k)[0]
            force = struct.unpack_from('<H', raw, s + 0x76 + 2*k)[0]
            if base == b['bid'] and force == b['force']:
                seat[c] = b['bid']
print('seat daimyo detected:', len(seat))
print('seat base ids:', [seat[c] for c in list(seat)[:10]])
# compare with export daimyo names
ls = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
h = ls[0].split('\t'); rws = [l.split('\t') for l in ls[1:] if l.strip()]
hi = {n: j for j, n in enumerate(h) if n}
byseq = {int(r[0]): r for r in rws}
exp_seat = {sq: int(byseq[sq][hi['所在']]) if False else None for sq in seat}
# verify against export fields for detected daimyo
bad = 0
for c in seat:
    r = byseq[c]
    if r[hi['身分']] != '一般' or r[hi['名称']] != r[hi['军团']]:
        bad += 1
        if bad < 5: print('bad daimyo', c, r[hi['名称']], r[hi['军团']], r[hi['身分']])
print('bad seat candidates', bad)
# pool
pool = [c for c, s in enumerate(starts_seq) for k in [kmap[s]]
        if raw[s + 0x96 + 2*k] in (3, 6, 7) and c not in seat]
print('pool', len(pool), collections.Counter(raw[starts_seq[c] + 0x96 + 2*kmap[starts_seq[c]]] for c in pool))
