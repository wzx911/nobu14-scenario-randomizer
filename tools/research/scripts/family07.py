import struct, collections, json

raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
lines = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
hdr = lines[0].split('\t'); rows = [l.split('\t') for l in lines[1:] if l.strip()]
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

# compare 0x82 with 血族 column
for sq in [0, 1, 4, 6, 7, 10, 41, 50, 1930]:
    r = byseq[sq]
    print(sq, r[1], '血族', repr(r[11]), '0x82', u16(sq, 0x82), 'clan', r[4], '0x76', u16(sq, 0x76), 'loc', r[5], '0x7e', u16(sq, 0x7e))
# test 0x82 == int(血族) for all
hit = 0; tot = 0
for sq in recs:
    v = byseq[sq][11].strip()
    if v.isdigit():
        tot += 1
        if u16(sq, 0x82) == int(v): hit += 1
print('0x82 == 血族', hit, '/', tot)
# 0x82 perhaps clan/family id; check distinct per (军团, 血族)
print('0x82 distinct count', len({u16(sq,0x82) for sq in recs}), 'max', max(u16(sq,0x82) for sq in recs))
print('0x76 distinct count', len({u16(sq,0x76) for sq in recs if u16(sq,0x76)!=0xffff}))
# check 0x82 == base? no
# 一般 sample death/birth
mins = [int(byseq[sq][27]) for sq in recs if byseq[sq][6]=='一般']
print('一般 没年 min', min(mins), 'count <1615', sum(1 for v in mins if v<1615))
print('一般 没年 range', min(mins), max(mins))
# birth late
births = [int(byseq[sq][25]) for sq in recs if byseq[sq][6]=='一般']
print('一般 生年 max', max(births), 'count >1615', sum(1 for v in births if v>1615))
# save base names mapping
locmap = {}
for sq, (s,k) in recs.items():
    loc = byseq[sq][5]
    if loc:
        v = u16(sq, 0x7e)
        locmap.setdefault(loc, set()).add(v)
print('loc->base ids multi', {k:v for k,v in locmap.items() if len(v)>1})
print('num locs with id', len(locmap), 'max id', max(next(iter(v)) for v in locmap.values()))
json.dump({k: next(iter(v)) for k,v in sorted(locmap.items())}, open(r'work\sceda07_locmap.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
# check whether base ids contiguous
ids = sorted(next(iter(v)) for v in locmap.values())
print('base ids sorted head/tail', ids[:20], ids[-20:])
missing = sorted(set(range(max(ids)+1)) - set(ids))
print('missing base ids', len(missing), missing[:30])
