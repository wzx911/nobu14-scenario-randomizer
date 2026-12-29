# -*- coding: utf-8 -*-
"""检查 base 75 与 91 之间的 70k 区域是否藏着 15 个额外据点记录（76..90）"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()

# scan the region for base-like record heads: 16 zeros + u32 n(0..80) + ids + 4 lists
lo, hi = 0x19b20b, 0x1ac470
cands = []
R = lo
while R < hi - 0x100:
    if raw[R:R+16] != b'\x00' * 16:
        R += 1; continue
    n = struct.unpack_from('<I', raw, R + 0x10)[0]
    if n > 80:
        R += 1; continue
    pos = R + 0x14 + 2*n
    ok = True; lists = []
    for k in range(4):
        if pos + 4 > len(raw): ok = False; break
        c = struct.unpack_from('<I', raw, pos)[0]
        if c > 80 or pos + 4 + 2*c > len(raw): ok = False; break
        lists.append([struct.unpack_from('<H', raw, pos + 4 + 2*j)[0] for j in range(c)])
        pos += 4 + 2*c
    if not ok:
        R += 1; continue
    F = pos
    bid = struct.unpack_from('<H', raw, F)[0]
    cast = struct.unpack_from('<H', raw, F + 4)[0]
    bld = struct.unpack_from('<H', raw, F + 6)[0]
    if bid <= 600 and cast < 3000 and bld < 100:
        cands.append((R, n, lists, F, bid, cast, bld))
        # skip to after F's fixed part (pop at F+0x24)
        if F + 0x24 <= len(raw):
            R = F + 0x80   # advance
            continue
    R += 1
for c in cands:
    R, n, lists, F, bid, cast, bld = c
    print('R', hex(R), 'bid', bid, 'n', n, 'lists', [len(l) for l in lists], 'F', hex(F), 'cast', cast, 'bld', bld)
print('count', len(cands))
# Also scan all such records in whole raw to compare with 278 editor bases
