import struct
raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
ol = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}
cands = [o for o in range(0, len(raw)-0x40) if raw[o+0x16:o+0x1b] == b'dummy' and raw[o+0x29:o+0x2e] == b'dummy']
blocks = []; cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500: blocks.append(cur); cur = [s]
    else: cur.append(s)
blocks.append(cur)
recs = {}
for blk, (lo, hi) in zip(blocks[2:], [(0,1910),(1930,1960),(2100,2180),(2300,2366)]):
    for s, sq in zip(blk, range(lo, hi)):
        r = byseq[sq]; target = bytes(int(r[18+c]) for c in range(4))
        found = next(off for off in (0x92,0x94,0x96,0x98) if raw[s+off:s+off+4] == target)
        recs[sq] = (s, (found-0x92)//2)
for name, off, ci in [('生年', 0x8B, 25), ('登场年', 0x8D, 26), ('没年', 0x8F, 27), ('仕官年', 0xBF, 28)]:
    bad = []
    for sq, (s, k) in recs.items():
        exp = byseq[sq][ci].strip(); exp = int(exp) if exp.lstrip('-').isdigit() else None
        got = struct.unpack_from('<H', raw, s + off + 2*k)[0]
        if exp is not None and got != exp: bad.append((sq, exp, got))
    print(name, 'mismatches', len(bad), bad[:5])
