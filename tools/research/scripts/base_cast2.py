import struct, collections

raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
ol = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
orows = [l.split('\t') for l in ol[1:] if l.strip()]
name2seq = {r[1]: int(r[0]) for r in orows}
bl = open(r'work\bases07.txt', encoding='utf-8').read().splitlines()
brows = [l.split('\t') for l in bl[1:] if l.strip()]
base_to_lord = {int(r[0]): name2seq[r[3]] for r in brows}
base_to_cast = {int(r[0]): name2seq[r[4]] for r in brows}
base_to_name = {int(r[0]): r[1] for r in brows}

recs = []
for r in brows:
    bid = int(r[0]); pop = int(r[8]); loy = int(r[18])
    pat = struct.pack('<II', pop, loy)
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    recs.append((bid, hits))
# bases 97 & 153 share same pop/loy; handle manually: base order by start, assigned in sequence
starts = {}
free = [bid for bid, h in recs if len(h) > 1]
uniq = [(bid, h[0]) for bid, h in recs if len(h) == 1]
print('free', free, [(bid, [hex(x) for x in h]) for bid, h in recs if len(h) > 1])
# X = pop offset; base_start = X - 0x60
bst = {bid: x - 0x60 for bid, x in uniq}
# handle ambiguous by ordering: bases sorted by base_start sequence; remaining starts
all_known = sorted(bst.values())
for bid, h in recs:
    if len(h) > 1:
        for q in h:
            if q - 0x60 not in all_known:
                bst[bid] = q - 0x60
print('all starts', len(bst))
# check castellan field at +0x40
bad = []
for bid, st in bst.items():
    got = struct.unpack_from('<H', raw, st + 0x40)[0]
    if got != base_to_cast[bid]:
        bad.append((bid, base_to_name[bid], base_to_cast[bid], got))
print('castellan +0x40 mismatches', len(bad), bad[:10])
# check lord field candidate offsets
for off in range(0x0, 0x50, 2):
    hits = sum(1 for bid, st in bst.items() if struct.unpack_from('<H', raw, st + off)[0] == base_to_lord[bid])
    if hits > 50:
        print('lord offset', hex(off), hits)
for off in range(0x0, 0x50, 2):
    hits = sum(1 for bid, st in bst.items() if struct.unpack_from('<H', raw, st + off)[0] == bid)
    if hits > 50:
        print('baseid offset', hex(off), hits)
# dump base 0 and base 16 first 0x80
for bid in (0, 16, 2):
    st = bst[bid]
    print('=== base', bid, base_to_name[bid])
    for i in range(0, 0x80, 16):
        print(f'{i:04x}  ' + ' '.join(f'{x:02x}' for x in raw[st+i:st+i+16]))
# check bytes at +0x40 relative to record end
for bid in list(bst)[:5]:
    st = bst[bid]
    # next start
    print(bid, 'start', hex(st), 'cast', base_to_cast[bid], 'lord', base_to_lord[bid], 'raw+40', struct.unpack_from('<H', raw, st+0x40)[0])
