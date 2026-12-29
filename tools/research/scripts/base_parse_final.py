# -*- coding: utf-8 -*-
"""用 P(pop) 锚点精确解析 278 条据点记录，验证记录边界/顺序。"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh)}
bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}
bn = {int(r[0]): r for r in brows}; order = sorted(bn)
name2seq = {}
for r in orows: name2seq.setdefault(r[1], []).append(int(r[0]))

# P: pop u32 + loy u32 position
P = {}
for r in brows:
    bid = int(r[0])
    pat = struct.pack('<II', int(r[bhi['人口']]), int(r[bhi['民忠']]))
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    # narrow by base id at q - 0x24
    hits = [q for q in hits if q >= 0x24 and struct.unpack_from('<H', raw, q - 0x24)[0] == bid]
    assert len(hits) >= 1, (bid, len(hits))
    P[bid] = hits[0]
print('P ok', len(P))

def parse_record(bid):
    P0 = P[bid]
    F = P0 - 0x24
    # search candidate R backwards
    cands = []
    for R in range(max(0, P0 - 0x600), F):
        if raw[R:R+16] != b'\x00' * 16: continue
        n = struct.unpack_from('<I', raw, R + 0x10)[0]
        if n > 100: continue
        pos = R + 0x14 + 2 * n
        if pos > F: continue
        lists = []
        ok = True
        for k in range(4):
            if pos + 4 > F: ok = False; break
            c = struct.unpack_from('<I', raw, pos)[0]
            if c > 100 or pos + 4 + 2 * c > F: ok = False; break
            ids = [struct.unpack_from('<H', raw, pos + 4 + 2 * j)[0] for j in range(c)]
            if any(x > 3000 for x in ids): ok = False; break
            lists.append(ids); pos += 4 + 2 * c
        if not ok or pos != F: continue
        if struct.unpack_from('<H', raw, F)[0] != bid: continue
        ids = [struct.unpack_from('<H', raw, R + 0x14 + 2 * j)[0] for j in range(n)]
        cands.append(dict(R=R, n=n, ids=ids, lists=lists, F=F, P=P0))
    return cands

rec = {}
bad = []
for b in order:
    c = parse_record(b)
    if len(c) != 1:
        bad.append((b, len(c), [hex(x['R']) for x in c]))
    else:
        rec[b] = c[0]
print('parsed unique', len(rec), 'bad', len(bad), bad[:10])
# record sizes and chaining sorted by R
Rl = sorted((rec[b]['R'], b) for b in rec)
print('first R', hex(Rl[0][0]), 'last R', hex(Rl[-1][0]))
ends = []
for i, (R, b) in enumerate(Rl):
    end = rec[b]['P'] + 4611
    nxt = Rl[i+1][0] if i + 1 < len(Rl) else None
    ends.append((R, b, end, nxt, end == nxt if nxt else None))
print('non-chaining:', [(hex(R), b, hex(end), hex(nxt)) for R, b, end, nxt, ok in ends if ok is False][:10])
print('last record end', hex(ends[-1][2]), 'raw len', hex(len(raw)))
sizes = collections.Counter(rec[b]['P'] + 4611 - rec[b]['R'] for b in rec)
print('record size dist top:', sizes.most_common(10))
# Formula check: total size == 0x10 + 4 + 2n + sum(4+2c) + 4647
badform = []
for b in rec:
    size = rec[b]['P'] + 4611 - rec[b]['R']
    n = rec[b]['n']; cs = sum(len(l) for l in rec[b]['lists'])
    if size != 0x10 + 4 + 2*n + 16 + 2*cs + 4647:
        badform.append((b, size, n, cs))
print('formula mismatches:', len(badform), badform[:5])

# parse of 'contiguous area': print start/end
print('section start', hex(Rl[0][0]), 'section end', hex(ends[-1][2]), 'size', ends[-1][2] - Rl[0][0])
# bytes before and after
print('before 32:', raw[Rl[0][0]-32:Rl[0][0]].hex(' '))
print('after 32:', raw[ends[-1][2]:ends[-1][2]+32].hex(' '))
# check any u32 absolute pointer values inside raw equal to section start/end? skip
# verify main lists == 一般 at base (current original data)
mism = 0
for b in rec:
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    if rec[b]['ids'] != exp: mism += 1
print('main list != sorted(一般@base):', mism)
# arr1 == ronin at base?
mism1 = 0
for b in rec:
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '浪人' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    if rec[b]['lists'][1] != exp: mism1 += 1
print('arr1 != sorted(浪人@base):', mism1)
# save record layout for later use
import json
json.dump({str(b): {'R': rec[b]['R'], 'F': rec[b]['F'], 'P': rec[b]['P'], 'n': rec[b]['n'], 'ids': rec[b]['ids'], 'lists': rec[b]['lists'], 'end': rec[b]['P'] + 4611} for b in rec},
          open(os.path.join(ROOT, 'work', 'base_layout07.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('saved base_layout07.json')
