# -*- coding: utf-8 -*-
"""比较 sceda07 与 sceda19 的 arr3，判断其是否静态或场景相关"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'

def load_officers(p):
    ls = open(p, encoding='utf-8').read().splitlines()
    h = ls[0].split('\t')
    rows = [l.split('\t') for l in ls[1:] if l.strip()]
    return h, rows

def parse_bases(raw, nlimit=60):
    out = []
    for R in range(0, len(raw) - 0x200):
        if raw[R:R+16] != b'\x00' * 16: continue
        n = struct.unpack_from('<I', raw, R + 0x10)[0]
        if not (0 <= n <= nlimit): continue
        ids = [struct.unpack_from('<H', raw, R + 0x14 + 2*i)[0] for i in range(n)]
        if any(x > 3000 for x in ids): continue
        pos = R + 0x14 + 2*n
        ok = True; lists = []
        for k in range(4):
            if pos + 4 > len(raw): ok = False; break
            c = struct.unpack_from('<I', raw, pos)[0]
            if c > 60 or pos + 4 + 2*c > len(raw): ok = False; break
            lists.append([struct.unpack_from('<H', raw, pos + 4 + 2*j)[0] for j in range(c)])
            pos += 4 + 2*c
        if ok:
            # verify base id at F
            bid = struct.unpack_from('<H', raw, pos)[0]
            out.append(dict(R=R, n=n, ids=ids, lists=lists, bid=bid))
    return out

raw07 = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
raw19 = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda19.raw.bin'), 'rb').read()
h07, r07 = load_officers(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'))
print('officer headers same?', h07[:8])
# sceda19 officers export file?
import glob
for p in glob.glob(os.path.join(ROOT, 'nobu14_analysis', '*officers*.txt')) + glob.glob(os.path.join(ROOT, 'nobu14_analysis', 'sceda19', '*.txt')):
    print('file:', p)
b07 = parse_bases(raw07); b19 = parse_bases(raw19)
print('07 candidates', len(b07), '19 candidates', len(b19))
print('07 bid seq ok', [x['bid'] for x in b07] == list(range(278)))
print('19 bid sample', [x['bid'] for x in b19[:20]], 'unique', len(set(x['bid'] for x in b19)))
# compare arr3 by base index
same = 0; diff = 0; both = 0
for i in range(min(len(b07), len(b19))):
    a = b07[i]['lists'][3]; b = b19[i]['lists'][3]
    if a or b:
        both += 1
        if a == b: same += 1
        else: diff += 1
print('arr3 same by index:', same, 'diff', diff, 'both-nonempty', both)
# compare officer IDs directly as sets
s07 = set(i for x in b07 for i in x['lists'][3]); s19 = set(i for x in b19 for i in x['lists'][3])
print('07 arr3 ids:', len(s07), '19 arr3 ids:', len(s19), 'overlap:', len(s07 & s19))
print('07 arr3 sample ids', sorted(s07)[:20])
print('19 arr3 sample ids', sorted(s19)[:20])
# check name of 07 arr3 first entry vs 19
print('07 base0 arr3', b07[0]['lists'][3], '19 base0 arr3', b19[0]['lists'][3])
if s07 & s19:
    inter = sorted(s07 & s19)[:10]
    print('07 names for overlap:', [(i, r07[i][1], r07[i][4], r07[i][5]) for i in inter if i < len(r07)])
