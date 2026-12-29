# -*- coding: utf-8 -*-
"""分析 base 记录里的武将列表结构（只读，不改文件）"""
import os, struct, collections

ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
RAW = os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin')
raw = open(RAW, 'rb').read()

# officer export
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t')
orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}
hi = {n: j for j, n in enumerate(oh)}

# base export
bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t')
brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}

# officer record starts/k
cands = [o for o in range(0, len(raw) - 0x40)
         if raw[o + 0x16:o + 0x1b] == b'dummy' and raw[o + 0x29:o + 0x2e] == b'dummy']
blocks = []
cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500:
        blocks.append(cur); cur = [s]
    else:
        cur.append(s)
blocks.append(cur)
orecs = {}
for blk, (lo, hi2) in zip(blocks[2:], [(0, 1910), (1930, 1960), (2100, 2180), (2300, 2366)]):
    for s, sq in zip(blk, range(lo, hi2)):
        r = byseq[sq]
        target = bytes(int(r[18 + c]) for c in range(4))
        found = next(off for off in (0x92, 0x94, 0x96, 0x98) if raw[s + off:s + off + 4] == target)
        orecs[sq] = (s, (found - 0x92) // 2)

def ou16(sq, off):
    s, k = orecs[sq]
    return struct.unpack_from('<H', raw, s + off + 2 * k)[0]

# map officer -> base id (original)
off2base = {}
base2offs = collections.defaultdict(list)
loc2id = {r[bhi['名称']]: int(r[0]) for r in brows}
for sq in orecs:
    loc = byseq[sq][hi['所在']]
    bid = loc2id.get(loc)
    off2base[sq] = bid
    if bid is not None:
        base2offs[bid].append(sq)
# cross-check with 0x7e
bad = [sq for sq in orecs if ou16(sq, 0x7E) != (off2base[sq] if off2base[sq] is not None else 0)]
print('export loc vs 0x7e mismatches:', len(bad), bad[:5])

# base starts (pop/loy)
name2seq = {r[1]: int(r[0]) for r in orows}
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
        c = name2seq[r[bhi['城主']]]
        hits = [q for q in hits if struct.unpack_from('<H', raw, q - 0x60 + 0x40)[0] == c]
    bst[bid] = hits[0] - 0x60
print('base starts:', len(bst))

# For base 0 list vs export
print('\n--- base 0 record head ---')
s0 = bst[0]
for i in range(0, 0x50, 16):
    print(f'{i:02x}: ' + raw[s0 + i:s0 + i + 16].hex(' '))
print('export officers at base0:', sorted(base2offs[0]))
print('base0 +0x10 u32 =', struct.unpack_from('<I', raw, s0 + 0x10)[0])
n = struct.unpack_from('<I', raw, s0 + 0x10)[0]
print('ids at +0x14:', [struct.unpack_from('<H', raw, s0 + 0x14 + 2 * i)[0] for i in range(min(n + 2, 20))])

# For base 16
s16 = bst[16]
print('\n--- base 16 record head ---')
for i in range(0, 0x50, 16):
    print(f'{i:02x}: ' + raw[s16 + i:s16 + i + 16].hex(' '))
print('export officers at base16:', sorted(base2offs[16]))
print('base16 +0x04 u32 =', struct.unpack_from('<I', raw, s16 + 0x04)[0])

# search contiguous officer ids of base16 within record head
offs16 = sorted(base2offs[16])
for length in range(len(offs16), 0, -1):
    for start in range(0, len(offs16) - length + 1):
        seq = offs16[start:start + length]
        pat = b''.join(struct.pack('<H', x) for x in seq)
        q = raw.find(pat, s16, s16 + 0x200)
        if q >= 0:
            print('base16 found seq len', length, 'subset', seq, 'at', hex(q - s16))
            break
