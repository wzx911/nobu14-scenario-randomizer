import struct
b = open(r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14', 'rb').read()
for i in range(0x1c0, 0x4ce, 16):
    chunk = b[i:i+16]
    print(f'{i:04x}  ' + ' '.join(f'{x:02x}' for x in chunk) + '  ' + ''.join(chr(x) if 32 <= x < 127 else '.' for x in chunk))
print('--- plausible u16 year/month in 0x1c0-0x4ce')
for o in range(0x1c0, 0x4ce-1, 2):
    w = struct.unpack_from('<H', b, o)[0]
    if 1500 <= w <= 1700 or (1 <= w <= 12 and o % 4 == 0):
        pass
# Look at specific bytes around 0x480-0x4ce
print('u32 at 0x480..0x4ce:')
for o in range(0x480, 0x4ce, 4):
    print(hex(o), struct.unpack_from('<I', b, o)[0], struct.unpack_from('<H', b, o)[0])
