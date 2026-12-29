# -*- coding: utf-8 -*-
"""分析 arr3 名单（base 记录第4个子名单）的 179 个武将整体属性，寻找它是什么集合"""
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
                lists.append([struct.unpack_from('<H', g, pos + 4 + 2*j)[0] for j in range(c)])
                pos += 4 + 2*c
            return R, n, ids, lists
    return None, None, None, None

a3 = {}; owners = {}
for b in order:
    R, n, ids, lists = parse(b)
    a3[b] = lists[3]
    owners[b] = bn[b][bhi['军团']]
allids = [i for b in order for i in a3[b]]
print('arr3 total', len(allids), 'unique', len(set(allids)))
# Compare fields distribution: arr3 vs others
fields = ['性別', '身分', '旗', '马印', '状態', '推荐', '不満', '捕縛', '隠居', '病死', '信仰', '出自', '声', '格付', '成長タイプ', '战法', '血族', '実父', '养父', '実母', '配偶', '仕官年', '登場年', '没年']
for f in fields:
    ca = collections.Counter(byseq[i][hi[f]] for i in allids)
    co = collections.Counter(byseq[i][hi[f]] for i in set(byseq) - set(allids))
    print(f, 'arr3:', ca.most_common(6), '| others:', co.most_common(4))
# Are arr3 ids exactly officers with something like 血族 nonzero?
print('\n血族 blank in arr3:', sum(1 for i in allids if byseq[i][hi['血族']] in ('', '0')))
# relations among arr3: are they all from clans that... let's see clan distribution
clan_cnt = collections.Counter(byseq[i][hi['军团']] for i in allids)
print('arr3 clan count distribution:', collections.Counter(clan_cnt.values()).most_common(6), 'clans', len(clan_cnt))
print('arr3 sample:', [(i, byseq[i][hi['名称']], byseq[i][hi['军团']], byseq[i][hi['身分']]) for i in allids[:20]])
# bases with arr3 vs base rank/owner
print('\nbases with arr3: ', len([b for b in order if a3[b]]))
# check base 19..25 etc
for b in order:
    if len(a3[b]) > 5:
        print('base', b, bn[b][bhi['名称']], 'owner', owners[b], 'arr3n', len(a3[b]), ' -> ', [(byseq[i][hi['名称']], byseq[i][hi['军团']], byseq[i][hi['所在']]) for i in a3[b]])
# Look for any correlation with owner force target / diplomacy? Print owners of arr3 ids' clans
print('\narr3 ids owner clans:', collections.Counter(byseq[i][hi['军团']] for i in allids).most_common(12))
print('base owners with arr3:', collections.Counter(owners[b] for b in order if a3[b]).most_common(12))
