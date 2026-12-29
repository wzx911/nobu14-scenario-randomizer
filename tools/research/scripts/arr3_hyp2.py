# -*- coding: utf-8 -*-
"""测试 arr3 的更多假设：生卒年、登场年、血族、相性等。"""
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
def parse_arr3(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); p0 = P[b]
    for cp in range(p0 - 0x500, p0 - 0x20, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            pos = cp + 4 + 2*n
            out = []
            for k in range(4):
                c = struct.unpack_from('<I', raw, pos)[0]
                out.append([struct.unpack_from('<H', raw, pos + 4 + 2*j)[0] for j in range(c)])
                pos += 4 + 2*c
            return out[3]
    return None
arr3 = {}; all3 = set()
for b in order:
    arr3[b] = parse_arr3(b); all3 |= set(arr3[b])
print('arr3 total', len(all3))
for f in ('生年', '登场年', '没年', '血族', '相性', '创造性', '統率', '格付', '主な登場国'):
    ca = collections.Counter(byseq[i][hi[f]] for i in all3)
    co = collections.Counter(byseq[i][hi[f]] for i in set(byseq) - all3)
    print(f, 'arr3 top:', ca.most_common(5), '| rest top:', co.most_common(3))
# 没年 < 1615?
print('arr3 with 没年 < 1615:', sum(1 for i in all3 if byseq[i][hi['没年']].isdigit() and int(byseq[i][hi['没年']]) < 1615))
print('arr3 with 生年 > 1615:', sum(1 for i in all3 if byseq[i][hi['生年']].isdigit() and int(byseq[i][hi['生年']]) > 1615))
print('arr3 with 登场年 > 1615:', sum(1 for i in all3 if byseq[i][hi['登场年']].isdigit() and int(byseq[i][hi['登场年']]) > 1615))
# check 主な登場国 matches base province? Need base province unknown. Skip.
# check if arr3 officers are the ones with 仕官年 == 1615 (all active have that?) compare
print('all officers 仕官年 dist:', collections.Counter(r[hi['仕官年']] for r in orows).most_common(5))
# check if arr3 are specifically officers NOT in any main list (i.e., no base list contains them)? 
# main lists = officers with 所在 base & 一般. Officers with 所在 blank or not matching base names?
mainset = set(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] and any(bn[b][bhi['名称']] == byseq[sq][hi['所在']] for b in order))
print('general officers in some base main list:', len(mainset), 'arr3 ∩ main:', len(all3 & mainset), 'of', len(all3))
print('general officers NOT in any main list:', sum(1 for sq, r in byseq.items() if r[hi['身分']] == '一般') - len(mainset))
# statuses of not-in-main general
nomat = [sq for sq, r in byseq.items() if r[hi['身分']] == '一般' and sq not in mainset]
print('not-in-main statuses:', collections.Counter(byseq[sq][hi['身分']] for sq in nomat))
# maybe arr3 = officers with 所在 blank?
print('arr3 with blank 所在:', sum(1 for i in all3 if not byseq[i][hi['所在']]))
