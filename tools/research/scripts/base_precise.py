# -*- coding: utf-8 -*-
"""精确解析据点记录结构（X=记录起点, P=人口位置），并查找是否存在绝对偏移索引表。"""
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

# P = pop position (pop u32, loy u32)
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
        hits = [q for q in hits if struct.unpack_from('<H', raw, q - 0x24)[0] == bid]
    P[bid] = hits[0]
print('P found', len(P), 'base id verify at P-0x24:', sum(1 for b in order if struct.unpack_from('<H', raw, P[b] - 0x24)[0] == b))

# Find main list count position cp: count u32 then ids
def find_cp(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); p0 = P[b]
    for cp in range(p0 - 0x400, p0 - 0x20, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            return cp
    return None

records = {}
for b in order:
    cp = find_cp(b)
    assert cp is not None, b
    n = struct.unpack_from('<I', raw, cp)[0]
    ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
    pos = cp + 4 + 2*n
    blocks = []
    for k in range(4):
        c = struct.unpack_from('<I', raw, pos)[0]
        bid2 = [struct.unpack_from('<H', raw, pos + 4 + 2*j)[0] for j in range(c)]
        blocks.append((pos, c, bid2))
        pos += 4 + 2*c
    assert pos == P[b] - 0x24, (b, hex(pos), hex(P[b] - 0x24))
    R = cp - 0x10
    assert not any(raw[R:R+16]), b
    records[b] = dict(R=R, cp=cp, n=n, ids=ids, blocks=blocks, P=P[b], fixed_start=pos, end=None)

# end of record = next R (or raw end)
Rlist = sorted((records[b]['R'], b) for b in order)
for i, (R, b) in enumerate(Rlist):
    records[b]['nextR'] = Rlist[i+1][0] if i + 1 < len(Rlist) else None
print('first R', hex(Rlist[0][0]), 'last R', hex(Rlist[-1][0]), 'next after last', hex(records[order[-1]]['nextR']) if records[order[-1]]['nextR'] else None)
# Let's see what's between last record R and raw end, and whether the last base record's end is right before another section.
last_b = order[-1]
print('last base', last_b, 'P', hex(records[last_b]['P']), 'raw len', len(raw), 'remaining after R', len(raw) - records[last_b]['R'])

# sections: check bytes just before first R and after last record? Determine last record's end by comparing to what follows.
# Print region around len(raw)-?? maybe other sections after bases. Actually let's find where 'sections' might start: base records each ~4700; 278*4700=1.3M; BASE_START=0x143c0d=1.327M; so bases end around 2.65M; raw len 4.29M → another ~1.6M of other data after bases!
# So there IS more data after the base section. Find its boundary: maybe there's a section with a small header.
print('\n--- bytes around 2.65M ---')
print('raw length', hex(len(raw)))
# find where last base record ends: approximate last R + ~4700. Look for marker near records[last_b] end.
lr = records[last_b]['R']
print('last base R', hex(lr), 'region at R+4600..R+4800:')
print(raw[lr+4600:lr+4800].hex(' '))
# check if another section begins with zeros/dummy etc after last base.
# Search for dummy signature blocks / NEW sections pattern after last base
after = lr + 4800
print('bytes from', hex(after), ':', raw[after:after+64].hex(' '))
