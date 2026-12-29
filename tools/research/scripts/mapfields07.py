import collections, struct, json

raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
lines = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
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
# blocks 2..5 are officers (block 2 main 1910, 3:30 4:80 5:66)
recs = []
seq_ranges = [(0, 1910), (1930, 1960), (2100, 2180), (2300, 2366)]
for blk, (lo, hi) in zip(blocks[2:], seq_ranges):
    seqs = list(range(lo, hi))
    print('block', hex(blk[0]), 'n', len(blk), 'seqs', lo, hi, len(seqs))
    for s, sq in zip(blk, seqs):
        r = byseq[sq]
        recs.append((sq, s, r))
print('recs', len(recs))

# determine k by locating stat 4 bytes
kmap = {}
bad = []
for sq, s, r in recs:
    target = bytes(int(r[18 + c]) for c in range(4))
    found = None
    for off in (0x92, 0x94, 0x96, 0x98):
        if raw[s+off:s+off+4] == target:
            found = off
            break
    if found is None:
        # search wider
        p = raw.find(target, s+0x80, s+0xc0)
        bad.append((sq, r[1], hex(s), target.hex(), hex(p-s) if p >= 0 else None))
    else:
        kmap[sq] = (found - 0x92) // 2
print('k determined', len(kmap), 'bad', len(bad), bad[:10])
print('k dist', collections.Counter(kmap.values()))

# test field offsets for service year (u16), force (u8/u16), location, identity
def test_vals(col, values):
    # values: dict seq -> int
    hits = collections.Counter()
    for sq, s, r in recs:
        if sq not in kmap or sq not in values: continue
        k = kmap[sq]
        v = values[sq]
        if v is None: continue
        for w in (1, 2):
            if v >= (1 << (8*w)): continue
            for off in range(0x60, 0xc8, 1):
                p = s + off + 2*k
                if p+w > len(raw): continue
                if struct.unpack_from('<H' if w == 2 else '<B', raw, p)[0] == v:
                    hits[(off, w)] += 1
    return hits

for name, ci in [('仕官年', 28), ('血族', 11), ('相性', 30), ('創造力', 31), ('性别', 7)]:
    vals = {}
    for sq, s, r in recs:
        try: vals[sq] = int(r[ci].strip())
        except: vals[sq] = None
    h = test_vals(ci, vals)
    total = len([v for v in vals.values() if v is not None])
    print(name, 'total', total, 'top', [(hex(o), w, c) for (o, w), c in h.most_common(8)])
