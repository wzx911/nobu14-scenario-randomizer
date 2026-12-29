import struct, collections

raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
lines = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
hdr = lines[0].split('\t')
rows = [l.split('\t') for l in lines[1:] if l.strip()]
byseq = {int(r[0]): r for r in rows}

cands = []
for o in range(0, len(raw) - 0x40):
    if raw[o+0x16:o+0x1b] == b'dummy' and raw[o+0x29:o+0x2e] == b'dummy':
        cands.append(o)
blocks = []
cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500:
        blocks.append(cur); cur = [s]
    else:
        cur.append(s)
blocks.append(cur)

recs = {}
for blk, (lo, hi) in zip(blocks[2:], [(0,1910),(1930,1960),(2100,2180),(2300,2366)]):
    for s, sq in zip(blk, range(lo, hi)):
        r = byseq[sq]
        target = bytes(int(r[18+c]) for c in range(4))
        found = None
        for off in (0x92, 0x94, 0x96, 0x98):
            if raw[s+off:s+off+4] == target:
                found = off; break
        recs[sq] = (s, (found - 0x92)//2)

k0 = {sq: (s, k) for sq, (s, k) in recs.items() if k == 0}
print('k0', len(k0))

def analyze(col, label):
    # read values from bytes; test offsets where value is a function of col
    out = []
    for off in range(0x00, 0xCC):
        for w in (1, 2):
            if off + w > 0xCC: continue
            mapping = {}
            rev = collections.defaultdict(set)
            ok = True
            for sq, (s, k) in k0.items():
                v = struct.unpack_from('<H' if w == 2 else '<B', raw, s + off)[0]
                c = byseq[sq][col]
                rev[v].add(c)
                if v in mapping and mapping[v] != c:
                    ok = False; break
                mapping[v] = c
            if not ok: continue
            # reverse: same col -> same value?
            fwd = collections.defaultdict(set)
            for v, cs in rev.items():
                for c in cs: fwd[c].add(v)
            uniq = sum(1 for c, vs in fwd.items() if len(vs) == 1)
            frac = uniq / len(fwd)
            out.append((round(frac,3), len(rev), len(fwd), hex(off), w))
    print('---', label)
    for x in sorted(out, reverse=True)[:12]:
        print('  frac', x[0], 'distinctvals', x[1], 'distinctcols', x[2], 'off', x[3], 'w', x[4])

analyze(4, '军团')
analyze(5, '所在')
analyze(6, '身分')
analyze(29, '主な登場国')
analyze(37, '声')
analyze(38, '格付')
print('--- values at 0x9b..0xc0 for a few records by clan')
for sq in [0, 6, 7, 10, 41, 50]:
    s, k = recs[sq]
    r = byseq[sq]
    print(sq, r[1], 'clan', r[4], 'loc', r[5], ' 9b..bc:', raw[s+0x9b:s+0xbd].hex(' '), ' bd..c5:', raw[s+0xbd:s+0xc6].hex(' '))
