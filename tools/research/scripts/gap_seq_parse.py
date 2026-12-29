# -*- coding: utf-8 -*-
"""按顺序解析 base 记录里主名单后的各子名单，统计每个位置的语义。"""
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

# positions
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
                if c > 50 or pos + 4 + 2*c > len(g):
                    break
                ids2 = [struct.unpack_from('<H', g, pos + 4 + 2*j)[0] for j in range(c)]
                lists.append(ids2)
                pos += 4 + 2*c
            return R, n, ids, g, lists, pos, len(g)
    return None, None, None, None, None, None, None

ranged = []
for b in order:
    R, n, ids, g, lists, pos, glen = parse(b)
    ranged.append((b, R, n, ids, g, lists, pos, glen))
print('parse failures', sum(1 for x in ranged if x[1] is None))
print('list count distribution:', collections.Counter(len(x[5]) for x in ranged if x[5] is not None))
print('leftover bytes after parsed lists:', collections.Counter((x[7] - x[6]) for x in ranged if x[1] is not None).most_common(8))
# per index stats
allidx = collections.defaultdict(list)
for b, R, n, ids, g, lists, pos, glen in ranged:
    if lists is None: continue
    for idx, ids2 in enumerate(lists):
        allidx[idx].extend([(b, i) for i in ids2])
for idx in sorted(allidx):
    pairs = allidx[idx]
    stat = collections.Counter(byseq[i][hi['身分']] for b, i in pairs)
    samebase = sum(1 for b, i in pairs if byseq[i][hi['所在']] == bn[b][bhi['名称']])
    print('list idx', idx, 'entries', len(pairs), 'statuses', stat, 'samebase', samebase)
# first three bases lists content
for x in ranged[:5]:
    b, R, n, ids, g, lists, pos, glen = x
    print('\nbase', b, bn[b][bhi['名称']], 'main n', n, 'lists', lists)
    if lists:
        for idx, ids2 in enumerate(lists):
            if ids2:
                print('  idx', idx, [(i, byseq[i][hi['名称']], byseq[i][hi['身分']], byseq[i][hi['军团']], byseq[i][hi['所在']], byseq[i][hi['旗']], byseq[i][hi['马印']]) for i in ids2][:20])
