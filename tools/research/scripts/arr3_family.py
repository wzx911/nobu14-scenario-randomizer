# -*- coding: utf-8 -*-
"""测试 arr3 与据点所属势力的亲族/血族/相性关系；并列 R 顺序"""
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
            return cp - 0x10, ids
    return None, None

rec = {}
for b in order:
    R, ids = find_main(b)
    n = len(ids); pos = R + 0x14 + 2*n
    lists = []
    for k in range(4):
        c = struct.unpack_from('<I', raw, pos)[0]
        lists.append([struct.unpack_from('<H', raw, pos + 4 + 2*j)[0] for j in range(c)])
        pos += 4 + 2*c
    rec[b] = dict(R=R, ids=ids, lists=lists, F=pos, P=P[b])
# base ids order
Rl = sorted((rec[b]['R'], b) for b in order)
print('R order first 80 base ids:', [b for _, b in Rl[:80]])
print('out-of-order positions:', [(i, b) for i, (_, b) in enumerate(Rl) if i != b][:20])

# F fields
print('\nF check (base id, force?, castellan, building):')
for b in order[:5]:
    F = rec[b]['F']
    vals = struct.unpack_from('<HHHH', raw, F)
    print(' base', b, 'F', hex(F), 'vals', vals, 'castellan', name2seq[bn[b][bhi['城主']]][0], 'building', bn[b][bhi['建筑']])
print('F+0==bid:', sum(1 for b in order if struct.unpack_from('<H', raw, rec[b]['F'])[0] == b), '/', len(order))
print('F+4==castellan:', sum(1 for b in order if struct.unpack_from('<H', raw, rec[b]['F'] + 4)[0] == name2seq[bn[b][bhi['城主']]][0]), '/', len(order))
print('F+6==building:', sum(1 for b in order if struct.unpack_from('<H', raw, rec[b]['F'] + 6)[0] == int(bn[b][bhi['建筑']])), '/', len(order))

# arr3 family/relation tests
all3 = [(b, i) for b in order for i in rec[b]['lists'][3]]
same_blood = 0; blood_any = 0; father = 0; adopt = 0; spouse = 0; same_tenno = 0
main_by_base = {b: set(rec[b]['ids']) for b in order}
for b, i in all3:
    r = byseq[i]
    base_officers = [byseq[s] for s in main_by_base[b]]
    if any(s[hi['血族']] == r[hi['血族']] for s in base_officers): same_blood += 1
    if any(s[hi['実父']] == r[hi['名称']] or s[hi['养父']] == r[hi['名称']] or s[hi['名称']] == r[hi['実父']] or s[hi['名称']] == r[hi['养父']] for s in base_officers): father += 1
    if any(s[hi['配偶']] == r[hi['名称']] or s[hi['名称']] == r[hi['配偶']] for s in base_officers): spouse += 1
print('\narr3 with same bloodline as base officers:', same_blood, '/', len(all3))
print('arr3 family link to base officers:', father, 'spouse', spouse)
# check r.実父/养父 values are names?
print('sample arr3 rows father fields:', [(byseq[i][hi['名称']], byseq[i][hi['実父']], byseq[i][hi['养父']], byseq[i][hi['血族']]) for b, i in all3[:5]])
# sample base officers blood
b = 0
print('base 0 officers blood:', [(byseq[s][hi['名称']], byseq[s][hi['血族']]) for s in rec[0]['ids']])
print('base 0 arr3:', [(byseq[i][hi['名称']], byseq[i][hi['血族']]) for i in rec[0]['lists'][3]])
