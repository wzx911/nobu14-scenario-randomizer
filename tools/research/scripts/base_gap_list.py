# -*- coding: utf-8 -*-
"""分析 base 记录里武将列表后面 gap 区域的内容：是否为第二个名单（如浪人/国人众/姬）"""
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

pop_pos = {}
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
    pop_pos[bid] = hits[0]

# parse base record R via count+ids search
def find_R(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); P = pop_pos[b]
    for cp in range(P - 0x400, P - 0x20, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            return cp - 0x10, n, ids
    return None, None, None

data = {}
for b in order:
    R, n, ids = find_R(b)
    gap_start = R + 0x14 + 2*n
    gap_end = pop_pos[b] - 0x24
    data[b] = (R, n, ids, raw[gap_start:gap_end])

# decode gap right-to-left as: zeros... then u32 count + ids?
for b in order[:12]:
    R, n, ids, gap = data[b]
    g = gap
    # find last nonzero region
    print('base %3d %-8s n=%2d gap=%d: %s' % (b, bn[b][bhi['名称']], n, len(g), g.hex(' ')))
    # try interpretation
    # scan from left for u32 count c followed by c u16 ids ending at gap end
    for s in range(0, len(g) - 4, 2):
        c = struct.unpack_from('<I', g, s)[0]
        if c <= 60 and s + 4 + 2*c == len(g):
            ids2 = [struct.unpack_from('<H', g, s + 4 + 2*j)[0] for j in range(c)]
            print('    candidate count=%d at +%d ids=%s' % (c, s, ids2))
            # check what those ids are
            for i2 in ids2:
                r = byseq.get(i2)
                print('       officer', i2, r[hi['名称']] if r else '?', r[hi['身分']] if r else '?', r[hi['所在']] if r else '?')

# systematic: try all bases
print('\n=== gap parse ===')
matches = collections.Counter()
bad = []
for b in order:
    R, n, ids, gap = data[b]
    ok = False
    for s in range(0, len(gap) - 4, 2):
        c = struct.unpack_from('<I', gap, s)[0]
        if c <= 100 and s + 4 + 2*c == len(gap):
            ids2 = [struct.unpack_from('<H', gap, s + 4 + 2*j)[0] for j in range(c)]
            ok = (s, c, ids2); break
    if ok:
        s, c, ids2 = ok
        kinds = collections.Counter((byseq[i][hi['身分']], byseq[i][hi['所在']]) for i in ids2 if i in byseq)
        matches[(c, tuple(sorted(k for k, _ in kinds)))] += 1
    else:
        bad.append((b, bn[b][bhi['名称']], gap.hex(' ')))
print('unparsed gaps:', len(bad), bad[:10])
print('matched count/status summary:', matches.most_common(15))

# What are the gap-list ids? compare with original ronin at that base
withlist = []
for b in order:
    R, n, ids, gap = data[b]
    for s in range(0, len(gap) - 4, 2):
        c = struct.unpack_from('<I', gap, s)[0]
        if c <= 100 and s + 4 + 2*c == len(gap):
            ids2 = [struct.unpack_from('<H', gap, s + 4 + 2*j)[0] for j in range(c)]
            withlist.append((b, c, ids2)); break
# check ronin at base per export (located there, status 浪人)
ronin_at = collections.defaultdict(list)
for sq, r in byseq.items():
    if r[hi['身分']] == '浪人':
        ronin_at[r[hi['所在']]].append(sq)
print('\ncompare gap list ids with ronin located at base (all statuses):')
for b, c, ids2 in withlist[:15]:
    nm = bn[b][bhi['名称']]
    print(' base %3d %-8s gap ids %s | ronin@base %s | statuses %s' % (b, nm, ids2, ronin_at.get(nm), [(byseq[i][hi['身分']], byseq[i][hi['名称']]) for i in ids2]))
