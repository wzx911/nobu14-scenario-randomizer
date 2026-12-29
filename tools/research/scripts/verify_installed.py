# -*- coding: utf-8 -*-
"""快速校验已安装到游戏的剧本：每家 23/24、公主身分保持、浪人 0。"""
import os, struct, importlib.util, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
spec = importlib.util.spec_from_file_location('lw', os.path.join(ROOT, 'nobu14_analysis', 'lwc.py'))
L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
GAME = r'D:\gezixiazai\nobu14'
p = os.path.join(GAME, 'rosters', 'scenarios', 'stock.n14')
b = open(p, 'rb').read()
raw = L.lwc_decode(b[b.find(b'LWC\x1a'):])
print('raw len', len(raw), 'file len', len(b))
# officer records: use dummy blocks
cands = [o for o in range(len(raw) - 0x40) if raw[o+0x16:o+0x1b] == b'dummy' and raw[o+0x29:o+0x2e] == b'dummy']
blocks = []; cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500: blocks.append(cur); cur = [s]
    else: cur.append(s)
blocks.append(cur)
print('blocks', [len(x) for x in blocks[:6]])
starts = blocks[2] + blocks[3] + blocks[4] + blocks[5]
# k by spacing
kmap = {}
for g in blocks[2:6]:
    for i in range(len(g)-1):
        gap = g[i+1]-g[i]
        if 0xCC <= gap <= 0xCC+6 and (gap-0xCC)%2 == 0: kmap[g[i]] = (gap-0xCC)//2
for s in starts:
    if s not in kmap:
        for k in range(4):
            if raw[s+0x96+2*k] in (3,6,7,8): kmap[s]=k; break
print('k dist', collections.Counter(kmap.values()))
st = collections.Counter(raw[s+0x96+2*kmap[s]] for s in starts)
print('status dist (3=ronin,6=princess,7=general,8=none):', dict(st))
# count per force for status 7 and 6
force = collections.defaultdict(lambda: collections.Counter())
for s in starts:
    k = kmap[s]
    f = struct.unpack_from('<H', raw, s+0x76+2*k)[0]
    force[f][raw[s+0x96+2*k]] += 1
cnt7 = [v[7] for f,v in force.items() if f != 0xffff]
cnt76 = [v[7]+v[6] for f,v in force.items() if f != 0xffff]
print('forces', len(force)-1, 'general per force dist:', collections.Counter(cnt7))
print('general+princess per force dist:', collections.Counter(cnt76))
# base main lists total
cnt_main = cnt_arr1 = 0
pos = 0x143c0d
while pos < 0x2b7281:
    n = struct.unpack_from('<I', raw, pos+0x10)[0]
    q = pos+0x14+2*n
    lists = []
    for _ in range(4):
        c = struct.unpack_from('<I', raw, q)[0]
        lists.append(c); q += 4+2*c
    cnt_main += n; cnt_arr1 += lists[1]
    pos = q+0x24+4611
print('base main total', cnt_main, 'ronin list total', cnt_arr1)
