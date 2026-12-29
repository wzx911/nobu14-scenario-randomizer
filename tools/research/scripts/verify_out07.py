# -*- coding: utf-8 -*-
"""核对输出文件：用编辑器导出的武将/据点列表对比原始导出。"""
import collections, sys

def load(p):
    ls = open(p, encoding='utf-8').read().splitlines()
    h = ls[0].split('\t'); rows = [l.split('\t') for l in ls[1:] if l.strip()]
    return h, rows

oh, oa = load(r'work\officers07_recheck.txt')
_, ob = load(r'work\officers07_out.txt')
ohi = {n: i for i, n in enumerate(oh)}
bh, ba = load(r'work\bases07.txt')
_, bb = load(r'work\bases07_out.txt')
bhi = {n: i for i, n in enumerate(bh)}

errs = []
# 1) row align by seq
assert [r[0] for r in oa] == [r[0] for r in ob], 'officer seq mismatch'
assert [r[0] for r in ba] == [r[0] for r in bb], 'base seq mismatch'
oa_by = {r[0]: r for r in oa}; ob_by = {r[0]: r for r in ob}
ba_by = {r[0]: r for r in ba}; bb_by = {r[0]: r for r in bb}

# 2) daimyo (name==clan, status general) untouched fully
daimyo_seqs = [r[0] for r in oa if r[ohi['身分']] == '一般' and r[ohi['军团']] and r[ohi['名称']] == r[ohi['军团']]]
assert len(daimyo_seqs) == 76, len(daimyo_seqs)
for s in daimyo_seqs:
    a, b = oa_by[s], ob_by[s]
    d = [(oh[j], a[j], b[j]) for j in range(len(oh)) if a[j] != b[j]]
    if d: errs.append(('daimyo changed', s, a[1], d))

# 3) other-status officers untouched
for r in oa:
    if r[ohi['身分']] in ('浪人', '公主', '-'):
        a, b = oa_by[r[0]], ob_by[r[0]]
        d = [(oh[j], a[j], b[j]) for j in range(len(oh)) if a[j] != b[j]]
        if d: errs.append(('non-general changed', r[0], r[1], d))

# 4) general non-daimyo: only columns changed are 军团/所在/身分/仕官年
changed_cols = collections.Counter(); cats = collections.Counter()
for r in oa:
    if r[ohi['身分']] != '一般' or r[0] in daimyo_seqs: continue
    a, b = oa_by[r[0]], ob_by[r[0]]
    d = [(oh[j], a[j], b[j]) for j in range(len(oh)) if a[j] != b[j]]
    for name, x, y in d: changed_cols[name] += 1
    if b[ohi['身分']] == '一般': cats['assigned'] += 1
    elif b[ohi['身分']] == '浪人': cats['ronin'] += 1
    else: errs.append(('bad status', r[0], r[1], b[ohi['身分']]))
print('changed columns among non-daimyo general:', changed_cols)
print('categories:', cats)
assert cats['assigned'] == 76 * 15 == 1140
assert cats['ronin'] == 1630 - 1140 == 490
for name in changed_cols:
    assert name in ('军团', '所在', '身分', '仕官年'), name

# 5) per daimyo exactly 15 same city (same 所在 as daimyo), same 军团
by_city = collections.defaultdict(list)
for r in ob:
    if r[ohi['身分']] == '一般': by_city[r[ohi['所在']]].append(r)
for ds in daimyo_seqs:
    d = ob_by[ds]
    city = d[ohi['所在']]
    members = [r for r in by_city[city] if r[0] != ds]
    same_clan = [r for r in members if r[ohi['军团']] == d[ohi['军团']]]
    if len(members) != 15 or len(same_clan) != 15:
        errs.append(('count', ds, d[1], city, len(members), len(same_clan)))
# no general outside daimyo cities (by 军团 nonempty)
seat_cities = {oa_by[s][ohi['所在']] for s in daimyo_seqs}
for r in ob:
    if r[ohi['身分']] == '一般' and r[ohi['所在']] not in seat_cities:
        errs.append(('general outside seat city', r[0], r[1], r[ohi['所在']]))
# assigned 军团 equals city's daimyo clan
city2clan = {oa_by[s][ohi['所在']]: oa_by[s][ohi['军团']] for s in daimyo_seqs}
for r in ob:
    if r[ohi['身分']] == '一般' and r[0] not in daimyo_seqs:
        if r[ohi['军团']] != city2clan.get(r[ohi['所在']]):
            errs.append(('clan-city mismatch', r[0], r[1], r[ohi['军团']], r[ohi['所在']]))

# 6) ronin: 军团 empty, 所在 preserved, 仕官年 1617, original other-general base/loc kept
for s in ob_by:
    r = ob_by[s]
    a = oa_by[s]
    if r[ohi['身分']] == '浪人' and a[ohi['身分']] == '一般':
        if r[ohi['军团']] != '': errs.append(('ronin force', s, r[1], r[ohi['军团']]))
        if r[ohi['所在']] != a[ohi['所在']]: errs.append(('ronin loc changed', s, r[1]))
        if r[ohi['仕官年']] != '1617': errs.append(('ronin year', s, r[1], r[ohi['仕官年']]))

# 7) bases: only 城主 of non-seat cleared; seat castellan stays daimyo
daimyo_names = {oa_by[s][1] for s in daimyo_seqs}
changed_bases = 0
for b in bb:
    a = ba_by[b[0]]
    d = [(bh[j], a[j], b[j]) for j in range(len(bh)) if a[j] != b[j]]
    if b[bhi['城主']] == a[bhi['城主']]:
        if d: errs.append(('base changed unexpectedly', b[0], b[1], d))
    else:
        changed_bases += 1
        if a[bhi['城主']] in daimyo_names:
            errs.append(('daimyo seat castellan changed', b[0], b[1]))
        if [(bh[j], a[j], b[j]) for j in range(len(bh)) if a[j] != b[j]] != [('城主', a[bhi['城主']], '')]:
            errs.append(('base changed extra cols', b[0], b[1], d))
print('bases changed (castellan cleared):', changed_bases)
assert changed_bases == 202, changed_bases
# seat castellan count
seat_cast = [b for b in bb if b[bhi['城主']] in daimyo_names]
assert len(seat_cast) == 76, len(seat_cast)

print('ERRORS:', len(errs))
for e in errs[:20]: print(e)
