import json, struct, collections
raw = open(r'nobu14_analysis\sceda19.raw.bin', 'rb').read()
offs = json.load(open(r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu\officers_index.json', encoding='utf-8'))
lines = open(r'nobu14_analysis\officers_clip.txt', encoding='utf-8').read().splitlines()
hdr = lines[0].split('\t'); rows = [l.split('\t') for l in lines[1:] if l.strip()]
byseq = {int(r[0]): r for r in rows}
ci = hdr.index('仕官年'); si = hdr.index('身分')
for o in offs[:3]:
    s = o['start']; k = o['k']; r = byseq[o['seq']]
    print(o['seq'], r[1], 'k', k, 'sched hdr:', r[ci], r[si], 'raw@bf', struct.unpack_from('<H', raw, s+0xBF+2*k)[0], 'raw c1,c2', raw[s+0xC1+2*k], raw[s+0xC2+2*k])
# mismatch details
bad = 0
for o in offs:
    r = byseq[o['seq']]; v = struct.unpack_from('<H', raw, o['start'] + 0xBF + 2*o['k'])[0]
    exp = int(r[ci])
    if v != exp and bad < 10:
        print('MISMATCH', o['seq'], r[1], 'exp', exp, 'got', v, 'k', o['k'], 'status', r[si]); bad += 1
# count mismatch statuses
from collections import Counter
c = Counter()
for o in offs:
    r = byseq[o['seq']]; v = struct.unpack_from('<H', raw, o['start'] + 0xBF + 2*o['k'])[0]
    if v != int(r[ci]): c[r[si]] += 1
print('mismatch statuses', c)
