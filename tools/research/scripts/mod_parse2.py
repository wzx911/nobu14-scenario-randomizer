import os, struct, collections, importlib.util
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'work', 'modzip_modzip.raw'), 'rb').read()
print('len', len(raw))
# parse blocks
cands = [o for o in range(0, len(raw) - 0x40) if raw[o+0x16:o+0x1b] == b'dummy' and raw[o+0x29:o+0x2e] == b'dummy']
blocks = []; cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500: blocks.append(cur); cur = [s]
    else: cur.append(s)
blocks.append(cur)
print('blocks', [(hex(b[0]), len(b)) for b in blocks])
# identify k by gaps for each block; then read fields raw
def name_of(s):
    sur = raw[s:s+11].split(b'\0')[0].decode('big5', 'replace')
    giv = raw[s+11:s+22].split(b'\0')[0].decode('big5', 'replace')
    return sur + giv

recs = []
seq_ranges = [(0,1910),(1930,1960),(2100,2180),(2300,2366)]
allrecs = {}
for blk, (lo, hi) in zip(blocks[2:], seq_ranges):
    for idx, s in enumerate(blk):
        sq = lo + idx
        # k from next gap
        if idx + 1 < len(blk):
            k = (blk[idx+1] - s - 0xCC) // 2
        else:
            k = 0
        allrecs[sq] = (s, k)
# read fields
def u16(sq, off):
    s, k = allrecs[sq]; return struct.unpack_from('<H', raw, s + off + 2*k)[0]
def u8(sq, off):
    s, k = allrecs[sq]; return raw[s + off + 2*k]
stmap = {3:'浪人',7:'一般',6:'公主',8:'-'}
# find oda daimyo by name
oda_seq = None
for sq in allrecs:
    s, k = allrecs[sq]
    nm = name_of(s)
    if nm in ('織田信長','织田信长'):
        oda_seq = sq; break
print('oda seq', oda_seq)
if oda_seq:
    f = u16(oda_seq, 0x76); b = u16(oda_seq, 0x7e)
    print('oda force', f, 'base', b)
    print('officers with force', f, ':', sum(1 for sq in allrecs if u16(sq, 0x76) == f))
    print('   status', collections.Counter(stmap.get(u8(sq,0x96), u8(sq,0x96)) for sq in allrecs if u16(sq,0x76) == f))
    print('officers at oda base', sum(1 for sq in allrecs if u16(sq,0x7e) == b))
# print status distribution over all
print('status dist', collections.Counter(u8(sq, 0x96) for sq in allrecs))
print('force ffff', sum(1 for sq in allrecs if u16(sq,0x76) == 0xFFFF))
# sample names/fields for known
for sq in list(allrecs)[:3] + [oda_seq]:
    s, k = allrecs[sq]
    print(sq, name_of(s), 'k', k, 'force', u16(sq, 0x76), 'base', u16(sq,0x7e), 'status', u8(sq,0x96), 'year', u16(sq,0xBF))
