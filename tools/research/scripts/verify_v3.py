# -*- coding: utf-8 -*-
"""校验 v3（方案C）：每家 23/24 人；公主保留身分6 但有军团；浪人 0；名单同步。"""
import os, collections, struct, importlib.util
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'

def load(p):
    ls = open(p, encoding='utf-8').read().splitlines()
    h = ls[0].split('\t'); rows = [l.split('\t') for l in ls[1:] if l.strip()]
    return {n: j for j, n in enumerate(h) if n}, rows

hi, rows = load(os.path.join(ROOT, 'work', 'officers07_v3.txt'))
by = {int(r[0]): r for r in rows}
print('officers', len(rows))
# daimyo
daim = [sq for sq, r in by.items() if r[hi['身分']] == '一般' and r[hi['军团']] and r[hi['名称']] == r[hi['军团']]]
print('daimyo', len(daim))
# per daimyo count of assigned officers located at seat (all statuses except daimyo, with 军团=clan and 所在=seat)
seat = {by[sq][hi['军团']]: by[sq][hi['所在']] for sq in daim}
cnt = collections.Counter()
for sq, r in by.items():
    if sq in daim: continue
    f = r[hi['军团']]
    if f and r[hi['所在']] == seat.get(f):
        cnt[f] += 1
print('per-clan counts (excl daimyo):', collections.Counter(cnt.values()), 'min/max', min(cnt.values()), max(cnt.values()))
print('statuses of assigned:', collections.Counter(r[hi['身分']] for sq, r in by.items() if sq not in daim and r[hi['军团']] and r[hi['所在']] == seat.get(r[hi['军团']])))
# princess: status 6 kept, 军团 set, 所在 blank?
pr = [(sq, r) for sq, r in by.items() if r[hi['身分']] == '公主']
print('princess', len(pr), 'with 军团:', sum(1 for s, r in pr if r[hi['军团']]), 'blank 所在:', sum(1 for s, r in pr if not r[hi['所在']]))
print('princess sample:', [(r[hi['名称']], r[hi['军团']], r[hi['所在']], r[hi['仕官年']]) for s, r in pr[:8]])
# ronin
print('ronin left:', sum(1 for r in rows if r[hi['身分']] == '浪人'))
# 一般 count
print('一般:', sum(1 for r in rows if r[hi['身分']] == '一般'), 'all 军团 set:', sum(1 for r in rows if r[hi['身分']] == '一般' and r[hi['军团']]))
# non-seat bases castellan
bhi, brows = load(os.path.join(ROOT, 'work', 'bases07_v3.txt'))
print('bases', len(brows), 'empty castellan:', sum(1 for r in brows if not r[bhi['城主']]))
# generals at non-seat bases
seats = set(seat.values())
bad = sum(1 for r in rows if r[hi['身分']] == '一般' and r[hi['所在']] not in seats)
print('一般 outside seats:', bad)
# all statuses preserved besides 浪人->一般
hi0, rows0 = load(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'))
by0 = {int(r[0]): r for r in rows0}
trans = collections.Counter((by0[sq][hi0['身分']], by[sq][hi['身分']]) for sq in by)
print('status transitions:', trans)
