import collections, struct
raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
lines = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
rows = [l.split('\t') for l in lines[1:] if l.strip()]
seqs = [int(r[0]) for r in rows]
print('seq min/max', min(seqs), max(seqs), 'n', len(seqs), 'sorted?', seqs == sorted(seqs))
print('first seqs', seqs[:10], 'last', seqs[-10:])
# dedupe / sequential
d = [b - a for a, b in zip(seqs, seqs[1:])]
print('gaps', collections.Counter(d).most_common(10))
print([(seqs[i], seqs[i+1]) for i in range(len(seqs)-1) if seqs[i+1]-seqs[i] != 1][:20])
# inspect raw at main block first record vs rows
for i in [0,1,2]:
    r=rows[i]; print(i, r[0], r[1], r[4], r[5], r[6], r[28])
# Does anything have 序号 2365
print('max rows', [r[0] for r in rows[-5:]])
