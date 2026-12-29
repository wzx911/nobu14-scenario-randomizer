# -*- coding: utf-8 -*-
"""v3 二进制校验：据点主名单与武将记录双向一致。"""
import os, struct, importlib.util, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
spec = importlib.util.spec_from_file_location('lw', os.path.join(ROOT, 'nobu14_analysis', 'lwc.py'))
L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
p = os.path.join(ROOT, 'output', 'sceda07_v3_preview.N14')
b = open(p, 'rb').read()
raw = L.lwc_decode(b[b.find(b'LWC\x1a'):])

def load(fp):
    ls = open(fp, encoding='utf-8').read().splitlines()
    h = ls[0].split('\t'); rows = [l.split('\t') for l in ls[1:] if l.strip()]
    return {n: j for j, n in enumerate(h) if n}, {int(r[0]): r for r in rows}
hi, by = load(os.path.join(ROOT, 'work', 'officers07_v3.txt'))
# parse bases
slots = []
pos = 0x143c0d
while pos < 0x2b7281:
    n = struct.unpack_from('<I', raw, pos + 0x10)[0]
    ids = [struct.unpack_from('<H', raw, pos + 0x14 + 2*i)[0] for i in range(n)]
    q = pos + 0x14 + 2*n
    lists = []
    for _ in range(4):
        c = struct.unpack_from('<I', raw, q)[0]
        lists.append([struct.unpack_from('<H', raw, q + 4 + 2*j)[0] for j in range(c)])
        q += 4 + 2*c
    F = q
    bid = struct.unpack_from('<H', raw, F)[0]
    slots.append((bid, ids, lists, F, pos))
    pos = F + 0x24 + 4611
assert pos == 0x2b7281 and len(slots) == 324
print('slots parsed', len(slots))
# base id -> name: use bases07_v3
bhi, byb = load(os.path.join(ROOT, 'work', 'bases07_v3.txt'))
bid2name = {k: r[bhi['名称']] for k, r in byb.items()}
name2bid = {v: k for k, v in bid2name.items()}
err = 0
for bid, ids, lists, F, R in slots:
    if bid not in bid2name: continue
    nm = bid2name[bid]
    exp = sorted(sq for sq, r in by.items() if r[hi['所在']] == nm and r[hi['身分']] == '一般')
    if sorted(ids) != exp:
        err += 1
        if err < 4: print('MAIN MISMATCH', bid, nm, len(ids), len(exp))
    if lists[1]:
        err += 1; print('RONIN LIST NOT EMPTY', bid, nm, lists[1][:5])
print('main mismatches / ronin non-empty:', err)
# arr3 preserved
print('arr3 total', sum(len(l[3]) for _, _, l, _, _ in slots))
# non-seat castellan cleared
bhi2, byb2 = bhi, byb
print('bases with empty castellan:', sum(1 for r in byb.values() if not r[bhi['城主']]))
# check princess raw fields: status kept 6
pr = [sq for sq, r in by.items() if r[hi['身分']] == '公主']
print('princess', len(pr), '军团 set', sum(1 for s in pr if by[s][hi['军团']]), '所在 blank', sum(1 for s in pr if not by[s][hi['所在']]))
