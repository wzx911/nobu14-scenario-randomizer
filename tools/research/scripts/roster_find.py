# -*- coding: utf-8 -*-
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()

ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh)}

bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}
name2seq = {r[1]: int(r[0]) for r in orows}

# base starts via pop/loy
bst = {}
for r in brows:
    bid = int(r[0])
    pat = struct.pack('<II', int(r[bhi['人口']]), int(r[bhi['民忠']]))
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    if len(hits) > 1:
        c = name2seq[r[bhi['城主']]]
        hits = [q for q in hits if struct.unpack_from('<H', raw, q - 0x60 + 0x40)[0] == c]
    bst[bid] = hits[0] - 0x60
order = sorted(bst, key=lambda b: bst[b])
print('bases', len(order), 'first', hex(bst[order[0]]), 'last', hex(bst[order[-1]]))

# expected officers per base
base_offs = {}
for r in brows:
    bid = int(r[0])
    base_offs[bid] = sorted(sq for sq in byseq if byseq[sq][hi['所在']] == r[bhi['名称']])
covered = sum(len(v) for v in base_offs.values())
print('officers covered by bases:', covered, 'total 2086')

# find list per base: search for a run of u16 ids equal to expected ids (as a set in order)
def find_list(bid, st, en):
    exp = base_offs[bid]
    if not exp:
        return None
    n = len(exp)
    ids = [struct.unpack_from('<H', raw, o)[0] for o in range(st, en - 1, 2)]
    # find position of first id whose surrounding follows expected order? order unknown; use set match over sliding window of n
    expset = set(exp)
    for i in range(0, len(ids) - n + 1):
        window = ids[i:i + n]
        if set(window) == expset and len(set(window)) == n:
            return st + 2 * i
    # try even alignment offset 1
    ids = [struct.unpack_from('<H', raw, o)[0] for o in range(st + 1, en - 1, 2)]
    for i in range(0, len(ids) - n + 1):
        window = ids[i:i + n]
        if set(window) == expset and len(set(window)) == n:
            return st + 1 + 2 * i
    return None

res = []
for i, bid in enumerate(order):
    st = bst[bid]
    en = bst[order[i + 1]] if i + 1 < len(order) else len(raw)
    loc = find_list(bid, st, en)
    res.append((bid, st, en - st, len(base_offs[bid]), loc, (loc - st) if loc else None))

found = [x for x in res if x[4]]
print('lists found', len(found), 'of', len(res))
notfound = [x for x in res if not x[4]]
print('not found bases:', [(x[0], brows[[int(r[0]) for r in brows].index(x[0])][bhi['名称']], x[3], x[2]) for x in notfound][:10], 'count', len(notfound))
for x in found[:12]:
    bid, st, size, n, loc, rel = x
    print('bid %3d name=%-8s size=%#x n=%2d listrel=%s' % (bid, brows[[int(r[0]) for r in brows].index(bid)][bhi['名称']], size, n, hex(rel) if rel is not None else None))
print('rel distribution:', collections.Counter(x[5] for x in found).most_common(15))
print('size - 2n distribution:', collections.Counter(x[2] - 2 * x[3] for x in res).most_common(10))

# check index of base offsets before first base
print('\n--- search base offset table near first base ---')
first = bst[order[0]]
for span in (0x4000, 0x10000, 0x40000):
    region = raw[max(0, first - span):first]
    hits = []
    for k in range(len(region) - 4):
        v = struct.unpack_from('<I', region, k)[0]
        if v == first:
            hits.append(max(0, first - span) + k)
    print('span', hex(span), 'u32==first hits', [hex(x) for x in hits[:10]])
# search for u32 values equal to second base start
for idx in (1, 2, 3):
    v = bst[order[idx]]
    locs = [k for k in range(0, len(raw) - 4, 4) if struct.unpack_from('<I', raw, k)[0] == v]
    print('u32==base%d start hits' % order[idx], [hex(x) for x in locs[:10]], 'count', len(locs))
