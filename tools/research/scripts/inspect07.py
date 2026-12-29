import collections, os, struct, sys
for p in [r'nobu14_analysis\sceda07\officers07.txt']:
    lines = open(p, encoding='utf-8').read().splitlines()
    hdr = lines[0].split('\t')
    print(len(hdr), hdr)
    rows = [l.split('\t') for l in lines[1:]]
    print('rows', len(rows), 'cols', collections.Counter(len(r) for r in rows))
    for c, name in enumerate(hdr):
        if name in ('身分', '军团'):
            print(name, collections.Counter(r[c] for r in rows).most_common(20))
    print('身分 x 军团=无', collections.Counter((r[6], r[4] == '无') for r in rows))
    gen = [r for r in rows if r[6] == '一般']
    print('一般 count', len(gen))
    # exclude where clan has no lord? print all clans counts
    byclan = collections.Counter(r[4] for r in gen)
    print('clans with 一般', len(byclan), 'min', min(byclan.values()), 'max', max(byclan.values()))
    print('demand 15 each', 15 * len(byclan), 'shortfall', 15 * len(byclan) - len(gen))
    print('smallest', byclan.most_common()[-15:])
    print('biggest', byclan.most_common(10))
    print('仕官年', collections.Counter(r[28] for r in rows).most_common(8))
raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
print('raw len', len(raw))
b = open(r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14', 'rb').read()
print('orig len', len(b))
idx = b.find(b'LWC\x1a')
print('lwc idx', hex(idx), 'outlen/srclen', struct.unpack_from('<II', b, idx + 4))
print('desc', b[0x1c:0x1c0].decode('big5', 'replace'))
print('title', b[0x1c5:0x1cd].decode('big5', 'replace'))
print('meta 0x1dc-0x220', b[0x1dc:0x230].hex(' '))
