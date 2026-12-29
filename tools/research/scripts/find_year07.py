import struct
b = open(r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14', 'rb').read()
# print header 0x1dc-0x4ce all words with nonzero ASCII interpretation
for o in range(0x1dc, 0x4ce, 2):
    w = struct.unpack_from('<H', b, o)[0]
    if 1530 <= w <= 1620:
        print('outer year-like at', hex(o), w)
for o in range(0x1dc, 0x4ce, 4):
    v = struct.unpack_from('<I', b, o)[0]
    if 1530 <= v <= 1620 or (v > 1000000 and v < 100000000):
        print('outer dword', hex(o), v)
raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
for o in range(0, 0x4000, 2):
    w = struct.unpack_from('<H', raw, o)[0]
    if 1530 <= w <= 1620:
        print('raw year-like at', hex(o), w)
