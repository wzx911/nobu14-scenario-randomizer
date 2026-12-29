import struct, collections, sys
orig = open(r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14', 'rb').read()
raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
print('orig', len(orig), 'raw', len(raw))
print('raw head 0x00:', raw[:0x80].hex(' '))
# search year 1615, 1582, etc in raw first 0x2000
for y in (1560,1570,1582,1598,1600,1614,1615,1616):
    for fmt in ('<H', '>H', '<I', '>I'):
        pat = struct.pack(fmt, y)
        pos = raw.find(pat, 0, 0x6000)
        if pos >= 0:
            print('year', y, fmt, 'at', hex(pos))
# check LWC offset and raw relationship: decompressed data starts with 0x22?
print('orig 0x4c0-0x520', orig[0x4c0:0x520].hex(' '))
print('raw 0x0-0x40', raw[:0x40].hex(' '))
# officers07 index mapping scan
idx = []
for o in range(0, len(raw) - 0x40):
    if raw[o+0x16:o+0x1b] == b'dummy' and raw[o+0x29:o+0x2e] == b'dummy':
        idx.append(o)
print('dummy officer-like candidates', len(idx), 'first', hex(idx[0]), 'last', hex(idx[-1]))
blocks = []
cur = [idx[0]]
for s in idx[1:]:
    if s - cur[-1] > 500:
        blocks.append(cur); cur = [s]
    else:
        cur.append(s)
blocks.append(cur)
for i, blk in enumerate(blocks):
    s = blk[0]
    print('block', i, hex(blk[0]), hex(blk[-1]), 'n', len(blk), 'firstname', raw[s:s+11].split(b'\0')[0].decode('big5','replace'), 'gaps', collections.Counter(blk[j+1]-blk[j] for j in range(len(blk)-1)).most_common(5))
