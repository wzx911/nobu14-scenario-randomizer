# -*- coding: utf-8 -*-
"""arr3 进一步：是否本城城主/奉行、是否居城、与据点关系；以及 base 记录 arr3 在游戏语义中的线索。"""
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
loc2base = {bn[b][bhi['名称']]: b for b in order}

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
            R = cp - 0x10
            return R, ids, lists
    return None, None, None
rec = {}
for b in order:
    R, ids, lists = parse(b)
    rec[b] = (R, ids, lists)
# biggest arr3
big = sorted(((len(rec[b][2][3]), b) for b in order), reverse=True)[:8]
print('largest arr3:', big)
for cnt, b in big[:4]:
    print('\nbase', b, bn[b][bhi['名称']], 'owner', bn[b][bhi['军团']], 'mainn', len(rec[b][1]))
    for i in rec[b][2][3]:
        r = byseq[i]
        print('  ', i, r[hi['名称']], r[hi['身分']], '军团', r[hi['军团']], '所在', r[hi['所在']], '生', r[hi['生年']], '没', r[hi['没年']], '仕官', r[hi['仕官年']], '血族', r[hi['血族']])

all3 = [(b, i) for b in order for i in rec[b][2][3]]
# arr3 officer's own base seat?
seat = {}
for b in order:
    if bn[b][bhi['城主']] == bn[b][bhi['军团']]:
        seat[bn[b][bhi['军团']]] = b
loc_seat = 0; loc_nonseat = 0; loc_none = 0
for b, i in all3:
    r = byseq[i]
    lb = loc2base.get(r[hi['所在']])
    if lb is None: loc_none += 1
    elif lb in seat.values(): loc_seat += 1
    else: loc_nonseat += 1
print('\narr3 officer located at some seat base:', loc_seat, 'nonseat:', loc_nonseat, 'none:', loc_none)
# arr3 officer is castellan of own base?
cast = 0
for b, i in all3:
    r = byseq[i]
    lb = loc2base.get(r[hi['所在']])
    if lb is not None and bn[lb][bhi['城主']] == r[hi['名称']]: cast += 1
print('arr3 officer is castellan of own base:', cast)
# sum of main list sizes after our change would be 76 daimyo + 1140 = 1216... original 1706? Actually main lists = all 一般 at bases (1864? no).
print('total original 一般 at bases:', sum(len(rec[b][1]) for b in order))
# check whether arr3 officers are the '一般' officers whose 所在 base is the SAME as their 军团 daimyo's base? that would be seat; we computed loc_seat counts.
# check any pattern by clan of arr3 vs base owner clan relation
owner = {b: bn[b][bhi['军团']] for b in order}
print('arr3 clan == some seat clan?', collections.Counter(byseq[i][hi['军团']] in seat for b, i in all3))
# arr3 might be officers that are 親族 of owner clan? bloodline compare
same_blood = 0
for b, i in all3:
    r = byseq[i]
    if any(byseq[s][hi['血族']] == r[hi['血族']] for s in rec[b][1]): same_blood += 1
print('arr3 same bloodline as someone in base main:', same_blood)
# Do arr3 officers have 军团 whose daimyo's seat is adjacent to base? no adjacency info.
# print for base 0 arr3 officer's clan seat base and relation to base 0
for b, i in all3[:5]:
    r = byseq[i]
    print('base', b, bn[b][bhi['名称']], 'owner', owner[b], '|| arr3', byseq[i][hi['名称']], 'clan', r[hi['军团']], 'clan seat base', seat.get(r[hi['军团']]), 'own loc base', loc2base.get(r[hi['所在']]))
