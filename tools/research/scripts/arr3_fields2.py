# -*- coding: utf-8 -*-
"""检查 arr3 名单里 179 个武将的特征字段，判断它是什么集合"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = [c for c in ol[0].split('\t')]
orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}
rowlen = collections.Counter(len(r) for r in orows)
print('row lengths:', rowlen)
hi = {n: j for j, n in enumerate(oh)}
for k in ('推薦', '不満', '捕縛', '状態', '旗', '马印', 'lp1E7'):
    print('col', k, hi.get(k))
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
                lists.append([struct.unpack_from('<H', g, pos + 4 + 2*j)[0] for j in range(c)])
                pos += 4 + 2*c
            return R, n, ids, lists
    return None, None, None, None

arr3 = []; base3 = []
for b in order:
    R, n, ids, lists = parse(b)
    for i in lists[3]: arr3.append((b, i))

all3 = [i for b, i in arr3]
for f in ('推薦', '不満', '捕縛', '状態', '旗', '马印', 'lp1E7', 'lp1F0_17', 'lp1F0_18', 'ＬＬ顔', '士道'):
    if f not in hi: print('no col', f); continue
    ca = collections.Counter(byseq[i][hi[f]] for i in all3)
    co = collections.Counter(byseq[i][hi[f]] for i in set(byseq) - set(all3))
    print(f, 'arr3:', ca.most_common(6), '| rest:', co.most_common(4))
# check 捕縛 nonzero officers overall and whether they are arr3
cap = [i for i in byseq if byseq[i][hi['捕縛']] not in ('0', '')]
print('officers with 捕縛 nonzero:', len(cap), 'overlap arr3:', len(set(cap) & set(all3)))
# check 推薦 nonzero
for f in ('推薦', '不満', '状態'):
    if f in hi:
        nz = [i for i in byseq if byseq[i][hi[f]] not in ('0', '', '×', '○')]
        vals = collections.Counter(byseq[i][hi[f]] for i in byseq)
        print(f, 'value dist:', vals.most_common(8))
# check 血族/军团 of arr3 vs base owner relationships - is it maybe "推薦"? print editor values for a few
for b, i in arr3[:10]:
    r = byseq[i]
    print('base', b, bn[b][bhi['名称']], 'owner', bn[b][bhi['军团']], '| arr3', i, r[hi['名称']], '推荐', r[hi['推薦']] if '推薦' in hi else '?', '不满', r[hi['不満']], '捕縛', r[hi['捕縛']], '状態', r[hi['状態']])
