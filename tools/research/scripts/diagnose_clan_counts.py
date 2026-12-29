# -*- coding: utf-8 -*-
"""诊断游戏里“某势力武将数”异常（德川45、上杉35、织田18+18浪人）的来源。"""
import os, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'

def load(p):
    ls = open(p, encoding='utf-8').read().splitlines()
    h = ls[0].split('\t')
    rows = [l.split('\t') for l in ls[1:] if l.strip()]
    return h, rows

# v2 officers / v2 bases
h, rows = load(os.path.join(ROOT, 'work', 'officers07_v2.txt'))
hi = {n: j for j, n in enumerate(h) if n}
by = {int(r[0]): r for r in rows}
bh, brows = load(os.path.join(ROOT, 'work', 'bases07_v2.txt'))
bhi = {n: j for j, n in enumerate(bh) if n}
# base owner clan (bases export 军团 column) and base name
base_owner = {int(r[0]): r[bhi['军团']] for r in brows}
base_name = {int(r[0]): r[bhi['名称']] for r in brows}
name2bid = {v: k for k, v in base_name.items()}

def clan_counts(clan):
    c = collections.Counter()
    bases = [b for b, o in base_owner.items() if o == clan]
    for sq, r in by.items():
        if r[hi['军团']] == clan:
            c['force_' + r[hi['身分']]] += 1
        if r[hi['身分']] == '浪人':
            bn = r[hi['所在']]
            if bn in name2bid and base_owner[name2bid[bn]] == clan:
                c['ronin_at_clan_bases'] += 1
        if r[hi['身分']] == '一般' and r[hi['军团']] != clan:
            bn = r[hi['所在']]
            if bn in name2bid and base_owner[name2bid[bn]] == clan:
                c['foreign_general_at_clan_bases'] += 1
    return c, bases

for clan in ('织田信长', '德川家康', '上杉谦信'):
    c, bases = clan_counts(clan)
    print('===', clan, 'bases', len(bases), dict(c))
    # detail: officers with 军团=clan by base
    per = collections.Counter(str(by[sq][hi['所在']]) for sq in by if by[sq][hi['军团']] == clan)
    print('  force officers by 所在:', dict(per))
    ron = collections.Counter(str(by[sq][hi['所在']]) for sq in by if by[sq][hi['身分']] == '浪人' and by[sq][hi['所在']] in name2bid and base_owner[name2bid[by[sq][hi['所在']]]] == clan)
    print('  ronin by 所在:', dict(ron))
    # generals from other clans at our bases
    fg = collections.Counter(str(by[sq][hi['所在']]) for sq in by if by[sq][hi['身分']] == '一般' and by[sq][hi['军团']] != clan and by[sq][hi['所在']] in name2bid and base_owner[name2bid[by[sq][hi['所在']]]] == clan)
    print('  foreign general by 所在:', dict(fg))
print()
# overall: any clan with many ronin at its bases or foreign generals at its bases
print('top clans by ronin at their bases:')
res = []
for clan in set(base_owner.values()):
    c, _ = clan_counts(clan)
    res.append((c['ronin_at_clan_bases'], c['force_一般'], c['force_公主'], c['foreign_general_at_clan_bases'], clan))
for x in sorted(res, reverse=True)[:15]: print('  ronin', x[0], '一般', x[1], '公主', x[2], 'foreign', x[3], x[4])
