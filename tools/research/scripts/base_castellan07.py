import struct, collections

raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
# base record starts from pop-based x: base X (pop) known for 276 unique; record start = X - 0x60
lines = open(r'work\bases07.txt', encoding='utf-8').read().splitlines()
hdr = lines[0].split('\t'); rows = [l.split('\t') for l in lines[1:] if l.strip()]
officers_lines = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
oh = officers_lines[0].split('\t'); orows = [l.split('\t') for l in officers_lines[1:] if l.strip()]
name2seq = {r[1]: int(r[0]) for r in orows}

# base numeric X by pop+loy
recs = []
for r in rows:
    bid = int(r[0]); pop = int(r[8]); loy = int(r[18])
    pat = struct.pack('<II', pop, loy)
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    recs.append((bid, r, hits))
print('non-unique', [(r[0], [hex(x) for x in h]) for bid, r, h in recs if len(h) != 1][:10])
# build base starts
bstarts = {bid: h[0] - 0x60 for bid, r, h in recs if len(h) == 1}
print('base starts', len(bstarts), 'first', hex(bstarts[0]), 'last', hex(max(bstarts.values())))
# search castellan seq in base 16 record
order = sorted(bstarts)
for bid in [16, 32, 0, 1, 2, 99]:
    r = rows[bid]
    cseq = name2seq[r[4]]
    st = bstarts[bid]
    # next base start
    nxt = bstarts[order[order.index(bid)+1]] if order.index(bid) + 1 < len(order) else len(raw)
    seg = raw[st:nxt]
    pat = struct.pack('<H', cseq)
    hits = []
    q = 0
    while True:
        q = seg.find(pat, q)
        if q < 0: break
        hits.append(q); q += 1
    print('base', bid, r[1], 'len', hex(nxt-st), 'castellan', r[4], 'seq', cseq, 'hits', [hex(x) for x in hits[:20]])
    # also u32
    pat4 = struct.pack('<I', cseq)
    q = 0; hits4 = []
    while True:
        q = seg.find(pat4, q)
        if q < 0: break
        hits4.append(q); q += 1
    print('   u32 hits', [hex(x) for x in hits4[:20]])
