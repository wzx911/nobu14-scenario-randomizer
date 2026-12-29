import struct, collections

raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
lines = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
rows = [l.split('\t') for l in lines[1:] if l.strip()]
byseq = {int(r[0]): r for r in rows}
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
for sq in [0, 6, 7, 10, 41, 50, 1930]:
    s, k = recs[sq]; r = byseq[sq]
    print(sq, r[1], 'clan', r[4], 'loc', r[5], 'status', r[6])
    print('  0x6a-0x92:', raw[s+0x6a+2*k:s+0x92+2*k].hex(' '))
    print('  u16@76', struct.unpack_from('<H', raw, s+0x76+2*k)[0],
          'u16@78', struct.unpack_from('<H', raw, s+0x78+2*k)[0],
          'u16@7a', struct.unpack_from('<H', raw, s+0x7a+2*k)[0],
          'u16@7c', struct.unpack_from('<H', raw, s+0x7c+2*k)[0],
          'u16@7e', struct.unpack_from('<H', raw, s+0x7e+2*k)[0],
          'u16@80', struct.unpack_from('<H', raw, s+0x80+2*k)[0],
          'u16@82', struct.unpack_from('<H', raw, s+0x82+2*k)[0])
# base loc: test 0x78..0x82 against distinct loc groups (consistent per loc)
for off in range(0x74, 0x86, 2):
    for w in (1,2):
        fwd = collections.defaultdict(set); rev = collections.defaultdict(set); ok = True
        for sq, (s, k) in recs.items():
            if k != 0: continue
            v = struct.unpack_from('<H' if w == 2 else '<B', raw, s+off)[0]
            loc = byseq[sq][5]
            fwd[loc].add(v); rev[v].add(loc)
            if len(rev[v]) > 1: ok = False
        uniq = sum(1 for loc, vs in fwd.items() if len(vs) == 1)
        if ok or uniq > 200:
            print('off', hex(off), 'w', w, 'loc->val single', uniq, '/', len(fwd), 'rev ok', ok)
# Print the numeric value seen in each distinct location, top frequent
print('--- loc grouped values at likely offset')
samples = {}
for sq, (s, k) in recs.items():
    if k: continue
    loc = byseq[sq][5]
    samples.setdefault(loc, raw[s+0x78:s+0x84].hex(' '))
for loc in list(samples)[:25]:
    print(repr(loc), samples[loc])
