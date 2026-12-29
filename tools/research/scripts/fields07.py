import struct, collections, json

raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
lines = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
hdr = lines[0].split('\t')
rows = [l.split('\t') for l in lines[1:] if l.strip()]
byseq = {int(r[0]): r for r in rows}
print('hdr index map:', {n: i for i, n in enumerate(hdr)})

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

# check +0x96 vs status
stmap = {'一般': 7, '浪人': 3, '-': 8, '公主': 6}
bad = []
for sq, (s, k) in recs.items():
    r = byseq[sq]
    v = raw[s + 0x96 + 2*k]
    if v != stmap[r[6]]:
        bad.append((sq, r[1], r[6], v))
print('status +0x96 mismatches', len(bad), bad[:10])

# print records for selected seq
for sq in list(range(0, 12)) + [41, 50, 1930, 1931]:
    s, k = recs[sq]
    r = byseq[sq]
    vals = ' '.join(f'{raw[s+o+2*k]:02x}' for o in range(0x9b, 0xcc))
    print(f'{sq:4d} {r[1]:8s} status={r[6]:4s} clan={r[4]:8s} loc={r[5]:8s} 9b-cb: {vals}')

# base/clan mapping candidates: test offsets for u16/u8 equals base index?
# build base index by name from bases_clip (sceda19 list 208) and see match
blines = open(r'nobu14_analysis\bases_clip.txt', encoding='utf-8').read().splitlines()
brows = [l.split('\t') for l in blines[1:] if l.strip()]
print('bases_clip rows', len(brows), brows[0][:3])
base_index = {r[1]: int(r[0]) for r in brows}
print('distinct loc', len({r[5] for r in rows if r[5]}), 'in base_index', len({r[5] for r in rows if r[5]} & set(base_index)))
missing = sorted({r[5] for r in rows if r[5]} - set(base_index))
print('missing bases', len(missing), missing[:10])

# find offsets matching base index for k=0 records
def check_off(fieldvals, widths=(2,)):
    hits = collections.Counter()
    for sq, (s, k) in recs.items():
        v = fieldvals.get(sq)
        if v is None: continue
        for w in widths:
            if v >= (1 << (8*w)): continue
            for off in range(0x00, 0xCC):
                p = s + off + 2*k
                if p + w > len(raw): continue
                if struct.unpack_from('<H' if w == 2 else '<B', raw, p)[0] == v:
                    hits[(off, w)] += 1
    return hits
# Use base names for all rows
bv = {}
for sq in recs:
    nm = byseq[sq][5]
    if nm in base_index: bv[sq] = base_index[nm]
    else: bv[sq] = None
h = check_off(bv, (1, 2))
print('base index matches top', [(hex(o), w, c) for (o, w), c in h.most_common(12)])
