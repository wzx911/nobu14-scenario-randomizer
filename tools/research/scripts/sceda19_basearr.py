# -*- coding: utf-8 -*-
"""检查 sceda19 的据点记录是否有同样 4 个子名单结构（若结构同，可对比 arr3 语义）。"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda19.raw.bin'), 'rb').read()
print('raw19 len', len(raw))
# Find base id candidate: base 0 name 德山馆? sceda19 is another scenario; use editor export if any
# We only need to know if pattern "count0,count,ids,count,count,ids..." exists. Search for bases: use known base offset? Not known.
# Try: find u32 count sequences. Easier: find the same structure via a known base record: 德山馆 with base id at P-0x24 etc.
# locate pop/loy by finding base id? We don't have export. Let's scan for pattern: R+0x3c base_id == 0..277.
# Approach: find u32 values at positions where following small ints match base id pattern.
# Alternative: look at 02 doc: base record fields. Search for 278*4 = small.
# Let's try find base record start pattern: 16 zero bytes then u32 n then n u16 ids then 4 lists then zeros...
# Brute: find candidate R where raw[R:R+16]==0 and n at R+0x10 in 1..60 and ids at R+0x14 all < 2500, then list structure follows and fixed part has base id at +0x3c == expected?
bases = []
for R in range(0, len(raw) - 0x200):
    if raw[R:R+16] != b'\x00' * 16: continue
    n = struct.unpack_from('<I', raw, R + 0x10)[0]
    if not (1 <= n <= 60): continue
    ids = [struct.unpack_from('<H', raw, R + 0x14 + 2*i)[0] for i in range(n)]
    if any(x == 0 or x > 2500 for x in ids): continue
    pos = R + 0x14 + 2*n
    ok = True; lists = []
    for k in range(4):
        if pos + 4 > len(raw): ok = False; break
        c = struct.unpack_from('<I', raw, pos)[0]
        if c > 60 or pos + 4 + 2*c > len(raw): ok = False; break
        lists.append([struct.unpack_from('<H', raw, pos + 4 + 2*j)[0] for j in range(c)])
        pos += 4 + 2*c
    if ok:
        bases.append((R, n, lists))
print('candidate base records found:', len(bases))
if bases:
    print('first 5:', [(hex(R), n, [len(l) for l in lists]) for R, n, lists in bases[:5]])
    print('list count distribution:', collections.Counter(tuple(len(l) for l in lists) for R, n, lists in bases).most_common(10))
    print('total arr0..arr3 entries:', [sum(len(l[k]) for _, _, l in bases) for k in range(4)])
