raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
x0 = 0x143c0d
print('around x0:')
for i in range(x0 - 0x40, x0 + 0x120, 16):
    chunk = raw[i:i+16]
    print(f'{i:07x}  ' + ' '.join(f'{b:02x}' for b in chunk) + '  ' + ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk))
# locate pop of base 1: 15405
import struct
p = raw.find(struct.pack('<I', 15405))
print('base1 pop at', hex(p))
x1 = 0x143c0d
print('base0 start guess', hex(p - 0x60))
# find 0x143c0d-0x60 relative values
print('pop base0 at +0x60 from x0:', hex(x0+0x60))
# check base 1 structure at p - 0x60
b1 = p - 0x60
for i in range(b1 - 0x40, b1 + 0x120, 16):
    chunk = raw[i:i+16]
    print(f'{i:07x}  ' + ' '.join(f'{x:02x}' for x in chunk) + '  ' + ''.join(chr(x) if 32 <= x < 127 else '.' for x in chunk))
