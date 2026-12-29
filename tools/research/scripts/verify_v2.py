# -*- coding: utf-8 -*-
"""校验 v2 导出与预期一致：每大名恰 15 名同城一般武将；臣从=大名居城；浪人 490；非居城城主清空。"""
import os, csv, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'

def load(p):
    ls = open(p, encoding='utf-8').read().splitlines()
    h = ls[0].split('\t')
    rows = [l.split('\t') for l in ls[1:] if l.strip()]
    return h, rows

h, rows = load(os.path.join(ROOT, 'work', 'officers07_v2.txt'))
hi = {n: j for j, n in enumerate(h) if n}
by = {int(r[0]): r for r in rows}
print('v2 officers', len(rows))
# daimyo
daimyos = {sq: r for sq, r in by.items() if r[hi['身分']] == '一般' and r[hi['军团']] and r[hi['名称']] == r[hi['军团']]}
print('daimyos', len(daimyos))
# check 15 per daimyo & same city
base_to_owner = {}
for sq, r in by.items():
    if sq in daimyos:
        base_to_owner[r[hi['所在']]] = (sq, r[hi['军团']])
errs = 0
for sq, r in daimyos.items():
    seat = r[hi['所在']]
    members = [s for s, x in by.items() if s != sq and x[hi['身分']] == '一般' and x[hi['军团']] == r[hi['军团']] and x[hi['所在']] == seat]
    if len(members) != 15:
        errs += 1
        print('ERR daimyo', r[hi['名称']], 'seat', seat, 'count', len(members))
print('daimyo 15-per check errors:', errs)
# cross-check: no 一般 non-daimyo at non-seat base, no general belongs to force whose daimyo isn't at that base
seat_by_clan = {r[hi['军团']]: r[hi['所在']] for r in daimyos.values()}
bad = 0
for sq, r in by.items():
    if sq in daimyos: continue
    if r[hi['身分']] == '一般':
        if seat_by_clan.get(r[hi['军团']]) != r[hi['所在']]:
            bad += 1
            if bad < 5: print('BAD general', sq, r[hi['名称']], r[hi['军团']], r[hi['所在']])
print('general not at clan seat:', bad)
# ronin count
ron = [sq for sq, r in by.items() if r[hi['身分']] == '浪人']
print('ronin', len(ron), 'year dist', collections.Counter(by[s][hi['仕官年']] for s in ron))
# other statuses same as original
h0, rows0 = load(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'))
hi0 = {n: j for j, n in enumerate(h0) if n}
by0 = {int(r[0]): r for r in rows0}
same = collections.Counter()
for sq in by:
    a, b = by0[sq], by[sq]
    if a[hi['身分']] in ('浪人', '公主', '-') or a[hi['军团']] == '' and a[hi['身分']] != '一般':
        same[(a[hi['身分']], b[hi['身分']])] += 1
    if a[hi['名称']] in ('蛎崎季广',):
        pass
print('non-一般 original statuses after:', same)
# check 490 ronin year 1617 all
print('year of ronin not 1617:', sum(1 for s in ron if by[s][hi['仕官年']] != '1617'))
# check base export castellan
bh, brows = load(os.path.join(ROOT, 'work', 'bases07_v2.txt'))
bhi = {n: j for j, n in enumerate(bh) if n}
cast_empty = sum(1 for r in brows if r[bhi['城主']] == '')
print('bases', len(brows), 'castellan empty:', cast_empty)
for r in brows:
    if r[bhi['城主']]:
        if r[bhi['城主']] not in (r[bhi['军团']] if False else '') and r[bhi['城主']] not in [x[hi['名称']] for x in daimyos.values()]:
            print('castellan not daimyo:', r[0], r[bhi['名称']], r[bhi['城主']])
