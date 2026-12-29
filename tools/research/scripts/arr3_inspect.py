# -*- coding: utf-8 -*-
"""列出各 base 的第4个小名单(arr3)内容，尤其 清洲城 等，寻找规律"""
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
    P[bid] = hits[0]

def parse(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); p0 = P[b]
    for cp in range(p0 - 0x400, p0 - 0x20, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            R = cp - 0x10
            g = raw[cp + 4 + 2*n : p0 - 0x24]
            lists = []
            pos = 0
            while pos + 4 <= len(g):
                c = struct.unpack_from('<I', g, pos)[0]
                if c > 50 or pos + 4 + 2*c > len(g): break
                ids2 = [struct.unpack_from('<H', g, pos + 4 + 2*j)[0] for j in range(c)]
                lists.append(ids2)
                pos += 4 + 2*c
            return R, n, ids, lists
    return None, None, None, None

all3 = []
for b in order:
    R, n, ids, lists = parse(b)
    arr3 = lists[3] if lists else []
    arr1 = lists[1] if lists else []
    if arr3:
        all3.append((b, arr3))

print('bases with arr3:', len(all3), 'total entries', sum(len(x[1]) for x in all3))
print('arr3 size distribution:', collections.Counter(len(x[1]) for x in all3).most_common(10))
for b in (32, 33, 44, 17, 18, 4, 25):
    R, n, ids, lists = parse(b)
    print('\nbase', b, bn[b][bhi['名称']], 'owner', bn[b][bhi['军团']], 'main', n)
    for idx, ids2 in enumerate(lists):
        print('  arr', idx, 'n', len(ids2), ids2[:12])
    print('  arr3 details:')
    for i in lists[3]:
        r = byseq[i]
        print('    ', i, r[hi['名称']], r[hi['身分']], '军团', r[hi['军团']], '所在', r[hi['所在']], '仕官', r[hi['仕官年']], '血族', r[hi['血族']], '相性', r[hi['相性']], '格付', r[hi['格付']], '女', r[hi['性別']])

# For all arr3 entries: 所在 base id? distance to this base?
loc2b = {bn[b][bhi['名称']]: b for b in order}
dist = collections.Counter()
for b, ids in all3:
    for i in ids:
        lb = loc2b.get(byseq[i][hi['所在']])
        if lb is None: dist['none'] += 1
        else:
            d = abs(lb - b)
            dist['d<=5' if d <= 5 else ('d<=10' if d <= 10 else ('d<=20' if d <= 20 else 'd>20'))] += 1
print('\narr3 officer located-base distance to base:', dist)
# relation: same clan as something? count officers per owner clan in arr3
own_clan3 = collections.Counter()
for b, ids in all3:
    for i in ids:
        if byseq[i][hi['军团']] == bn[b][bhi['军团']]: own_clan3['own'] += 1
        elif byseq[i][hi['军团']]: own_clan3['other'] += 1
        else: own_clan3['blank'] += 1
print('arr3 relation to owner clan:', own_clan3)
# check 相性 difference with daimyo
for b, ids in all3[:3]:
    dam = bn[b][bhi['城主']]
    print('base', b, bn[b][bhi['名称']], 'daimyo', dam)
    rows = [r for r in orows if r[hi['名称']] == dam]
    if rows:
        d = rows[0]
        print(' daimyo 相性', d[hi['相性']], '血族', d[hi['血族']])
        for i in ids:
            r = byseq[i]; print('   ', r[hi['名称']], '相性', r[hi['相性']], '血族', r[hi['血族']])
