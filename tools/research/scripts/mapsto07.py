import collections, struct, json, os
raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
lines = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
hdr = lines[0].split('\t'); rows = [l.split('\t') for l in lines[1:] if l.strip()]
print('rows', len(rows))
# candidate starts
idx = []
for o in range(0, len(raw) - 0x40):
    if raw[o+0x16:o+0x1b] == b'dummy' and raw[o+0x29:o+0x2e] == b'dummy':
        idx.append(o)
print('cand', len(idx))
# blocks
blocks = []; cur = [idx[0]]
for s in idx[1:]:
    if s - cur[-1] > 500:
        blocks.append(cur); cur = [s]
    else: cur.append(s)
blocks.append(cur)
print('blocks', [(hex(b[0]), len(b)) for b in blocks])
offs = [o for b in blocks for o in b]
print('total', len(offs))
# k from gaps inside blocks
ks = {}
for b in blocks:
    for i, o in enumerate(b[:-1]):
        k = (b[i+1] - o - 0xCC) // 2
        ks[o] = k
# last of each block unknown; infer later; print first few
for o in offs[:5]:
    print(hex(o), ks.get(o))
# check 名称 vs raw name for first rows
for i in range(5):
    s = offs[i]
    print(i, rows[i][1], rows[i][0], hex(s), 'k', ks.get(s))
# Try to find 仕官年 at 0xBF + 2k for rows where known
for base in (0xBF, 0xBD, 0xC1, 0xBE, 0xC0):
    hit = 0; total = 0
    for i, (row, o) in enumerate(zip(rows, offs)):
        k = ks.get(o)
        if k is None: continue
        v = row[28].strip()
        try: val = int(v)
        except: continue
        p = o + base + 2*k
        if 0 <= p < len(raw)-1:
            w = struct.unpack_from('<H', raw, p)[0]
            total += 1
            if w == val: hit += 1
    print('base', hex(base), 'hit', hit, '/', total)
