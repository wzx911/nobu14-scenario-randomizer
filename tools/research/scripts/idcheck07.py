import struct, collections, json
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
# map 1-based/whatever seq -> officer id if 0 based
# first record seq 0 at block 0x26fad? verify names match.
def dec(b):
    try: return b.decode('big5')
    except: return b.decode('big5','replace')
for sq in [0, 1, 6, 19, 123, 1909, 1930, 2365]:
    s, k = recs[sq]
    sur = dec(raw[s:s+11].split(b'\0')[0]); giv = dec(raw[s+11:s+22].split(b'\0')[0])
    print(sq, byseq[sq][1], '| raw:', sur, giv, '| k', k, '| start', hex(s))
