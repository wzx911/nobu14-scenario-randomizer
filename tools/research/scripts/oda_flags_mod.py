import os, struct
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'work', 'modzip_modzip.raw'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}
cands = [o for o in range(0, len(raw) - 0x40) if raw[o+0x16:o+0x1b] == b'dummy' and raw[o+0x29:o+0x2e] == b'dummy']
blocks = []; cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500: blocks.append(cur); cur = [s]
    else: cur.append(s)
blocks.append(cur)
recs = {}
for blk, (lo, hi) in zip(blocks[2:], [(0,1910),(1930,1960),(2100,2180),(2300,2366)]):
    for s, sq in zip(blk, range(lo, hi)):
        r = byseq[sq]
        # find k by nearest next start
        idx = blk.index(s)
        if idx + 1 < len(blk):
            k = (blk[idx+1] - s - 0xCC) // 2
        else:
            k = 0
        recs[sq] = (s, k)

# print for officers of 织田家 in the modified raw (force id = 24), their flags 0x?? and 血族
def name_of(s):
    return raw[s:s+11].split(b'\0')[0].decode('big5','replace') + raw[s+11:s+22].split(b'\0')[0].decode('big5','replace')
for sq in sorted(recs):
    s, k = recs[sq]
    force = struct.unpack_from('<H', raw, s + 0x76 + 2*k)[0]
    if force == 24:
        status = raw[s + 0x96 + 2*k]
        # flag field? find offset by matching original export? use field 0xbe? Let's just print bytes 0xb8-0xc6
        print(sq, name_of(s), 'status', status, 'bytes 0xb8-0xc8:', raw[s+0xb8+2*k:s+0xc8+2*k].hex(' '))
