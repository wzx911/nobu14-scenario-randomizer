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

# pop/loy positions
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
print('pop_pos', len(pop_pos))

# general officers per base
base_gen = {b: [] for b in order}
for sq, r in byseq.items():
    if r[hi['身分']] == '一般':
        loc = r[hi['所在']]
        for b in order:
            if bn[b][bhi['名称']] == loc:
                base_gen[b].append(sq); break

info = {}; nf = []
for b in order:
    exp = base_gen[b]; n = len(exp); expset = set(exp)
    P = pop_pos[b]
    found = []
    for cp in range(P - 0x200, P + 0x40, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            found.append(cp)
    if len(found) == 1:
        info[b] = found[0]
    else:
        nf.append((b, bn[b][bhi['名称']], n, hex(P), [hex(x) for x in found]))
print('found', len(info), 'notfound/ambig', len(nf), nf[:15])

# relations: count_pos to pop_pos, record length
for b in order[:20]:
    if b in info:
        cp = info[b]; n = len(base_gen[b]); P = pop_pos[b]
        R = cp - 0x10
        print('bid %3d %-8s n=%2d countrel=%#x poprel=%#x (pop - listend=%#x)' % (b, bn[b][bhi['名称']], n, cp - R, P - R, P - (cp + 4 + 2*n)))
print('countrel dist', collections.Counter(info[b] - (pop_pos[b] - 0) for b in info).most_common(5))
# check fixed fields at R+0x3c base id, R+0x40 castellan, R+0x3e owner force
okid=okc=okf=0
for b in order:
    if b not in info: continue
    R = info[b] - 0x10
    if struct.unpack_from('<H', raw, R + 0x3c)[0] == b: okid += 1
    if struct.unpack_from('<H', raw, R + 0x40)[0] == name2seq[bn[b][bhi['城主']]][0]: okc += 1
print('R+0x3c==bid', okid, '/', len(info), 'R+0x40==castellan', okc, '/', len(info))
# record starts sorted by R
Rs = sorted((info[b]-0x10, b) for b in info)
print('first starts', [(hex(r), b) for r, b in Rs[:5]])
print('min gap', min(Rs[i+1][0]-Rs[i][0] for i in range(len(Rs)-1)), 'max gap', max(Rs[i+1][0]-Rs[i][0] for i in range(len(Rs)-1)))
# gap after list to pop distribution
print('pop - listend dist', collections.Counter(pop_pos[b] - (info[b] + 4 + 2*len(base_gen[b])) for b in info).most_common(10))
# R+0x3c fixed offset ok? means true record start yes
