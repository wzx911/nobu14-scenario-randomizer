# -*- coding: utf-8 -*-
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()

ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh)}

bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}
name2seq = {r[1]: int(r[0]) for r in orows}
bn = {int(r[0]): r for r in brows}

bst = {}
for r in brows:
    bid = int(r[0])
    pat = struct.pack('<II', int(r[bhi['人口']]), int(r[bhi['民忠']]))
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    if len(hits) > 1:
        c = name2seq[r[bhi['城主']]]
        hits = [q for q in hits if struct.unpack_from('<H', raw, q - 0x60 + 0x40)[0] == c]
    bst[bid] = hits[0] - 0x60
order = sorted(bst, key=lambda b: bst[b])

print('bid name n size 2n size-2n (0x10+4) rem')
rows_out = []
for i, bid in enumerate(order):
    st = bst[bid]; en = bst[order[i+1]] if i + 1 < len(order) else len(raw)
    size = en - st
    n = struct.unpack_from('<I', raw, st + 0x10)[0]
    rem = size - (0x14 + 2 * n)
    rows_out.append((bid, size, n, rem))
    if i < 15 or rem not in (x[3] for x in rows_out[:i]) and i < 60:
        pass
for bid, size, n, rem in rows_out[:15]:
    print('%3d %-8s n=%3d size=%5d rem=%d' % (bid, bn[bid][bhi['名称']], n, size, rem))
print('rem distribution:', collections.Counter(r[3] for r in rows_out).most_common(15))
# check counts equal located
bad = []
for bid, size, n, rem in rows_out:
    exp = len([sq for sq in byseq if byseq[sq][hi['所在']] == bn[bid][bhi['名称']]])
    if n != exp: bad.append((bid, bn[bid][bhi['名称']], n, exp, size))
print('count != located:', len(bad), bad[:10])

# For a base record, dump the tail after the officer list to see structure, and look for duplicated n-length arrays
def dump_tail(bid, start=0, end=0x120):
    st = bst[bid]
    print('\n=== base', bid, bn[bid][bhi['名称']], 'start', hex(st))
    for i in range(start, end, 16):
        chunk = raw[st + i:st + i + 16]
        print(f'{st+i:08x} (+{i:04x}): ' + ' '.join(f'{x:02x}' for x in chunk))

dump_tail(0, 0, 0x90)
dump_tail(16, 0, 0x90)

# look for the first base record's other integers equal to n or lists of ids anywhere inside record
bid = 0
st = bst[bid]; en = bst[order[1]]
body = raw[st:en]
n = struct.unpack_from('<I', raw, st + 0x10)[0]
ids = [struct.unpack_from('<H', raw, st + 0x14 + 2*j)[0] for j in range(n)]
print('\nbase0 ids', ids)
# find occurrences of this sequence
for j in range(1, len(ids)):
    seq = b''.join(struct.pack('<H', x) for x in ids[:j])
    if len(seq) < 4: continue
    p = body.find(seq)
    if p >= 0:
        print('prefix of ids len', j, 'at', hex(p))
        break
# count occurrences of ids[0] as u16 in record
pat = struct.pack('<H', ids[0])
print('ids[0] occurrences in base0 record:', [hex(x) for x in range(len(body)) if body.startswith(pat, x)][:20])
