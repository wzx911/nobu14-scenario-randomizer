import struct, collections, json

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

def dump(sq):
    s, k = recs[sq]
    r = byseq[sq]
    print('=== seq', sq, r[1], 'clan=', r[4], 'loc=', r[5], 'status=', r[6], 'k=', k, 'start', hex(s))
    base = s
    for i in range(0, 0xD0, 16):
        chunk = raw[base+i:base+i+16]
        print(f'{i:04x}  ' + ' '.join(f'{x:02x}' for x in chunk))
for sq in (0, 41, 50, 1930):
    dump(sq)

# diff of records with same k (k=0) over known field region
def recbytes(sq):
    s, k = recs[sq]
    return raw[s:s+0xCC+2*k]
common = [sq for sq in recs if recs[sq][1] == 0]
print('k0 count', len(common))
# find record groups with same status, different clan/loc
for sq in common[:3]:
    pass
# Correlate byte/u16 at each offset with column values for k=0 subset
def correlate(col):
    vals = {}
    for sq in common:
        v = byseq[sq][col]
        vals[sq] = v
    hits = []
    for off in range(0x50, 0xCC):
        # try u8 and u16 read matching numeric columns
        pass
# print numeric fields per record: maybe force at +0x6a? mapped known: 6a=战法? Actually war at 0x6a? doc says war +0x6A u16
for sq in (0, 41, 50, 1930):
    s, k = recs[sq]
    r = byseq[sq]
    print(sq, r[1], 'clan', r[4], 'loc', r[5], 'status', r[6], 'war', r[22], 'svc', r[28], 'birth', r[25], 'appear', r[26], 'death', r[27])
    print('  u16@6a', struct.unpack_from('<H', raw, s+0x6a+2*k)[0], 'u16@62', struct.unpack_from('<H', raw, s+0x62+2*k)[0],
          'bytes 60-84', raw[s+0x60+2*k:s+0x84+2*k].hex(' '))
