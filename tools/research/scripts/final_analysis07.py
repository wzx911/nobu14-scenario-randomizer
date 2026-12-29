import struct, collections
raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
ol = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}
# recompute record starts/k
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
def u16(sq, off):
    s, k = recs[sq]; return struct.unpack_from('<H', raw, s + off + 2*k)[0]
def u8(sq, off):
    s, k = recs[sq]; return raw[s + off + 2*k]
# verify fields all records
print('force field vs clan mapping', collections.Counter())
# clan -> force id from officers with 军团
clan2fid = {}
for sq in recs:
    r = byseq[sq]
    if r[4]:
        v = u16(sq, 0x76)
        clan2fid.setdefault(r[4], set()).add(v)
print('clan force multi', {k: v for k, v in clan2fid.items() if len(v) > 1})
clan2fid = {k: next(iter(v)) for k, v in clan2fid.items()}
badf = [sq for sq in recs if byseq[sq][4] and u16(sq, 0x76) != clan2fid[byseq[sq][4]]]
print('force mismatches all records', len(badf))
# verify 0x96
stmap = {'一般': 7, '浪人': 3, '-': 8, '公主': 6}
print('status mismatches all', sum(1 for sq in recs if u8(sq, 0x96) != stmap[byseq[sq][6]]))
# base list
bl = open(r'work\bases07.txt', encoding='utf-8').read().splitlines()
brows = [l.split('\t') for l in bl[1:] if l.strip()]
name2seq = {r[1]: int(r[0]) for r in orows}
base_by_id = {int(r[0]): r for r in brows}
# base starts via pop/loy
starts = {}
ambigu = []
for r in brows:
    bid = int(r[0]); pop = int(r[8]); loy = int(r[18])
    pat = struct.pack('<II', pop, loy)
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    if len(hits) == 1: starts[bid] = hits[0] - 0x60
    else: ambigu.append((bid, hits))
print('ambiguous bases', [(b, [hex(x) for x in h]) for b, h in ambigu])
# resolve ambiguous by castellan +0x40
for bid, hits in ambigu:
    cseq = name2seq[base_by_id[bid][4]]
    for q in hits:
        st = q - 0x60
        if struct.unpack_from('<H', raw, st + 0x40)[0] == cseq:
            starts[bid] = st
print('starts', len(starts))
# owner force id per base from base 军团 name -> officer 军团 -> force
# Use any officer whose 军团 equals base 军团 name
base_force = {}
for bid, r in base_by_id.items():
    owner = r[3]
    base_force[bid] = clan2fid.get(owner)
print('owner force missing', {b: base_by_id[b][3] for b in base_by_id if base_force[b] is None})
# scan offsets for u16 matching base force
for off in range(0, 0x100, 2):
    hit = 0; tot = 0
    for bid, st in starts.items():
        if base_force[bid] is None: continue
        tot += 1
        if struct.unpack_from('<H', raw, st + off)[0] == base_force[bid]: hit += 1
    if hit > 200:
        print('owner force offset', hex(off), hit, '/', tot)
# verify base id field at 0x44 and castellan at 0x40
badb = []; badc = []
for bid, st in starts.items():
    if struct.unpack_from('<H', raw, st + 0x44)[0] != bid: badb.append(bid)
    if struct.unpack_from('<H', raw, st + 0x40)[0] != name2seq[base_by_id[bid][4]]: badc.append(bid)
print('base id mismatches', len(badb), badb[:10], 'castellan mismatches', len(badc), badc[:10])
# seat validation: base whose 城主 == clan (daimyo) and 军团 == clan
seats = [(int(r[0]), r[1], r[3], r[4]) for r in brows if r[4] == r[3]]
print('seats', len(seats), 'unique clans', len({s[2] for s in seats}), 'unique base ids', len({s[0] for s in seats}))
# non-seat bases count and 一般 officers at them
non_seat_ids = [int(r[0]) for r in brows if r[4] != r[3]]
print('non-seat bases', len(non_seat_ids))
# Count 一般 at seats vs non-seats
gen = [sq for sq in recs if byseq[sq][6] == '一般']
seat_ids = {s[0] for s in seats}
loc2base = {r[1]: int(r[0]) for r in brows}
n_seat = sum(1 for sq in gen if loc2base.get(byseq[sq][5]) in seat_ids)
print('一般 at seats', n_seat, 'at non-seat', len(gen) - n_seat)
# how many non-seat base 城主 are 一般
cast_at_non = sum(1 for bid in non_seat_ids if base_by_id[bid][4] in name2seq and byseq[name2seq[base_by_id[bid][4]]][6] == '一般')
print('non-seat castellan 一般', cast_at_non)
# how many 一般 non-daimyo have 城主 elsewhere
cast_seq = {name2seq[r[4]] for r in brows}
daimyo_seq = {sq for sq in gen if byseq[sq][1] == byseq[sq][4]}
nond = [sq for sq in gen if sq not in daimyo_seq]
print('nondaimyo general', len(nond), 'of which castellans', sum(1 for sq in nond if sq in cast_seq))
# existing ronin, princess, '-'
for st in ('浪人', '公主', '-'):
    ss = [sq for sq in recs if byseq[sq][6] == st]
    print(st, len(ss), 'force none', sum(1 for sq in ss if u16(sq, 0x76) == 0xffff), 'loc none', sum(1 for sq in ss if u16(sq, 0x7e) == 0), 'year0', sum(1 for sq in ss if struct.unpack_from('<H', raw, recs[sq][0] + 0xBF + 2*recs[sq][1])[0] == 0))
# service year check all
bad_y = []
for sq in recs:
    s, k = recs[sq]
    y = struct.unpack_from('<H', raw, s + 0xBF + 2*k)[0]
    exp = int(byseq[sq][28])
    if y != exp: bad_y.append((sq, exp, y))
print('service year mismatches all', len(bad_y), bad_y[:5])
# base 97/153 fix check
for bid in (97, 153):
    st = starts[bid]
    print('base', bid, base_by_id[bid][1], 'start', hex(st), 'base id@44', struct.unpack_from('<H', raw, st+0x44)[0], 'cast@40', struct.unpack_from('<H', raw, st+0x40)[0], 'expected cast', name2seq[base_by_id[bid][4]])
