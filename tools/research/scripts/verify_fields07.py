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

def u16(sq, off):
    s, k = recs[sq]; return struct.unpack_from('<H', raw, s + off + 2*k)[0]
def u8(sq, off):
    s, k = recs[sq]; return raw[s + off + 2*k]

# base name -> index from bases_clip
blines = open(r'nobu14_analysis\bases_clip.txt', encoding='utf-8').read().splitlines()
brows = [l.split('\t') for l in blines[1:] if l.strip()]
base_index = {r[1]: int(r[0]) for r in brows}
# clan -> force id: use force list order and recover names from mojibake
flines = open(r'nobu14_analysis\sceda07\forces07.txt', encoding='utf-8').read().splitlines()
frows = [l.split('\t') for l in flines[1:] if l.strip()]
def recover(s):
    try: return s.encode('gbk').decode('big5')
    except Exception: return s
force_by_clan = {}
for fr in frows:
    nm = recover(fr[1])
    force_by_clan[fr[1]] = int(fr[0])
print('force names recovered first:', [(r[0], recover(r[1]), recover(r[3])) for r in frows[:5]])

# verify force field 0x76 vs clan force id for all records with nonempty clan
badf = []
for sq in recs:
    r = byseq[sq]
    c = r[4]
    v = u16(sq, 0x76)
    if c:
        if v != force_by_clan.get(c, None):
            badf.append((sq, r[1], c, v))
    else:
        if v != 0xffff:
            badf.append((sq, r[1], c, v))
print('force field mismatches', len(badf), badf[:5])
# try 0x82
bad82 = []
for sq in recs:
    r = byseq[sq]; c = r[4]; v = u16(sq, 0x82)
    exp = force_by_clan.get(c, 0xffff) if c else None
    if exp is not None and v != exp:
        bad82.append((sq, r[1], c, v, exp))
print('0x82 mismatches (nonempty clans only)', len(bad82), bad82[:10])
print('0x82 value for empty-clan by status:', collections.Counter((byseq[sq][6], u16(sq, 0x82)) for sq in recs if not byseq[sq][4]).most_common(10))

# verify base field 0x7e vs base name index for all records with nonempty loc
badb = []
for sq in recs:
    r = byseq[sq]; b = r[5]
    v = u16(sq, 0x7e)
    if b:
        if v != base_index.get(b, None):
            badb.append((sq, r[1], b, v, base_index.get(b)))
    else:
        if v != 0:
            badb.append((sq, r[1], b, v, None))
print('base field 0x7e mismatches', len(badb), badb[:10])
# 0x78 and others?
for off in (0x74, 0x78, 0x7a, 0x7c, 0x80, 0x82, 0x84):
    pass
# Show a couple full field values
for sq in (0, 6, 10, 19, 41, 50, 1930):
    r = byseq[sq]
    print(sq, r[1], 'clan', r[4], 'loc', r[5], 'status', r[6],
          '| 76=%04x 78=%04x 7a=%04x 7c=%04x 7e=%04x 80=%04x 82=%04x 84=%04x 96=%02x bf=%d c1=%02x c2=%02x' % (
              u16(sq,0x76),u16(sq,0x78),u16(sq,0x7a),u16(sq,0x7c),u16(sq,0x7e),u16(sq,0x80),u16(sq,0x82),u16(sq,0x84),u8(sq,0x96),u16(sq,0xbf),u8(sq,0xc1),u8(sq,0xc2)))
# check c1/c2 distribution for 一般 vs 浪人
print('c1/c2 by status', collections.Counter((byseq[sq][6], u8(sq,0xc1), u8(sq,0xc2)) for sq in recs).most_common(12))
# Does 0x82 == force for 一般? check when force id equals 0xffff?
print('status x 0x82==0xffff', collections.Counter((byseq[sq][6], u16(sq,0x82)==0xffff) for sq in recs))
print('status x 0x7e==0xffff', collections.Counter((byseq[sq][6], u16(sq,0x7e)==0xffff) for sq in recs))
print('status x 0x7e==0', collections.Counter((byseq[sq][6], u16(sq,0x7e)==0) for sq in recs))
