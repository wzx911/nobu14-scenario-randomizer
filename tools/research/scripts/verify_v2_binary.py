# -*- coding: utf-8 -*-
"""校验 v2 二进制：据点名单 与 武将导出 完全一致（双向），并输出统计。"""
import os, struct, json, collections, importlib.util
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
spec = importlib.util.spec_from_file_location('lwc_simple', os.path.join(ROOT, 'nobu14_analysis', 'lwc.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
p = os.path.join(ROOT, 'output', 'sceda07_reassigned_v2.N14')
b = open(p, 'rb').read()
raw = m.lwc_decode(b[b.find(b'LWC\x1a'):])
ls = open(os.path.join(ROOT, 'work', 'officers07_v2.txt'), encoding='utf-8').read().splitlines()
h = ls[0].split('\t'); rows = [l.split('\t') for l in ls[1:] if l.strip()]
hi = {n: j for j, n in enumerate(h) if n}
by = {int(r[0]): r for r in rows}
# parse rosters
START, END = 0x143c0d, 0x2b7281
slots = []
pos = START
while pos < END:
    R = pos
    n = struct.unpack_from('<I', raw, R + 0x10)[0]
    ids = [struct.unpack_from('<H', raw, R + 0x14 + 2*i)[0] for i in range(n)]
    q = R + 0x14 + 2*n
    lists = []
    for k in range(4):
        c = struct.unpack_from('<I', raw, q)[0]
        lists.append([struct.unpack_from('<H', raw, q + 4 + 2*j)[0] for j in range(c)])
        q += 4 + 2*c
    F = q
    bid = struct.unpack_from('<H', raw, F)[0]
    P = F + 0x24
    slots.append((bid, ids, lists, R, F))
    pos = P + 4611
assert pos == END
# verify base name mapping via export: base id -> name (index in bases export equals id)
bl = open(os.path.join(ROOT, 'work', 'bases07_v2.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh) if n}
name2id = {r[bhi['名称']]: int(r[0]) for r in brows}
main_err = ron_err = 0
for bid, ids, lists, R, F in slots:
    nm = [x for x in brows if int(x[0]) == bid]
    if not nm: continue
    name = nm[0][bhi['名称']]
    exp_m = sorted(s for s, r in by.items() if r[hi['所在']] == name and r[hi['身分']] == '一般')
    exp_r = sorted(s for s, r in by.items() if r[hi['所在']] == name and r[hi['身分']] == '浪人')
    if sorted(ids) != exp_m: main_err += 1
    if sorted(lists[1]) != exp_r: ron_err += 1
print('main mismatch', main_err, 'ronin mismatch', ron_err)
# check order is sorted
print('main lists sorted?', all(ids == sorted(ids) for bid, ids, l, R, F in slots))
print('ronin lists sorted?', all(l[1] == sorted(l[1]) for bid, ids, l, R, F in slots))
# totals
print('main total', sum(len(ids) for _, ids, _, _, _ in slots), 'ronin total', sum(len(l[1]) for _, _, l, _, _ in slots))
print('arr3 total', sum(len(l[3]) for _, _, l, _, _ in slots), 'arr0', sum(len(l[0]) for _, _, l, _, _ in slots), 'arr2', sum(len(l[2]) for _, _, l, _, _ in slots))
# seat main lists: 76 daimyos + 15 each = 1216
print('seat bases main total', sum(len(ids) for bid, ids, _, _, _ in slots if len(ids) > 0))
