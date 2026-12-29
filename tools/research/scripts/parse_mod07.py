import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'work', 'modzip_modzip.raw'), 'rb').read()
print('len', len(raw))
# Find officer blocks: dummy signatures, cluster
cands = [o for o in range(0, len(raw) - 0x40) if raw[o+0x16:o+0x1b] == b'dummy' and raw[o+0x29:o+0x2e] == b'dummy']
print('cands', len(cands))
blocks = []; cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500: blocks.append(cur); cur = [s]
    else: cur.append(s)
blocks.append(cur)
for i, blk in enumerate(blocks):
    s = blk[0]
    print('block', i, hex(blk[0]), hex(blk[-1]), 'n', len(blk), 'firstname', raw[s:s+11].split(b'\0')[0].decode('big5','replace'), 'gaps', collections.Counter(blk[j+1]-blk[j] for j in range(len(blk)-1)).most_common(3))
