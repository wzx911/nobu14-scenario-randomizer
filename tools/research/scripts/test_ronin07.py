import sys, struct, importlib.util
sys.path.insert(0, r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu')
import lwc
spec = importlib.util.spec_from_file_location('lwc_simple', r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\lwc.py')
lwc_simple = importlib.util.module_from_spec(spec); spec.loader.exec_module(lwc_simple)
src = open(r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14', 'rb').read()
idx = src.find(b'LWC\x1a'); outlen, srclen = struct.unpack_from('<II', src, idx+4); dic = src[idx+12:idx+268]
raw = bytearray(lwc_simple.lwc_decode(src[idx:]))
# seq 2 start 0x27145, make ronin with no base, year 1617
s2 = 0x27145
struct.pack_into('<H', raw, s2 + 0x76, 0xFFFF)
struct.pack_into('<H', raw, s2 + 0x7e, 0)
raw[s2 + 0x96] = 3
struct.pack_into('<H', raw, s2 + 0xBF, 1617)
# seq 3 start 0x27211? 0x27145+0xcc=0x27211; make ronin keeping base 0 (德山馆)
s3 = 0x27211
struct.pack_into('<H', raw, s3 + 0x76, 0xFFFF)
raw[s3 + 0x96] = 3
struct.pack_into('<H', raw, s3 + 0xBF, 1618)
stream = lwc.compress(bytes(raw), dic)
out = src[:idx+4] + struct.pack('<II', outlen, len(stream)) + dic + stream
open(r'work\sceda07_test_ronin.N14', 'wb').write(out)
print('ok')
