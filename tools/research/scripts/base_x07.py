import struct, json

raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
bl = open(r'work\bases07.txt', encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); br = [l.split('\t') for l in bl[1:] if l.strip()]
base_rows = {int(r[0]): r for r in br}

# test uniform stride 0x1263 from 0x143c0d and +0x50 numeric block
start0 = 0x143c6d - 0x60  # pop for base0 is at 0x143c6d => block X=pop-14=0x143c5f-2? X=0x143c5d; record start X-0x50=0x143c0d
X0 = 0x143c5d
for stride in (0x1263, 0x124F, 0x1250):
    ok = 0
    for bid in range(20):
        x = X0 + bid * stride
        if x + 22 > len(raw): break
        v = struct.unpack_from('<7H', raw, x)
        pop, loy = struct.unpack_from('<II', raw, x + 14)
        r = base_rows.get(bid)
        if not r: continue
        exp = (int(r[9]), int(r[10]), int(r[11]), int(r[12]), int(r[13]), int(r[14]), int(r[15]), int(r[8]), int(r[18]))
        got = (v[0], v[1], v[2], v[3], v[4], v[5], v[6], pop, loy)
        if exp == got: ok += 1
        else: print('stride', hex(stride), 'bid', bid, 'exp', exp, 'got', got)
    print('stride', hex(stride), 'ok', ok)
# per-base variable offset: old bases_index x seems plausible maybe for sceda19 only.
# Let's locate each base's pop by searching unique (pop, loyalty) pair or pop.
base_x = {}
for bid, r in base_rows.items():
    pop = int(r[8]); loy = int(r[18])
    pat = struct.pack('<II', pop, loy)
    hits = []
    p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    base_x[bid] = hits
print('bases unique hit count', sum(1 for v in base_x.values() if len(v) == 1), 'total', len(base_x))
for bid in [0,1,2,3,4,5,6,10,16,32,156,323]:
    print(bid, base_rows.get(bid, [''])[1], [hex(x) for x in base_x.get(bid, [])])
# differences between consecutive Xs
xs = {}
for bid, hits in base_x.items():
    if len(hits) == 1:
        xs[bid] = hits[0] - 14  # X
prev = None
seq_ids = sorted(base_rows)
for bid in seq_ids[:20]:
    if bid in xs:
        print(bid, hex(xs[bid]), 'diff from prev', hex(xs[bid] - prev) if prev else '')
        prev = xs[bid]
