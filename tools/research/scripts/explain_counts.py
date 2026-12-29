# -*- coding: utf-8 -*-
"""量化：三家的 45/35/18 构成；新/旧浪人拆分；各方案下的势力人数。"""
import os, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'

def load(p):
    ls = open(p, encoding='utf-8').read().splitlines()
    h = ls[0].split('\t'); rows = [l.split('\t') for l in ls[1:] if l.strip()]
    return h, rows
h, v2 = load(os.path.join(ROOT, 'work', 'officers07_v2.txt'))
hi = {n: j for j, n in enumerate(h) if n}
by2 = {int(r[0]): r for r in v2}
h0, v1 = load(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'))
hi0 = {n: j for j, n in enumerate(h0) if n}
by0 = {int(r[0]): r for r in v1}
bh, brows = load(os.path.join(ROOT, 'work', 'bases07_v2.txt'))
bhi = {n: j for j, n in enumerate(bh) if n}
base_owner = {r[bhi['名称']]: r[bhi['军团']] for r in brows}
base_of = {int(r[0]): r for r in brows}
name2bid = {r[bhi['名称']]: int(r[0]) for r in brows}

clans = ['织田信长', '德川家康', '上杉谦信']
for clan in clans:
    own_bases = [n for n, o in base_owner.items() if o == clan]
    force_一般 = [sq for sq in by2 if by2[sq][hi['军团']] == clan and by2[sq][hi['身分']] == '一般']
    force_公主 = [sq for sq in by2 if by2[sq][hi['军团']] == clan and by2[sq][hi['身分']] == '公主']
    # ronin located at clan bases: new (orig 一般) vs old (orig 浪人)
    ron_new = [sq for sq in by2 if by2[sq][hi['身分']] == '浪人' and by2[sq][hi['所在']] in own_bases and by0[sq][hi0['身分']] == '一般']
    ron_old = [sq for sq in by2 if by2[sq][hi['身分']] == '浪人' and by2[sq][hi['所在']] in own_bases and by0[sq][hi0['身分']] == '浪人']
    print(clan, 'bases', len(own_bases), own_bases)
    print('   força一般', len(force_一般), [by2[s][hi['名称']] for s in force_一般][:20])
    print('   força公主', len(force_公主), [by2[s][hi['名称']] for s in force_公主])
    print('   ronin new', len(ron_new), 'old', len(ron_old), 'total', len(ron_new)+len(ron_old))
    print('   16+公主+浪人 =', len(force_一般)+len(force_公主)+len(ron_new)+len(ron_old))
print()
# how many new ronin vs old ronin per clan across all clans
allnew = collections.Counter(); allold = collections.Counter()
for sq, r in by2.items():
    if r[hi['身分']] == '浪人':
        bn = r[hi['所在']]; cl = base_owner.get(bn)
        if cl:
            (allnew if by0[sq][hi0['身分']] == '一般' else allold)[cl] += 1
print('new ronin per clan top:', allnew.most_common(10))
print('old ronin per clan top:', allold.most_common(10))
# options totals
pool = [sq for sq in by2 if by2[sq][hi['身分']] == '一般' and by2[sq][hi['名称']] != by2[sq][hi['军团']]]
print('non-daimyo 一般:', len(pool))
print('非大名 一般 + 原浪人:', len(pool) + 103)
print('76*15 =', 76*15, ' 76*21=', 76*21, ' 76*22=', 76*22)
print('all-average with pool 1630: quotient', 1630 // 76, 'rem', 1630 % 76)
print('all-average with 1733: quotient', 1733 // 76, 'rem', 1733 % 76)
