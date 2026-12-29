# -*- coding: utf-8 -*-
"""汇总统计数据：身分与生卒年、arr3特征、未使用据点槽位"""
import os, struct, collections, json
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh) if n}
print('status vs 没年<1615:')
for st in ('一般', '浪人', '-', '公主'):
    rows = [r for r in orows if r[hi['身分']] == st]
    dead = sum(1 for r in rows if r[hi['没年']].isdigit() and int(r[hi['没年']]) < 1615)
    born_after = sum(1 for r in rows if r[hi['生年']].isdigit() and int(r[hi['生年']]) > 1615)
    print(' ', st, len(rows), 'dead', dead, 'born_after', born_after)
print('general dead examples:', [(r[hi['名称']], r[hi['生年']], r[hi['没年']]) for r in orows if r[hi['身分']] == '一般' and r[hi['没年']].isdigit() and int(r[hi['没年']]) < 1615][:8])
# arr3 stats
lay = json.load(open(os.path.join(ROOT, 'work', 'base_layout07.json'), encoding='utf-8'))
all3 = [(int(k), i) for k, v in lay.items() for i in v['lists'][3]]
print('arr3 total', len(all3))
dead3 = sum(1 for b, i in all3 if byseq[i][hi['没年']].isdigit() and int(byseq[i][hi['没年']]) < 1615)
print('arr3 dead', dead3)
print('arr3 status', collections.Counter(byseq[i][hi['身分']] for b, i in all3))
# unused slots: count records between 75 and 91
lo, hi2 = 0x19b20b, 0x1ac470
print('region size', hi2 - lo, 'per slot', (hi2 - lo) / 15)
# dump first 0x60 of region
print(raw[lo:lo+0x60].hex(' '))
print('at lo+0x10 u32', struct.unpack_from('<I', raw, lo + 0x10)[0])
print('at lo+0x14 ...', raw[lo+0x10:lo+0x60].hex(' '))
