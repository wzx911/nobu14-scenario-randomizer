# -*- coding: utf-8 -*-
"""查看 gap（主名单后的第二个名单）指向的武将属性，推断其语义 (修正版: R 用搜索得到)"""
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

def find_R(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); p0 = P[b]
    for cp in range(p0 - 0x400, p0 - 0x20, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            return cp - 0x10, n, ids
    return None, None, None

bases = {}
for b in order:
    R, n, ids = find_R(b)
    P0 = P[b]
    gap = raw[R + 0x14 + 2*n: P0 - 0x24]
    best = None
    for s in range(0, len(gap) - 4, 2):
        c = struct.unpack_from('<I', gap, s)[0]
        if c <= 100 and s + 4 + 2*c <= len(gap) and all(x == 0 for x in gap[s + 4 + 2*c:]):
            ids2 = [struct.unpack_from('<H', gap, s + 4 + 2*j)[0] for j in range(c)]
            if all(i in byseq for i in ids2): best = (s, c, ids2)
    bases[b] = (R, n, ids, gap, best)
print('parsed', sum(1 for b in bases if bases[b][0] is not None))
print('pop-R dist:', collections.Counter(P[b]-bases[b][0] for b in bases if bases[b][0]).most_common(8))
print('gap len dist:', collections.Counter(len(bases[b][3]) for b in bases).most_common(10))

print('=== first 20 gap details ===')
for b in order[:20]:
    R, n, ids, gap, best = bases[b]
    print('base %3d %-8s owner=%-8s mainn=%2d gap=%s' % (b, bn[b][bhi['名称']], bn[b][bhi['军团']], n, gap.hex(' ')))
    if best:
        for i in best[2]:
            r = byseq[i]
            print('     gap id %4d %-10s 军团=%-8s 所在=%-8s 身分=%-4s 仕官=%s 状態=%s 捕縛=%s 旗=%s 馬印=%s' % (
                i, r[hi['名称']], r[hi['军团']], r[hi['所在']], r[hi['身分']], r[hi['仕官年']], r[hi['状態']], r[hi['捕縛']], r[hi['旗']], r[hi['马印']]))

cnt = collections.Counter()
for b in order:
    best = bases[b][4]
    if best:
        for i in best[2]: cnt[i] += 1
print('\ngap id frequency:', collections.Counter(cnt.values()).most_common(10))
print('most common gap ids:', cnt.most_common(15))
allg = set(cnt)
print('gap ids total', len(allg))
print('statuses:', collections.Counter(byseq[i][hi['身分']] for i in allg))
print('仕官年:', collections.Counter(byseq[i][hi['仕官年']] for i in allg).most_common(5))
# whether gap 一般 ids are in some main list (their actual base list) or not
inmain = collections.defaultdict(list)
for b in order:
    for i in bases[b][2]: inmain[i].append(b)
print('gap 一般 ids that appear in their own base main list:', sum(1 for i in allg if i in inmain))
print('gap ids appearing in any main list:', sum(1 for i in allg if i in inmain))
# For each gap id 一般, is it in owner clan's main list?
sameclan = diffclan = 0
for b in order:
    best = bases[b][4]
    if not best: continue
    ownclan = bn[b][bhi['军团']]
    for i in best[2]:
        if byseq[i][hi['身分']] == '一般':
            if byseq[i][hi['军团']] == ownclan: sameclan += 1
            else: diffclan += 1
print('一般 gap ids same clan as base owner:', sameclan, 'different:', diffclan)
# 浪人 gap ids located at base
sameb = sum(1 for b in order for i in (bases[b][4][2] if bases[b][4] else []) if byseq[i][hi['身分']] == '浪人' and byseq[i][hi['所在']] == bn[b][bhi['名称']])
print('浪人 gap ids located at base:', sameb)
# examine the most common gap ids attributes
print('\nmost common gap ids:')
for i, c in cnt.most_common(10):
    r = byseq[i]
    print(' ', i, r[hi['名称']], 'count', c, 'status', r[hi['身分']], '军团', r[hi['军团']], '所在', r[hi['所在']], '仕官', r[hi['仕官年']])
