# -*- coding: utf-8 -*-
"""用 (base_id, castellan, building) 三元组定位所有 base 记录起点，并定位武将列表"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()

ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh)}
name2seq = {}
for r in orows: name2seq.setdefault(r[1], []).append(int(r[0]))

bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}
bn = {int(r[0]): r for r in brows}
order = sorted(bn)

# locate base start via pattern bid, castellan, building at +0x3c/+0x40/+0x42
starts = {}
fails = []
for bid in order:
    r = bn[bid]
    cseq = name2seq[r[bhi['城主']]][0]
    bld = int(r[bhi['建筑']])
    pat = struct.pack('<HHH', bid, cseq, bld)
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    starts[bid] = [q - 0x3c for q in hits]
    if len(hits) != 1: fails.append((bid, len(hits), [hex(x) for x in hits[:4]]))
print('pattern fails/multi:', len(fails), fails[:10])
# inspect hits count distribution
print('hits count distribution:', collections.Counter(len(v) for v in starts.values()))
# pick candidate where pop/loy are at variable offset: verify record boundary by checking next start
cand = {b: v[0] for b, v in starts.items() if len(v) >= 1}
srt = sorted(cand.values())
print('first', hex(srt[0]), 'last', hex(srt[-1]), 'count', len(srt), 'min gap', min(b - a for a, b in zip(srt, srt[1:])), 'max gap', max(b - a for a, b in zip(srt, srt[1:])))

# For each base, expected officers (general in original) at that base
base_general = {bid: [] for bid in order}
for sq, r in byseq.items():
    if r[hi['身分']] == '一般':
        # base id
        bid = None
        for b in order:
            if bn[b][bhi['名称']] == r[hi['所在']]: bid = b; break
        if bid is not None: base_general[bid].append(sq)

# find officer list: search within start+0x10 .. start+0x44 for sequence of general ids in any order
def find_list(bid, st):
    exp = base_general[bid]
    if not exp: return None
    expset = set(exp); n = len(exp)
    ids = [struct.unpack_from('<H', raw, o)[0] for o in range(st + 0x10, min(len(raw) - 1, st + 0x44), 2)]
    for i in range(0, len(ids) - n + 1):
        w = ids[i:i + n]
        if set(w) == expset and len(set(w)) == n:
            return st + 0x10 + 2 * i
    return None

found = {}; nf = []
for bid in order:
    st = cand[bid]
    loc = find_list(bid, st)
    if loc is None: nf.append((bid, bn[bid][bhi['名称']], len(base_general[bid])))
    else: found[bid] = loc
print('lists found', len(found), 'not found', len(nf), nf[:12])
rels = collections.Counter(found[b] - cand[b] for b in found)
print('list rel offsets:', rels.most_common(10))

# check list count field immediately before list: u16 at list-4?
okc = 0; badc = []
for bid, loc in found.items():
    n = len(base_general[bid])
    # look at bytes before for a u16 equal to n within 6 bytes
    vals = [struct.unpack_from('<H', raw, loc - k)[0] for k in (2, 4, 6)]
    if n in vals: okc += 1
    else: badc.append((bid, n, vals))
print('count near list matched:', okc, 'bad', len(badc), badc[:8])
