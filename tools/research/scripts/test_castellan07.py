import sys, struct, time
sys.path.insert(0, r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu')
import lwc, importlib.util
spec = importlib.util.spec_from_file_location('lwc_simple', r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\lwc.py')
lwc_simple = importlib.util.module_from_spec(spec); spec.loader.exec_module(lwc_simple)
src = open(r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14', 'rb').read()
idx = src.find(b'LWC\x1a'); outlen, srclen = struct.unpack_from('<II', src, idx+4); dic = src[idx+12:idx+268]
raw = bytearray(lwc_simple.lwc_decode(src[idx:]))
print('base16 castellan before', struct.unpack_from('<H', raw, 0x156273 - 0x60 + 0x40))  # start 0x156213? check: base16 start=0x156213? Earlier starts: base16 X=0x156273? wait X=pop; base16 start=X-0x60=0x156213.
# find base 16 start properly: earlier base_x for base16 pop at 0x156273? print
for st in range(0x156000, 0x156400):
    if struct.unpack_from('<II', raw, st)[0] == 15405:
        pass
# recompute starts from bases07 for base 16 using pop 26229
pat = struct.pack('<II', 26229, 50)
q = raw.find(pat); print('base16 pop at', hex(q), 'start', hex(q-0x60))
st16 = q - 0x60
print('cast16 before', struct.unpack_from('<H', raw, st16 + 0x40)[0])
struct.pack_into('<H', raw, st16 + 0x40, 0xFFFF)
# ronin 41 seq start 0x29059, set year 1617 at +0xBF
struct.pack_into('<H', raw, 0x29059 + 0xBF, 1617)
stream = lwc.compress(bytes(raw), dic)
out = src[:idx+4] + struct.pack('<II', outlen, len(stream)) + dic + stream
open(r'work\sceda07_test_castellan.N14','wb').write(out)
print('written', len(out))
