# -*- coding: utf-8 -*-
"""验证 base 记录的武将列表（0x10 count + ids）是否与导出数据一致；并寻找 per-force 列表"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh)}
bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}
bn = {int(r[0]): r for r in brows}
order = sorted(bn)
name2seq = {}
for r in orows: name2seq.setdefault(r[1], []).append(int(r[0]))

# base fixed part: pop position; use pop-0x60 as anchor where base id at +0x3c verified
pop_pos = {}
for r in brows:
    bid = int(r[0])
    pat = struct.pack('<II', int(r[bhi['人口']]), int(r[bhi['民忠']]))
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    if len(hits) > 1:
        c = name2seq[r[bhi['城主']]][0]
        hits = [q for q in hits if struct.unpack_from('<H', raw, q - 0x60 + 0x40)[0] == c]
    pop_pos[bid] = hits[0]

def find_gen_list(bid):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[bid][bhi['名称']])
    n = len(exp); expset = set(exp)
    P = pop_pos[bid]
    for cp in range(P - 0x300, P + 0x10, 2):
        if cp < 0 or cp + 4 + 2 * n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2 * i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            # check surrounding: count-16? R = cp - 0x10 is record start; base id at R+0x3c should equal bid?
            R = cp - 0x10
            return cp, ids
    return None, None

ok = 0; bad = []; info = {}
for b in order:
    cp, ids = find_gen_list(b)
    if cp is None: bad.append(b)
    else:
        ok += 1; info[b] = cp
print('base general list found', ok, 'bad', len(bad))
# check base id at R+0x3c with R = cp - 0x10 (varies)
hits = 0
for b in info:
    R = info[b] - 0x10
    if struct.unpack_from('<H', raw, R + 0x3c)[0] == b: hits += 1
print('R=cp-0x10; R+0x3c == bid:', hits, '/', len(info))
# examine base 3 R
b = 3; cp = info[b]; R = cp - 0x10
print('base 3 cp', hex(cp), 'R', hex(R), 'R+0..0x60:')
for i in range(0, 0x60, 16):
    print(f'{i:02x}: ' + raw[R+i:R+i+16].hex(' '))
print('expected base id 3, castellan seq', name2seq[bn[b][bhi['城主']]][0])
print('at R+0x3c', struct.unpack_from('<H', raw, R+0x3c)[0], 'R+0x40', struct.unpack_from('<H', raw, R+0x40)[0])
# scan fields of R for 3 and castellan
for off in range(0, 0x80, 2):
    v = struct.unpack_from('<H', raw, R + off)[0]
    if v in (b, name2seq[bn[b][bhi['城主']]][0]):
        print('  match at +0x%x = %d' % (off, v))

# per-force officer lists search (original general only)
force_offs = collections.defaultdict(list)
for sq, r in byseq.items():
    if r[hi['身分']] == '一般' and r[hi['军团']]:
        force_offs[r[hi['军团']]].append(sq)
# search for sequence of ids for a few clans
for clan in ['蛎崎季广', '南部晴政', '池田恒兴', '相良义阳', '津轻为信']:
    ids = sorted(force_offs[clan]); n = len(ids)
    pat = b''.join(struct.pack('<H', x) for x in ids)
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    print('force', clan, 'n', n, 'exact sorted seq hits', [hex(x) for x in hits[:10]])
    if not hits and n < 40:
        # find any contiguous run of the ids in any order
        for L in range(0, len(raw) - 2 * n):
            if struct.unpack_from('<H', raw, L)[0] in set(ids):
                window = [struct.unpack_from('<H', raw, L + 2*i)[0] for i in range(n)]
                if set(window) == set(ids):
                    print('   unordered hit at', hex(L)); break
