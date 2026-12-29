import json, struct, collections
raw19 = open(r'nobu14_analysis\sceda19.raw.bin', 'rb').read()
offs = json.load(open(r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu\officers_index.json', encoding='utf-8'))
lines = open(r'nobu14_analysis\officers_clip.txt', encoding='utf-8').read().splitlines()
hdr = lines[0].split('\t'); rows = [l.split('\t') for l in lines[1:] if l.strip()]
byseq = {int(r[0]): r for r in rows}
diff = 0; both_ffff = 0; tot = 0
v74 = collections.Counter(); v76 = collections.Counter()
for o in offs:
    r = byseq.get(o['seq'])
    if not r: continue
    s = o['start']; k = o['k']
    a = struct.unpack_from('<H', raw19, s + 0x74 + 2*k)[0]
    b = struct.unpack_from('<H', raw19, s + 0x76 + 2*k)[0]
    v74[a] += 1; v76[b] += 1
    tot += 1
    if a != b: diff += 1
    if a == 0xffff and b == 0xffff: both_ffff += 1
print('sceda19 tot', tot, '74!=76', diff, 'both ffff', both_ffff, '74 ffff', v74[0xffff], '76 ffff', v76[0xffff])
print('74 top', v74.most_common(5), '76 top', v76.most_common(5))
# check sceda07 all records
raw7 = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
ol = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq7 = {int(r[0]): r for r in orows}
cands = [o for o in range(0, len(raw7)-0x40) if raw7[o+0x16:o+0x1b] == b'dummy' and raw7[o+0x29:o+0x2e] == b'dummy']
blocks = []; cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500: blocks.append(cur); cur = [s]
    else: cur.append(s)
blocks.append(cur)
d7 = 0; tot7 = 0
for blk, (lo, hi) in zip(blocks[2:], [(0,1910),(1930,1960),(2100,2180),(2300,2366)]):
    for s, sq in zip(blk, range(lo, hi)):
        r = byseq7[sq]; target = bytes(int(r[18+c]) for c in range(4))
        found = next(off for off in (0x92,0x94,0x96,0x98) if raw7[s+off:s+off+4] == target)
        k = (found-0x92)//2
        a = struct.unpack_from('<H', raw7, s + 0x74 + 2*k)[0]
        b = struct.unpack_from('<H', raw7, s + 0x76 + 2*k)[0]
        tot7 += 1
        if a != b: d7 += 1
print('sceda07 tot', tot7, '74!=76', d7)
