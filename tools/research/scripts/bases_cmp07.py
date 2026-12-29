import collections, json

def load(p):
    lines = open(p, encoding='utf-8').read().splitlines()
    hdr = lines[0].split('\t')
    rows = [l.split('\t') for l in lines[1:] if l.strip()]
    return hdr, rows

hdr, brows = load(r'work\bases07.txt')
print('bases07 rows', len(brows), 'hdr', hdr)
bases = {}
for r in brows:
    bases[int(r[0])] = {'name': r[1], 'clan': r[3], 'lord': r[4], 'ban': r[5], 'build': r[6], 'soldiers': r[7], 'pop': r[8], 'sho': r[9], 'koku': r[10], 'hei': r[11]}
print('bases', len(bases))
# bases per clan
byclan = collections.defaultdict(list)
for i, b in bases.items():
    if b['clan']: byclan[b['clan']].append(i)
print('clans with bases', len(byclan), 'max base id', max(bases), 'min', min(bases))
print('base id missing within 0..max', [i for i in range(max(bases)+1) if i not in bases])
print('base counts per clan', collections.Counter(len(v) for v in byclan.values()))
# compare lord name & clan name
for i in list(bases)[:5]:
    print(i, bases[i]['name'], 'clan', bases[i]['clan'], 'lord', bases[i]['lord'])

hl, rows = load(r'nobu14_analysis\sceda07\officers07.txt')
byseq = {int(r[0]): r for r in rows}
# map location name -> base id
loc2id = {b['name']: i for i, b in bases.items()}
cands = []
# use known main block starts computed before? Recompute from raw
raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
cands = [o for o in range(0, len(raw)-0x40) if raw[o+0x16:o+0x1b] == b'dummy' and raw[o+0x29:o+0x2e] == b'dummy']
blocks = []; cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500: blocks.append(cur); cur = [s]
    else: cur.append(s)
blocks.append(cur)
import struct
recs = {}
for blk, (lo, hi) in zip(blocks[2:], [(0,1910),(1930,1960),(2100,2180),(2300,2366)]):
    for s, sq in zip(blk, range(lo, hi)):
        r = byseq[sq]; target = bytes(int(r[18+c]) for c in range(4))
        found = next(off for off in (0x92,0x94,0x96,0x98) if raw[s+off:s+off+4] == target)
        recs[sq] = (s, (found-0x92)//2)

bad = []
for sq in recs:
    loc = byseq[sq][5]
    if loc:
        if loc not in loc2id: bad.append((sq, byseq[sq][1], loc))
        else:
            s, k = recs[sq]
            fid = struct.unpack_from('<H', raw, s + 0x7e + 2*k)[0]
            if fid != loc2id[loc]: bad.append((sq, byseq[sq][1], loc, fid, loc2id[loc]))
print('loc mismatch count', len(bad), bad[:6])
# base field matches the base id exactly for 278 locs
# Count bases by owner (clan/lord) and see how many have lords
print('bases with clan empty', sum(1 for b in bases.values() if not b['clan']))
print('clans owning bases', len(byclan), sorted(byclan)[:5])
# For each force, count bases
print('force id = base clan identities? check clan names match officer 军团 names:', set(list(byclan)) - {r[4] for r in rows if r[4]})
# Which clans have no base? 
all_clans = {r[4] for r in rows if r[4]}
print('clans without base', all_clans - set(byclan))
# bases with lords but not a clan?
print('base clan not in clans', set(byclan) - all_clans)
