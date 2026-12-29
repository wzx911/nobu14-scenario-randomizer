import struct, collections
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
# verify extra blocks correspond seq ranges via names
for lo, hi, blk in zip([0,1930,2100,2300], [1910,1960,2180,2366], blocks[2:]):
    print('block', hex(blk[0]), 'lo',lo,'hi',hi, 'first', byseq[lo][1], 'last', byseq[hi-1][1])
# For all officers, fields:
# +0x76 u16 force, +0x7e u16 base, +0x96 u8 status, +0xbf u16 service, +0xc1/c2 month/day
# check month/day for all: service>0 => 1/1?
months = collections.Counter()
for sq, (s, k) in recs.items():
    y = struct.unpack_from('<H', raw, s + 0xBF + 2*k)[0]
    m = raw[s + 0xC1 + 2*k]; d = raw[s + 0xC2 + 2*k]
    months[(y > 0, m, d)] += 1
print('service month/day', months.most_common(8))
