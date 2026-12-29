import struct, collections

raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
lines = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
rows = [l.split('\t') for l in lines[1:] if l.strip()]
byseq = {int(r[0]): r for r in rows}

cands = [o for o in range(0, len(raw)-0x40) if raw[o+0x16:o+0x1b] == b'dummy' and raw[o+0x29:o+0x2e] == b'dummy']
blocks = []; cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500: blocks.append(cur); cur = [s]
    else: cur.append(s)
blocks.append(cur)
recs = {}
for blk, (lo, hi) in zip(blocks[2:], [(0,1910),(1930,1960),(2100,2180),(2300,2366)]):
    for s, sq in zip(blk, range(lo, hi)):
        r = byseq[sq]; target = bytes(int(r[18+c]) for c in range(4))
        found = next(off for off in (0x92,0x94,0x96,0x98) if raw[s+off:s+off+4] == target)
        recs[sq] = (s, (found-0x92)//2)

def u16(sq, off):
    s, k = recs[sq]; return struct.unpack_from('<H', raw, s + off + 2*k)[0]
def u8(sq, off):
    s, k = recs[sq]; return raw[s + off + 2*k]

# status / kind distribution
print('status x 0x7a:', collections.Counter((byseq[sq][6], u8(sq, 0x7a)) for sq in recs))
print('status x 0x7e==0:', collections.Counter((byseq[sq][6], u16(sq, 0x7e) == 0) for sq in recs))
print('status x 0x76==ffff:', collections.Counter((byseq[sq][6], u16(sq, 0x76) == 0xffff) for sq in recs))
print('status x 0xbf:', collections.Counter((byseq[sq][6], u16(sq, 0xbf)) for sq in recs).most_common(12))
print('0x9a growth vs status?', collections.Counter((byseq[sq][6], u8(sq, 0x9a)) for sq in recs).most_common(5))
print('0x7c values:', collections.Counter(u16(sq, 0x7c) for sq in recs).most_common(5))

# clan names in export
clans = sorted({r[4] for r in rows if r[4]})
print('clans', len(clans))
# find lord: officer whose 名称 == 军团 and 军团 nonempty
lords = []
for sq in recs:
    r = byseq[sq]
    if r[4] and r[1] == r[4]:
        lords.append(sq)
print('name==clan officers', len(lords))
for sq in lords[:20]:
    r = byseq[sq]
    print('lord?', sq, r[1], 'status', r[6], 'loc', repr(r[5]), 'force', u16(sq, 0x76), 'kind', u8(sq, 0x7a), 'base', u16(sq, 0x7e))
# Are there multiple per clan?
ll = collections.Counter(byseq[sq][4] for sq in lords)
print('multi name==clan', [(k, v) for k, v in ll.items() if v > 1])
lords2 = []
for c in clans:
    cand = [sq for sq in recs if byseq[sq][4] == c and byseq[sq][1] == c]
    if len(cand) != 1:
        print('clan', c, 'candidates', [(sq, byseq[sq][1], byseq[sq][6]) for sq in cand])
    else:
        lords2.append(cand[0])
print('lords resolved', len(lords2))
# lord status / loc / kind / castle uniqueness
print('lord status', collections.Counter(byseq[sq][6] for sq in lords2))
print('lord kind', collections.Counter(u8(sq, 0x7a) for sq in lords2))
print('lord loc empty', sum(1 for sq in lords2 if not byseq[sq][5]))
print('lord castle dup', [k for k, v in collections.Counter(byseq[sq][5] for sq in lords2).items() if v > 1])
print('lord force id distinct', len({u16(sq, 0x76) for sq in lords2}))
# For each force (nonempty clan names), who is the lord? 
print('sum 15*forces', 15*len(clans))
print('nonlord 一般', sum(1 for sq in recs if byseq[sq][6] == '一般') - len(lords2))
# force index vs clan name: check officer's 军团 name maps to force index
fi = {c: u16(sq, 0x76) for sq, c in zip(recs, (byseq[sqA][4] for sqA in recs))}
# verify for all officers: 军团 name -> force id constant
cmap = collections.defaultdict(set)
for sq in recs:
    r = byseq[sq]
    cmap[r[4]].add(u16(sq, 0x76))
print('clan->force ids multiple?', {k: v for k, v in cmap.items() if len(v) > 1})
print('force ids used by clans', sorted(next(iter(v)) for k, v in cmap.items() if k))
# export clan names readable: save lord list
with open(r'work\sceda07_lords.txt', 'w', encoding='utf-8') as f:
    f.write('seq\tname\tclan\tforce\tloc\tstatus\tkind\tbase\n')
    for sq in sorted(lords2):
        r = byseq[sq]
        f.write(f'{sq}\t{r[1]}\t{r[4]}\t{u16(sq,0x76)}\t{r[5]}\t{r[6]}\t{u8(sq,0x7a)}\t{u16(sq,0x7e)}\n')
print('saved lords')
