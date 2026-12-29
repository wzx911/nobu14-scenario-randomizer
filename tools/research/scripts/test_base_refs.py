import sys, struct, importlib.util
sys.path.insert(0, r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu')
import lwc
spec = importlib.util.spec_from_file_location('lwc_simple', r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\lwc.py')
lwc_simple = importlib.util.module_from_spec(spec); spec.loader.exec_module(lwc_simple)
src = open(r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14', 'rb').read()
idx = src.find(b'LWC\x1a'); outlen, srclen = struct.unpack_from('<II', src, idx+4); dic = src[idx+12:idx+268]
raw = bytearray(lwc_simple.lwc_decode(src[idx:]))
st16 = 0x156221
for off in (0x42, 0x44):
    pass
struct.pack_into('<H', raw, st16 + 0x42, 0xFFFF)
struct.pack_into('<H', raw, st16 + 0x44, 0xFFFF)
struct.pack_into('<H', raw, st16 + 0x46, 0xFFFF)
stream = lwc.compress(bytes(raw), dic)
out = src[:idx+4] + struct.pack('<II', outlen, len(stream)) + dic + stream
open(r'work\sceda07_test_base_refs.N14', 'wb').write(out)
print('ok')
