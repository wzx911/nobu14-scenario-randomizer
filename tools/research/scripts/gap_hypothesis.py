# -*- coding: utf-8 -*-
"""比较 base 主名单 / gap 名单 / 势力 成员，推断 gap 名单语义"""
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

# officer located base name -> base id
loc2base = {bn[b][bhi['名称']]: b for b in order}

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

def find_header(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); P = pop_pos[b]
    for cp in range(P - 0x400, P - 0x20, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            R = cp - 0x10
            gap = raw[R + 0x14 + 2*n: P - 0x24]
            return R, n, ids, gap
    return None, None, None, None

def parse_gap(gap):
    best = None
    for s in range(0, len(gap) - 4, 2):
        c = struct.unpack_from('<I', gap, s)[0]
        if c <= 100 and s + 4 + 2*c <= len(gap) and all(x == 0 for x in gap[s + 4 + 2*c:]):
            ids = [struct.unpack_from('<H', gap, s + 4 + 2*j)[0] for j in range(c)]
            if all(i in byseq for i in ids):
                if best is None or c > best[1]:
                    best = (s, c, ids)
    return best

# clan officers by 军团 name
clan_members = collections.defaultdict(set)
for sq, r in byseq.items():
    if r[hi['军团']]:
        clan_members[r[hi['军团']]].add(sq)

# force -> daimyo name / base owner clan: base export 军团 column = clan name (e.g. 蛎崎季广?? in base row 0 军团 col = 蛎崎季广). Yes base 军团 = clan leader name.
# map base owner clan = bn[b][bhi['军团']]
info = {}
for b in order:
    R, n, ids, gap = find_header(b)
    g = parse_gap(gap)
    info[b] = (R, n, ids, gap, g)

# H1: gap == clan_members[owner clan] minus main roster?
print('base owner clan col sample:', [(b, bn[b][bhi['军团']]) for b in order[:5]])
stat = collections.Counter()
for b in order:
    R, n, ids, gap, g = info[b]
    clan = bn[b][bhi['军团']]
    owner = clan_members.get(clan, set())
    maing = set(ids)
    if g:
        gids = set(g[2])
        stat['gap_subset_of_clan'] += (gids <= owner)
        stat['gap_eq_clan'] += (gids == owner)
        stat['gap_eq_clan_minus_main'] += (gids == owner - maing)
        stat['n_gap'] += 1
        stat['gap_overlap_main'] += len(gids & maing)
    stat['owner_clan_size>0'] += (len(owner) > 0)
print(stat)
# check base 57 鸟取城 specifically
b57 = 57
R, n, ids, gap, g = info[b57]
print('\nbase57', bn[b57][bhi['名称']], 'owner clan', bn[b57][bhi['军团']], 'main n', n, ids)
print('gap', gap.hex(' '))
print('clan members', sorted(clan_members.get(bn[b57][bhi['军团']], set())))
if g:
    print('gap ids', g[2])
# check base 0
for b in (0, 1, 4, 17, 57):
    R, n, ids, gap, g = info[b]
    clan = bn[b][bhi['军团']]
    print('\nbase', b, bn[b][bhi['名称']], 'clan', clan, 'clan size', len(clan_members.get(clan, set())))
    print(' main', ids)
    print(' gap ', (g[2] if g else None), 'gap statuses', [(byseq[i][hi['身分']], byseq[i][hi['军团']], byseq[i][hi['所在']]) for i in (g[2] if g else [])])
    print(' clan members statuses', [(byseq[i][hi['名称']], byseq[i][hi['身分']], byseq[i][hi['所在']]) for i in sorted(clan_members.get(clan, set()))][:20])
