import os, struct, collections, importlib.util
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'work', 'modzip_modzip.raw'), 'rb').read()
orig = open(os.path.join(ROOT, 'work', 'modzip_basezip.raw'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}
# build recs for mod raw (same dummy scan)
cands = [o for o in range(0, len(raw) - 0x40) if raw[o+0x16:o+0x1b] == b'dummy' and raw[o+0x29:o+0x2e] == b'dummy']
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
# This mod raw may be the user's game-modified version after editor save (not ours)
# Check Oda count & ronin
oda_seq = next(sq for sq, r in byseq.items() if r[1] == '织田信长')
print('oda force', u16(oda_seq, 0x76), 'base', u16(oda_seq, 0x7e))
print('officers with oda force:', sum(1 for sq in recs if u16(sq, 0x76) == u16(oda_seq, 0x76)))
print('officers at oda base:', sum(1 for sq in recs if u16(sq, 0x76) == u16(oda_seq, 0x76)))
print('status counts', collections.Counter(u8(sq, 0x96) for sq in recs))
# Find what changed between mod and orig in the 0x27db area; maybe 'mod' was produced from an editor with different formatting? 
# Just print Oda-count from mod - maybe it's the original (before our change) or user's modified?
for nm in ('津田秀政', '森长可'):
    sq = next(s for s, r in byseq.items() if r[1] == nm)
    print(nm, 'force', u16(sq,0x76), 'base', u16(sq,0x7e), 'status', u8(sq,0x96), 'year', u16(sq,0xBF))
# header diff at 0x27db: see what's there
print('orig around 0x27db', orig[0x27c0:0x2800].hex(' '))
print('mod around 0x27db', raw[0x27c0:0x2800].hex(' '))
