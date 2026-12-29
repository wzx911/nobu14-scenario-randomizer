# -*- coding: utf-8 -*-
"""arr3 假说测试：是否=已故、特典、未启用、或与 base 主的相性/外交关系"""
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
all3 = [(b, i) for b in order for i in rec[b][2][3]]
arr3set = set(i for b, i in all3)
print('arr3 total', len(all3), 'unique', len(arr3set))
# 没年<1615
dead3 = sum(1 for i in arr3set if byseq[i][hi['没年']].isdigit() and int(byseq[i][hi['没年']]) < 1615)
alive_rest = sum(1 for i in set(byseq) - arr3set if byseq[i][hi['没年']].isdigit() and int(byseq[i][hi['没年']]) < 1615)
print('arr3 dead(没年<1615):', dead3, '/', len(arr3set), '| rest dead:', alive_rest, '/', len(set(byseq)-arr3set))
# 特典 (生年1400, 没年1700)
spec = [i for i in arr3set if byseq[i][hi['生年']] == '1400' and byseq[i][hi['没年']] == '1700']
print('arr3 特典:', len(spec), spec[:10])
# '-' status in arr3
dash = [(b, i) for b, i in all3 if byseq[i][hi['身分']] == '-']
print('arr3 dash:', dash, [(byseq[i][hi['名称']], byseq[i][hi['生年']], byseq[i][hi['没年']], byseq[i][hi['军团']], byseq[i][hi['所在']]) for b, i in dash])
# 308? list all arr3 '-' details
# Is arr3 = officers of clan whose 当主 is...? Let's check each base: arr3 clan sets by base and base owner
print('\nper-base arr3 clan groups (first 20):')
for b in order[:20]:
    if rec[b][2][3]:
        clans = collections.Counter(byseq[i][hi['军团']] or '(blank)' for i in rec[b][2][3])
        print('base %3d %-8s owner=%-8s -> %s' % (b, bn[b][bhi['名称']], bn[b][bhi['军团']], dict(clans)))
# are arr3 officers all from ONE clan per base?
multi = sum(1 for b in order if len(set(byseq[i][hi['军团']] for i in rec[b][2][3])) > 1)
print('bases with arr3 from >1 clan:', multi)
# relation between base owner clan and arr3 clan: is arr3 clan the owner clan's 同盟? get 外交 from forces? skip
# Check whether each arr3 clan's daimyo seat base is adjacent to this base by id order (rough)
# check whether arr3 officers include the clan's daimyo (name==clan)
daim = sum(1 for b, i in all3 if byseq[i][hi['名称']] == byseq[i][hi['军团']] and byseq[i][hi['军团']])
print('arr3 officers that are daimyo (name==clan):', daim)
# check whether arr3 officers are all 城主 of their base? already 35
# Check if arr3 == officers whose 所在 is the castle of a clan that the base owner is 同盟 with... 
# Look at forces07 for 同盟 relations? forces export has 同盟势力数 only, not names. Maybe forces07_mod has 同盟 names?
# Let's see all arr3 for bases owned by 芦名 (base 6?) and who lists 芦名 officers
ln = [b for b in order if bn[b][bhi['军团']] in ('芦名盛氏',)]
print('\n芦名 owner bases:', [(b, bn[b][bhi['名称']]) for b in ln])
print('bases whose arr3 contains 芦名 officers:', [b for b in order if any(byseq[i][hi['军团']] == '芦名盛氏' for i in rec[b][2][3])])
print('bases whose arr3 contains 伊达 officers:', [b for b in order if any(byseq[i][hi['军团']] == '伊达政宗' for i in rec[b][2][3])])
print('bases whose arr3 contains 北条 officers:', [b for b in order if any(byseq[i][hi['军团']] == '北条氏康' for i in rec[b][2][3])])
print('bases whose arr3 contains 最上 officers:', [b for b in order if any(byseq[i][hi['军团']] == '最上义光' for i in rec[b][2][3])])
