import struct, collections
raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
# search sequences for base 0 and 1 numbers
vals = [13654, 489, 346, 300, 690, 504, 576, 3000]
for off in range(0, len(raw)-60, 2):
    if struct.unpack_from('<I', raw, off)[0] == 13654:
        # check nearby u16s for 489, 346 etc
        print('pop13654 at', hex(off))
for pat_name, pat in [('pop', struct.pack('<I', 13654)), ('pop16', struct.pack('<H', 13654))]:
    p = 0
    hits = []
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    print(pat_name, [hex(x) for x in hits[:20]], 'total', len(hits))
# base 0 values sequence 489,346,300
pat = struct.pack('<HHH', 489, 346, 300)
print('489/346/300 hits', [hex(q) for q in range(len(raw)) if raw.find(pat, q, q+len(pat)) == q][:20])
# 690,504,576
pat2 = struct.pack('<HHH', 690, 504, 576)
p=0; hits=[]
while True:
    q=raw.find(pat2,p)
    if q<0: break
    hits.append(q); p=q+1
print('690/504/576 hits', [hex(x) for x in hits[:20]])
