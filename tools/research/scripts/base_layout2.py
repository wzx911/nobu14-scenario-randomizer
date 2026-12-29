# -*- coding: utf-8 -*-
"""分析据点记录布局：列表后方 gap、pop 之后的 tail 结构"""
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

# pop positions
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

# verify base id at pop-0x24
ok = sum(1 for b in order if struct.unpack_from('<H', raw, pop_pos[b] - 0x24)[0] == b)
print('base id at pop-0x24:', ok, '/', len(order))

# R via pop-0x38-2n-gap; determine gap by scanning for count+ids before pop
def find_R(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); P = pop_pos[b]
    for cp in range(P - 0x400, P - 0x20, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            R = cp - 0x10
            gap = (P - 0x24) - (R + 0x14 + 2*n)
            return R, n, gap
    return None, None, None

Rs = {}
gaps = []
for b in order:
    R, n, gap = find_R(b)
    if R is None:
        print('FAIL base', b, bn[b][bhi['名称']])
    else:
        Rs[b] = R; gaps.append((b, n, gap))
print('R found', len(Rs))
print('gap distribution:', collections.Counter(g for _, _, g in gaps).most_common(15))
print('sample gaps:', gaps[:8])

# verify R header zeros
print('R+0..0x10 all zero:', all(not any(raw[Rs[b]:Rs[b]+0x10]) for b in Rs))
# verify starts increasing & consecutive-ish
srt = sorted((Rs[b], b) for b in Rs)
print('min gap between R:', min(srt[i+1][0]-srt[i][0] for i in range(len(srt)-1)))
# dump base 0 and 3 records from R to next R
for b in (0, 3):
    R = Rs[b]; nxt = min([Rs[c] for c in Rs if Rs[c] > R] or [len(raw)])
    P = pop_pos[b]
    print('\n=== base', b, bn[b][bhi['名称']], 'R', hex(R), 'pop', hex(P), 'pop-R', hex(P-R), 'next', hex(nxt), 'size', nxt-R)
    print('gap bytes from listend to baseid (R+0x14+2n .. pop-0x24):')
    a = R + 0x14 + 2*struct.unpack_from('<I', raw, R+0x10)[0]
    print(hex(a), 'to', hex(P-0x24), 'len', P-0x24-a, ':', raw[a:P-0x24].hex(' '))
    print('fields pop-0x24..pop+0x10:')
    print(raw[P-0x24:P+0x10].hex(' '))
    print('tail from pop:', nxt - P, 'bytes')
    tl = raw[P:nxt]
    for i in range(0, min(len(tl), 0x160), 16):
        print(f'  +{i:04x}: ' + tl[i:i+16].hex(' '))
