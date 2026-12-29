# -*- coding: utf-8 -*-
"""分析 gap list 的语义：与 officer 军团/所在/force 的关系"""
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

# force id per officer via raw (u16 at officer + 0x76 + 2k), but here use export 军团 name.
# force name of base owner: from base export column '势力'? print base export header
print('base header:', bh)
print('base row 0:', brows[0])

# find R per base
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

def find_R(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); P = pop_pos[b]
    for cp in range(P - 0x400, P - 0x20, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            return cp - 0x10, n
    return None, None

gaps = {}
for b in order:
    R, n = find_R(b)
    if R is None: continue
    g = raw[R + 0x14 + 2*n:pop_pos[b] - 0x24]
    # find any count list anywhere: c u32 + c u16 ending at len(g) - tailzeros? scan for structure
    best = None
    for s in range(0, len(g) - 4, 2):
        c = struct.unpack_from('<I', g, s)[0]
        if c <= 100 and s + 4 + 2*c <= len(g) and all(x == 0 for x in g[s + 4 + 2*c:]):
            ids = [struct.unpack_from('<H', g, s + 4 + 2*j)[0] for j in range(c)]
            if all(i in byseq for i in ids):
                # prefer earliest s? record all
                if best is None or (c > best[1]):
                    best = (s, c, ids)
    if best: gaps[b] = best

print('gaps parsed', len(gaps), 'of', len(order))
# distributions of s
print('s distribution', collections.Counter(v[0] for v in gaps.values()).most_common(10))
# relationship: for gap ids: status, 所在, 军团 vs base owner force
stat = collections.Counter()
same_force = 0; diff_force = 0; same_base = 0; diff_base = 0; total = 0
for b, (s, c, ids) in gaps.items():
    own_force = bn[b][bhi.get('势力', 0)] if '势力' in bhi else None
    for i in ids:
        r = byseq[i]; total += 1
        stat[(r[hi['身分']], 'samebase' if r[hi['所在']] == bn[b][bhi['名称']] else 'otherbase')] += 1
print('gap ids status/base:', stat.most_common(15))
# check their 军团 vs base's owner force (find force name column)
print('base cols:', [c for c in bh])
# force of base from raw: R+0x3e ... but earlier verify failed; get from base export if present
# print sample rows of gap ids with full fields of interest
for b in order[:6]:
    if b in gaps:
        s, c, ids = gaps[b]
        print('\nbase', b, bn[b][bhi['名称']], 'gap ids', ids)
        for i in ids:
            r = byseq[i]
            print('  ', i, r[hi['名称']], '军团=', r[hi['军团']], '所在=', r[hi['所在']], '身分=', r[hi['身分']], '仕官年=', r[hi['仕官年']])
