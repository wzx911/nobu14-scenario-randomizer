# -*- coding: utf-8 -*-
"""确认 base 记录里的武将名单就是游戏真实使用的派属名单（导出表=名单）。"""
import os, struct, collections, json
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh)}
bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}
bn = {int(r[0]): r for r in brows}
order = sorted(bn)
name2seq = {}
for r in orows: name2seq.setdefault(r[1], []).append(int(r[0]))

# base roster list: u32 n at R+0x10, ids at R+0x14
pop_pos = {}
for r in brows:
    bid = int(r[0])
    pat = struct.pack('<II', int(r[bhi['人口']]), int(r[bhi['民忠']]))
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    if len(hits) > 1:
        c = name2seq[r[bhi['城主']]][0]
        hits = [q for q in hits if struct.unpack_from('<H', raw, q - 0x60 + 0x40)[0] == c]
    pop_pos[bid] = hits[0]

bases = {}
for b in order:
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); P = pop_pos[b]
    for cp in range(P - 0x300, P + 0x10, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            R = cp - 0x10
            bases[b] = dict(R=R, cp=cp, n=n, ids=ids); break
print('parsed bases', len(bases))
# Validate R+0x3c == bid for all?
print('R+0x3c==bid', sum(1 for b in bases if struct.unpack_from('<H', raw, bases[b]['R'] + 0x3c)[0] == b), '/', len(bases))
# Validate fixed fields at R+0x3c base id, R+0x40 castellan seq, R+0x42 force? @R+0x3e owner force
okc = sum(1 for b in bases if struct.unpack_from('<H', raw, bases[b]['R'] + 0x40)[0] == name2seq[bn[b][bhi['城主']]][0])
print('castellan ok', okc)
# check R+0x3e owner force == force of daimyo?
own = {}
for b in bases:
    own[b] = struct.unpack_from('<H', raw, bases[b]['R'] + 0x3e)[0]
clan_force = {}
for sq, r in byseq.items():
    if r[hi['军团']]:
        clan_force.setdefault(r[hi['军团']], set()).add(struct.unpack_from('<H', raw, 0)[0])
# from base export 军团 name -> owner force: use R+0x3e (already validated) and compare officer force
print('owner forces distinct', len(set(own.values())))
json.dump({str(b): {'R': bases[b]['R'], 'n': bases[b]['n'], 'ids': bases[b]['ids']} for b in bases}, open(os.path.join(ROOT, 'work', 'base_binary_lists.json'), 'w', encoding='utf-8'))
print('saved base_binary_lists.json')
