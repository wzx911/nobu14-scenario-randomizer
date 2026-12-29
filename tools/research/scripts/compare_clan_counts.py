# -*- coding: utf-8 -*-
"""对比原版与v2的各势力“武将数”（一般+浪人+公主），确认游戏计数规则；检查浪人所在为空的前例。"""
import os, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
ORIG_DIR = os.path.join(ROOT, 'nobu14_analysis', 'sceda07')

def load(p):
    p = p.replace(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'work', 'officers07.txt'), '') if False else p
    ls = open(p, encoding='utf-8').read().splitlines()
    h = ls[0].split('\t')
    rows = [l.split('\t') for l in ls[1:] if l.strip()]
    return h, rows

def stats_of(prefix):
    odir = ORIG_DIR if prefix == '' else os.path.join(ROOT, 'work')
    h, rows = load(os.path.join(odir, f'officers07{prefix}.txt'))
    hi = {n: j for j, n in enumerate(h) if n}
    bh, brows = load(os.path.join(ROOT, 'work', f'bases07{prefix}.txt'))
    bhi = {n: j for j, n in enumerate(bh) if n}
    base_owner = {int(r[0]): r[bhi['军团']] for r in brows}
    base_name = {int(r[0]): r[bhi['名称']] for r in brows}
    name2bid = {v: k for k, v in base_name.items()}
    per = {}
    for clan in set(base_owner.values()):
        bases = [b for b, o in base_owner.items() if o == clan]
        force_g = sum(1 for r in rows if r[hi['军团']] == clan and r[hi['身分']] == '一般')
        force_p = sum(1 for r in rows if r[hi['军团']] == clan and r[hi['身分']] == '公主')
        ron = sum(1 for r in rows if r[hi['身分']] == '浪人' and r[hi['所在']] in name2bid and base_owner[name2bid[r[hi['所在']]]] == clan)
        dash = sum(1 for r in rows if r[hi['身分']] == '-' and r[hi['所在']] in name2bid and base_owner[name2bid[r[hi['所在']]]] == clan)
        per[clan] = dict(bases=len(bases), 一般=force_g, 公主=force_p, 浪人=ron, dash=dash, total=force_g + force_p + ron)
    return per

orig = stats_of('')      # work/officers07.txt + bases07.txt (orignial)
v2 = stats_of('_v2')
print('=== 原版 vs v2 势力武将数（一般+公主+本部浪人） ===')
for clan in sorted(orig, key=lambda c: -orig[c]['total'])[:10]:
    o = orig[clan]; n = v2.get(clan)
    print('%-8s ORIG 一般%3d 公主%d 浪人%3d = %3d (bases %d) | V2 一般%3d 公主%d 浪人%3d = %3d' % (
        clan, o['一般'], o['公主'], o['浪人'], o['total'], o['bases'], n['一般'], n['公主'], n['浪人'], n['total']))
print('\n重点三家的原版:')
for c in ('织田信长', '德川家康', '上杉谦信'):
    print(' ', c, orig[c], '| v2', v2[c])
# ronin blank 所在 in original?
h, rows = load(os.path.join(ROOT, 'work', 'officers07.txt'))
hi = {n: j for j, n in enumerate(h) if n}
ron_rows = [r for r in rows if r[hi['身分']] == '浪人']
print('\n原版浪人 %d，其中所在为空: %d' % (len(ron_rows), sum(1 for r in ron_rows if not r[hi['所在']])))
dash_rows = [r for r in rows if r[hi['身分']] == '-']
print('原版 - 身分 %d，所在为空: %d' % (len(dash_rows), sum(1 for r in dash_rows if not r[hi['所在']])))
# distribution of original ronin by base
base_name = {r[0]: r[1] for r in rows}
print('\n原版浪人所在分布 top:', collections.Counter(r[hi['所在']] for r in ron_rows).most_common(10))
# 原版一般武将分布 by base: how many at each castle
gn = [r for r in rows if r[hi['身分']] == '一般']
print('原版一般武将所在为空:', sum(1 for r in gn if not r[hi['所在']]))
