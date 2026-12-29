# -*- coding: utf-8 -*-
"""arr3 vs base/owner 主な登場国"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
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
# Compare arr3 to '主な登場国' of owner vs arr3 officers
same_country = 0; tot = 0
for b in order:
    own = bn[b][bhi['城主']]
    orow = [r for r in orows if r[1] == own]
    oc = orow[0][hi['主な登場国']] if orow else ''
    for i in rec[b][2][3]:
        tot += 1
        if byseq[i][hi['主な登場国']] == oc: same_country += 1
print('arr3 officers same 主な登場国 as base castellan:', same_country, '/', tot)
# Compare arr3 to owner clan officers' 主な登場国
# Maybe arr3 = 武将 with 血族 == some relation to base? print unusual
# Look for '人质' - 血族? Actually check whether arr3 officers are 出嫁/養子 of owner clan (by 血族 equal to owner's?)
ownblood = 0
for b in order:
    orow = [r for r in orows if r[1] == bn[b][bhi['城主']]]
    ob = orow[0][hi['血族']] if orow else ''
    for i in rec[b][2][3]:
        if byseq[i][hi['血族']] == ob: ownblood += 1
print('arr3 same 血族 as castellan:', ownblood)
# check if arr3 officers share 血族 with any officer in base's clan (军团)
same_clan_blood = 0
for b in order:
    clan = bn[b][bhi['军团']]
    clan_blood = set(r[hi['血族']] for r in orows if r[hi['军团']] == clan)
    for i in rec[b][2][3]:
        if byseq[i][hi['血族']] in clan_blood: same_clan_blood += 1
print('arr3 same 血族 with any owner clan officer:', same_clan_blood)
# Print arr3 officers where 血族 equals clan's blood? e.g., 芦名 officer at base 0.
for b in (0, 4, 261):
    print('base', b, bn[b][bhi['名称']], bn[b][bhi['军团']], [(byseq[i][hi['名称']], byseq[i][hi['军团']], byseq[i][hi['血族']], byseq[i][hi['主な登場国']]) for i in rec[b][2][3]])
# What about 相性 closeness to owner? compute min diff
diffs = []
for b in order:
    orow = [r for r in orows if r[1] == bn[b][bhi['城主']]]
    ox = int(orow[0][hi['相性']]) if orow and orow[0][hi['相性']].isdigit() else None
    for i in rec[b][2][3]:
        v = byseq[i][hi['相性']]
        if v.isdigit() and ox is not None:
            d = abs(int(v) - ox); diffs.append(min(d, 100 - d))
print('arr3 相性 closeness to castellan: min', min(diffs), 'median', sorted(diffs)[len(diffs)//2], 'mean', sum(diffs)/len(diffs))
# Compare with all officers
alldiffs = []
for b in order:
    orow = [r for r in orows if r[1] == bn[b][bhi['城主']]]
    ox = int(orow[0][hi['相性']]) if orow and orow[0][hi['相性']].isdigit() else None
    for i in byseq:
        v = byseq[i][hi['相性']]
        if v.isdigit() and ox is not None:
            d = abs(int(v) - ox); alldiffs.append(min(d, 100 - d))
print('all officers 相性 closeness: mean', sum(alldiffs)/len(alldiffs))
