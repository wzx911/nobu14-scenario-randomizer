# -*- coding: utf-8 -*-
"""查看 gap 名单（base 记录里第二/第三个小名单）指向的武将详细信息，寻找与所属据点的关系。"""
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

# main roster & gap
def parse_base(b):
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
                    pos += 2; continue
                ids2 = [struct.unpack_from('<H', g, pos + 4 + 2*j)[0] for j in range(c)]
                if all(i in byseq for i in ids2):
                    lists.append((pos, ids2))
                    pos += 4 + 2*c
                else:
                    pos += 2
            return R, n, ids, g, lists
    return None, None, None, None, None

# Collect all gap lists
all_lists = []  # (base, pos, ids)
for b in order:
    R, n, ids, g, lists = parse_base(b)
    if R is None: continue
    for pos, ids2 in lists:
        all_lists.append((b, pos, ids2))
print('total gap lists', len(all_lists))
# classify by position
pos_dist = collections.Counter(pos for b, pos, ids in all_lists)
print('pos distribution', pos_dist.most_common(10))
# For each position offset, what's the composition?
for pos, cnt in pos_dist.most_common(6):
    st = collections.Counter()
    samebase = 0; tot = 0
    for b, pos2, ids in all_lists:
        if pos2 != pos: continue
        for i in ids:
            r = byseq[i]; st[r[hi['身分']]] += 1; tot += 1
            if r[hi['所在']] == bn[b][bhi['名称']]: samebase += 1
    print('pos', pos, 'lists', cnt, 'ids', tot, 'statuses', st, 'located-at-base', samebase)

# Print representative lists at pos 4 and pos 12/16 etc
for b, pos, ids in all_lists[:40]:
    print('base %3d pos %2d ids %s -> %s' % (b, pos, ids, [(byseq[i][hi['名称']], byseq[i][hi['身分']], byseq[i][hi['军团']], byseq[i][hi['所在']]) for i in ids]))
