import struct, collections, json
raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
ol = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}
name2seq = {r[1]: int(r[0]) for r in orows}
bl = open(r'work\bases07.txt', encoding='utf-8').read().splitlines()
br = [l.split('\t') for l in bl[1:] if l.strip()]
base_by_id = {int(r[0]): r for r in br}
# resolves
starts = {}
for r in br:
    bid = int(r[0]); pat = struct.pack('<II', int(r[8]), int(r[18]))
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    if len(hits) > 1:
        c = name2seq[r[4]]
        hits = [q for q in hits if struct.unpack_from('<H', raw, q-0x60+0x40)[0] == c]
    starts[bid] = hits[0] - 0x60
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
# base clan -> force id from base 0x3e (owner)
base_force = {bid: struct.unpack_from('<H', raw, st+0x3e)[0] for bid, st in starts.items()}
# officers general at wrong owner base?
bad = []
for sq, (s, k) in recs.items():
    r = byseq[sq]
    if r[6] == '一般':
        bid = struct.unpack_from('<H', raw, s+0x7e+2*k)[0]
        fid = struct.unpack_from('<H', raw, s+0x76+2*k)[0]
        if base_force[bid] != fid:
            bad.append((sq, r[1], r[4], r[5], bid, base_force[bid], fid))
print('一般 at foreign base', len(bad), bad[:10])
# castellan 0x40 vs officer's base/force
badc = []
for bid, st in starts.items():
    cseq = struct.unpack_from('<H', raw, st+0x40)[0]
    s, k = recs[cseq]
    ob = struct.unpack_from('<H', raw, s+0x7e+2*k)[0]
    of = struct.unpack_from('<H', raw, s+0x76+2*k)[0]
    if ob != bid or of != base_force[bid] or byseq[cseq][6] != '一般':
        badc.append((bid, base_by_id[bid][1], cseq, byseq[cseq][1], ob, of, byseq[cseq][6]))
print('castellan inconsistency', len(badc), badc[:5])
# daimyo city current 一般 counts
seats = {c: b for c, b in ((r[3], r) for r in br if r[4] == r[3])}
print('seats', len(seats))
cnt = collections.Counter((byseq[sq][5]) for sq in recs if byseq[sq][6] == '一般')
print('current 一般 per seat', collections.Counter(cnt[b[1]] for b in seats.values()))
print('sum all 一般', sum(cnt.values()))
# base id -> owner clan name
print('distinct owners', len({base_force[b] for b in base_force}))
# force id -> daimyo seat base/name; force id from 0x76 equals base owner 0x3e
f2seat = {}
for c, b in seats.items():
    f2seat[base_force[int(b[0])]] = (int(b[0]), b[1], c)
print('forces mapped', len(f2seat))
# check all 76 daimyo have unique seat base and force
print('seat unique', len({v[0] for v in f2seat.values()}))
# distribution of 一般 pool at seats vs non-seats
seat_bases = {v[0] for v in f2seat.values()}
pool = [sq for sq in recs if byseq[sq][6] == '一般' and byseq[sq][1] != byseq[sq][4]]
print('non-daimyo 一般', len(pool), 'at seat', sum(1 for sq in pool if struct.unpack_from('<H', raw, recs[sq][0]+0x7e+2*recs[sq][1])[0] in seat_bases))
