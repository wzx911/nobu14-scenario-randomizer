import os, struct, collections, importlib.util
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
h = ol[0].split('\t'); rows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in rows}
hi = {n: j for j, n in enumerate(h)}
cands = [o for o in range(0, len(raw) - 0x40) if raw[o+0x16:o+0x1b] == b'dummy' and raw[o+0x29:o+0x2e] == b'dummy']
blocks = []; cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500: blocks.append(cur); cur = [s]
    else: cur.append(s)
blocks.append(cur)
recs = {}
for blk, (lo, hi2) in zip(blocks[2:], [(0,1910),(1930,1960),(2100,2180),(2300,2366)]):
    for s, sq in zip(blk, range(lo, hi2)):
        r = byseq[sq]; target = bytes(int(r[18+c]) for c in range(4))
        found = next(off for off in (0x92,0x94,0x96,0x98) if raw[s+off:s+off+4] == target)
        recs[sq] = (s, (found-0x92)//2)

# correlate 马印 and 旗 values against record bytes (k=0 records for simplicity)
k0 = {sq: (s, k) for sq, (s, k) in recs.items() if k == 0}
for colname in ('马印', '旗'):
    res = collections.Counter()
    for sq, (s, k) in k0.items():
        v = byseq[sq][hi[colname]].strip()
        if not v: continue
        val = int(v)
        # candidate offsets where byte or u16 equals val
        for off in range(0x9b, 0xcc):
            if raw[s+off] == val: res[(off, 'u8')] += 1
            if off + 1 < 0xcc and struct.unpack_from('<H', raw, s+off)[0] == val: res[(off, 'u16')] += 1
    total = sum(1 for sq in k0 if byseq[sq][hi[colname]].strip())
    print(colname, 'total', total, 'top:', [(hex(o), t, c, 'of', total) for (o, t), c in res.most_common(8)])
# print nonzero 马印/旗 holders
for colname in ('马印', '旗'):
    nz = [(byseq[sq][1], byseq[sq][hi['军团']], byseq[sq][colname], byseq[sq][6]) for sq in recs if byseq[sq][hi[colname]].strip() not in ('', '0')]
    print(colname, 'nonzero', len(nz), nz[:20])
