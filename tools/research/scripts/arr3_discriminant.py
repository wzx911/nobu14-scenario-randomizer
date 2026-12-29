# -*- coding: utf-8 -*-
"""逐字段比较 arr3 集合与其余武将，寻找强判别特征"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh) if n}
bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh) if n}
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
    hits = [q for q in hits if q >= 0x24 and struct.unpack_from('<H', raw, q - 0x24)[0] == bid]
    P[bid] = hits[0]
def parse(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); p0 = P[b]
    for cp in range(p0 - 0x600, p0 - 0x20, 2):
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
all3 = set(i for b in order for i in rec[b][2][3])
rest = set(byseq) - all3
print('arr3', len(all3), 'rest', len(rest))
fields = [n for n in hi if n not in ('序号', '名称', '姓読み', '名読み', '军团', '所在', '身分', '性別', '颜', '合戦顔', 'lp14C', '血族', '实父', '养父', '实母', '配偶', 'lp12C', 'lp134', '統率', '武勇', '知略', '政治', '战法', '保有家宝', '傷病', '生年', '登场年', '没年', '仕官年', '主な登場国', '相性', '創造力', '成長タイプ', '隠居', '病死', '信仰', '出自', '声', '格付', 'lp1F0_17', 'lp1F0_18', '士道', '必要忠誠', 'ＬＬ顔', '状態', '推薦', '不満', '捕縛', '马印', '旗', 'lp1E7')]
for f in fields:
    def dist(s):
        w = collections.Counter()
        for i in s:
            v = byseq[i][hi[f]]
            if v.isdigit(): w[('num', int(v))] += 1
            else: w[('str', v)] += 1
        return w
    da, dr = dist(all3), dist(rest)
    if f in ('相性', '統率', '武勇', '知略', '政治', '生年', '没年', '登场年', '仕官年', '創造力', '血族'):
        na = [int(byseq[i][hi[f]]) for i in all3 if byseq[i][hi[f]].isdigit()]
        nr = [int(byseq[i][hi[f]]) for i in rest if byseq[i][hi[f]].isdigit()]
        if na and nr:
            print('%-10s arr3 mean %.1f / rest mean %.1f | arr3 range %d-%d' % (f, sum(na)/len(na), sum(nr)/len(nr), min(na), max(na)))
    else:
        top_a = da.most_common(4); top_r = dr.most_common(4)
        if top_a != top_r: print('%-10s arr3 %s | rest %s' % (f, top_a, top_r))
# 战法 distribution
print('\n战法 arr3:', collections.Counter(byseq[i][hi['战法']] for i in all3).most_common(10))
print('战法 rest:', collections.Counter(byseq[i][hi['战法']] for i in rest).most_common(10))
print('格付 arr3:', collections.Counter(byseq[i][hi['格付']] for i in all3).most_common(8), 'rest:', collections.Counter(byseq[i][hi['格付']] for i in rest).most_common(8))
# 主な登場国
print('\n主な登場国 arr3:', collections.Counter(byseq[i][hi['主な登場国']] for i in all3).most_common(15))
print('主な登場国 rest:', collections.Counter(byseq[i][hi['主な登場国']] for i in rest).most_common(15))
# per base: owner clan officer count? relation to clan? check arr3 officer's clan appears in some list?
print('\nbases with arr3 & their owners:', [(b, bn[b][bhi['军团']], [byseq[i][hi['军团']] for i in rec[b][2][3]]) for b in order if rec[b][2][3]][:15])
