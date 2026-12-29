import json, struct, collections
raw = open(r'nobu14_analysis\sceda19.raw.bin', 'rb').read()
offs = json.load(open(r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu\officers_index.json', encoding='utf-8'))
lines = open(r'nobu14_analysis\officers_clip.txt', encoding='utf-8').read().splitlines()
hdr = lines[0].split('\t'); rows = [l.split('\t') for l in lines[1:] if l.strip()]
# exporters may include BOM or 2086 rows; match seq
byseq = {int(r[0]): r for r in rows}
print(len(offs), len(rows), 'hdr', hdr.index('仕官年'))
hit = tot = 0
months = collections.Counter()
for o in offs:
    r = byseq.get(o['seq'])
    if not r: continue
    s = o['start']; k = o['k']
    v = struct.unpack_from('<H', raw, s + 0xBF + 2*k)[0]
    exp = int(r[hdr.index('仕官年')])
    tot += 1; hit += (v == exp)
    months[(raw[s+0xC1+2*k], raw[s+0xC2+2*k])] += 1
print('仕官年 hit', hit, '/', tot, 'months', months.most_common(6))
