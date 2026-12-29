# -*- coding: utf-8 -*-
"""检查 base 记录 +0x10 计数 / +0x14 武将列表 与记录长度关系"""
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

# base starts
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

# locate list in each base record
bad_count = 0; bad_list = 0; not_found = []
size_info = []
for i, bid in enumerate(order):
    st = bst[bid]
    nxt = bst[order[i + 1]] if i + 1 < len(order) else None
    size = (nxt - st) if nxt else None
    r = brows[bid]
    # expected officers located here
    exp = sorted(sq for sq in byseq if byseq[sq][hi['所在']] == r[bhi['名称']])
    # count at +0x10
    cnt = struct.unpack_from('<I', raw, st + 0x10)[0]
    if cnt > 400 or st + 0x14 + 2 * cnt > len(raw):
        print('bad cnt base', bid, r[bhi['名称']], 'st', hex(st), 'cnt', cnt, 'exp', len(exp))
        continue
    if cnt != len(exp):
        bad_count += 1
    # list at +0x14
    lst = [struct.unpack_from('<H', raw, st + 0x14 + 2 * j)[0] for j in range(cnt)]
    if sorted(lst) != exp:
        bad_list += 1
    size_info.append((bid, size, cnt, len(exp)))
print('bases where count != located count:', bad_count, ' list != located list:', bad_list)
print('bad examples:')
n = 0
for i, bid in enumerate(order):
    st = bst[bid]; r = brows[bid]
    exp = sorted(sq for sq in byseq if byseq[sq][hi['所在']] == r[bhi['名称']])
    cnt = struct.unpack_from('<I', raw, st + 0x10)[0]
    lst = [struct.unpack_from('<H', raw, st + 0x14 + 2 * j)[0] for j in range(cnt)]
    if cnt != len(exp) or sorted(lst) != exp:
        print(' base', bid, r['名称'], 'count', cnt, 'located', len(exp), 'list==exp', sorted(lst) == exp)
        n += 1
        if n > 12: break

print('\nsize vs count sample:')
for x in size_info[:12]:
    print('  bid %d size %s cnt %d exp %d' % x)
# check formula size = A + 2*cnt + pad?
sizes = [(s, c) for (_, s, c, _) in size_info if s is not None]
print('sizes range', min(s for s, c in sizes), max(s for s, c in sizes), 'counts range', min(c for c, _ in sizes) if False else min(c for s, c in sizes), max(c for s, c in sizes))
# linear fit size = a + 2*cnt
res = collections.Counter(s - 2 * c for s, c in sizes)
print('size - 2*count distribution:', res.most_common(10))
