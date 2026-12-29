import sys, struct, importlib.util, os, collections, json
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
sys.path.insert(0, r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu')
spec = importlib.util.spec_from_file_location('lwc_simple', os.path.join(ROOT, 'nobu14_analysis', 'lwc.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def raw_of(p):
    b = open(p, 'rb').read(); idx = b.find(b'LWC\x1a'); return m.lwc_decode(b[idx:])
a = raw_of(r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14')
b = raw_of(os.path.join(ROOT, 'output', 'sceda07_reassigned.N14'))
diff = [i for i in range(len(a)) if a[i] != b[i]]
print('raw len', len(a), len(b), 'diff bytes', len(diff))
# classify diff positions using known recs and base starts
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}
cands = [o for o in range(0, len(a) - 0x40) if a[o+0x16:o+0x1b] == b'dummy' and a[o+0x29:o+0x2e] == b'dummy']
blocks = []; cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500: blocks.append(cur); cur = [s]
    else: cur.append(s)
blocks.append(cur)
recs = {}
for blk, (lo, hi) in zip(blocks[2:], [(0,1910),(1930,1960),(2100,2180),(2300,2366)]):
    for s, sq in zip(blk, range(lo, hi)):
        r = byseq[sq]; target = bytes(int(r[18+c]) for c in range(4))
        found = next(off for off in (0x92,0x94,0x96,0x98) if a[s+off:s+off+4] == target)
        recs[sq] = (s, (found-0x92)//2)
# build allowed byte set
allowed = set()
for sq, (s, k) in recs.items():
    sh = 2*k
    if byseq[sq][6] == '一般':
        for off, w in ((0x76, 2), (0x7e, 2), (0x96, 1), (0xBF, 2)):
            for t in range(w):
                allowed.add(s + off + sh + t)
# base allowed 0x40 bytes
bl = open(r'work\bases07.txt', encoding='utf-8').read().splitlines()
brows = [l.split('\t') for l in bl[1:] if l.strip()]
name2seq = {}
for r in orows: name2seq.setdefault(r[1], []).append(int(r[0]))
starts = {}
for r in brows:
    bid = int(r[0]); pat = struct.pack('<II', int(r[8]), int(r[18]))
    hits = []; p = 0
    while True:
        q = a.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    if len(hits) > 1:
        c = name2seq[r[4]][0]; hits = [q for q in hits if struct.unpack_from('<H', a, q-0x60+0x40)[0] == c]
    starts[bid] = hits[0] - 0x60
seat = {int(r[0]) for r in brows if r[4] == r[3]}
for bid, st in starts.items():
    if bid not in seat:
        for t in range(2):
            allowed.add(st + 0x40 + t)
out = [i for i in diff if i not in allowed]
print('diff outside allowed', len(out), [hex(x) for x in out[:20]])
# classify counts
cat = collections.Counter()
for i in diff:
    # find if in base
    hit = None
    for sq, (s, k) in recs.items():
        sh = 2*k
        for off, w, nm in ((0x76,2,'force'),(0x7e,2,'base'),(0x96,1,'status'),(0xBF,2,'year')):
            if s+off+sh <= i < s+off+sh+w:
                hit = ('officer', nm); break
        if hit: break
    if not hit:
        for bid, st in starts.items():
            if st+0x40 <= i < st+0x42:
                hit = ('base', 'castellan'); break
    cat[hit] += 1
print(cat)
