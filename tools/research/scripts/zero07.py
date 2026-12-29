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

# Check the 11 一般 officers whose base id is 0
zero = []
for sq, (s, k) in recs.items():
    if byseq[sq][6] == '一般' and struct.unpack_from('<H', raw, s+0x7e+2*k)[0] == 0:
        zero.append((sq, byseq[sq][1], byseq[sq][4], byseq[sq][5], byseq[sq][8], byseq[sq][9]))
print('一般 with base 0', len(zero), zero[:20])
# check their loc - maybe they are special (dummy etc)
for z in zero[:11]:
    r = byseq[z[0]]
    print(z[0], z[1], 'clan', repr(r[4]), 'loc', repr(r[5]), 'status', r[6], 'sex', r[7], 'death', r[27], 'birth', r[25])
print('zero status counts', collections.Counter(byseq[sq][6] for sq, (s,k) in recs.items() if struct.unpack_from('<H', raw, s+0x7e+2*k)[0] == 0))
# Find who is castellan of base 156 忍城 and base 97
bl = open(r'work\bases07.txt', encoding='utf-8').read().splitlines()
brows = [l.split('\t') for l in bl[1:] if l.strip()]
for r in brows:
    if r[0] in ('97','153','156'):
        print('base', r[0], r[1], 'clan', r[3], 'lord', r[4], 'pop', r[8], 'loy', r[18])
