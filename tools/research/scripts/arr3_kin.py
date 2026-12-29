# -*- coding: utf-8 -*-
"""测试 arr3 与亲属关系（実父/養父/配偶/血族）以及是否“该城所属大名的親族”"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh)}
print('col names containing 父/母/配/血:', [(j,n) for j,n in enumerate(oh) if any(k in n for k in ('父','母','配','血','兄','弟','子'))])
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
def parse(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); p0 = P[b]
    for cp in range(p0 - 0x500, p0 - 0x20, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            pos = cp + 4 + 2*n; lists = []
            for k in range(4):
                c = struct.unpack_from('<I', raw, pos)[0]
                lists.append([struct.unpack_from('<H', raw, pos + 4 + 2*j)[0] for j in range(c)])
                pos += 4 + 2*c
            return cp - 0x10, ids, lists
    return None, None, None
rec = {b: parse(b) for b in order}
all3 = [(b, i) for b in order for i in rec[b][2][3]]
# kinship
kin = 0; kin_examples = []
for b, i in all3:
    owner = bn[b][bhi['城主']]
    orow = byseq[name2seq[owner][0]] if owner in name2seq else None
    r = byseq[i]
    if orow is not None:
        for f in ('实父', '养父', '实母', '配偶'):
            if orow[hi[f]] == r[hi['名称']] or r[hi[f]] == orow[hi['名称']]:
                kin += 1; kin_examples.append((b, r[hi['名称']], owner, f, orow[hi[f]], r[hi[f]]))
                break
print('arr3 officers kin to base castellan:', kin, kin_examples[:10])
# Check if arr3 officer is from clan whose daimyo has 血族 equal to owner's 血族
same_blood_clan = 0
for b, i in all3:
    clan = byseq[i][hi['军团']]
    if not clan: continue
    ds = name2seq.get(clan, [])
    if ds:
        dr = byseq[ds[0]]
        orow = byseq[name2seq[bn[b][bhi['城主']]][0]]
        if dr[hi['血族']] == orow[hi['血族']]: same_blood_clan += 1
print('arr3 officer clan daimyo same blood as base castellan:', same_blood_clan)
# Check: maybe arr3 == generals that this castle can "move to"? Let's check their distances/base ids adjacency via 主な登場国
# Try: arr3 officer's 主な登場国 matches the 主な登場国 of base's 军团? 
match_country = 0; tot = 0
for b, i in all3:
    clan = byseq[i][hi['军团']]
    dc = None
    if clan in name2seq:
        dc = byseq[name2seq[clan][0]][hi['主な登場国']]
    if dc:
        tot += 1
        if byseq[i][hi['主な登場国']] == dc: match_country += 1
print('arr3 officer 主な登場国 == own clan daimyo 主な登場国:', match_country, '/', tot)
