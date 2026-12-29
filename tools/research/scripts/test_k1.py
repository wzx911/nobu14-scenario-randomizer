import sys, struct, importlib.util
sys.path.insert(0, r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu')
import lwc
spec = importlib.util.spec_from_file_location('lwc_simple', r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\lwc.py')
lwc_simple = importlib.util.module_from_spec(spec); spec.loader.exec_module(lwc_simple)
src = open(r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14', 'rb').read()
idx = src.find(b'LWC\x1a'); outlen, srclen = struct.unpack_from('<II', src, idx+4); dic = src[idx+12:idx+268]
raw = bytearray(lwc_simple.lwc_decode(src[idx:]))
# seq 123 start 0x2d1b3 k=1 (shift 2): set year at BF+2
s = 0x2d1b3
print('stats', list(raw[s+0x92+2:s+0x96+2]), 'year', struct.unpack_from('<H', raw, s+0xBF+2)[0], 'status', raw[s+0x96+2], 'force', struct.unpack_from('<H', raw, s+0x76+2)[0], 'base', struct.unpack_from('<H', raw, s+0x7e+2)[0])
struct.pack_into('<H', raw, s+0xBF+2, 1617)
raw[s+0x96+2] = 3
struct.pack_into('<H', raw, s+0x76+2, 0xFFFF)
stream = lwc.compress(bytes(raw), dic)
out = src[:idx+4] + struct.pack('<II', outlen, len(stream)) + dic + stream
open(r'work\sceda07_test_k1.N14', 'wb').write(out)
print('ok')
