import sys, struct, time, hashlib
sys.path.insert(0, r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu')
import lwc
src = open(r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14', 'rb').read()
idx = src.find(b'LWC\x1a')
assert idx == 0x4CE
outlen, srclen = struct.unpack_from('<II', src, idx + 4)
dic = src[idx + 12: idx + 268]
# simple decoder from nobu14_analysis/lwc.py (BitReader based) - load by path with different module name
import importlib.util
spec = importlib.util.spec_from_file_location('lwc_simple', r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\lwc.py')
lwc_simple = importlib.util.module_from_spec(spec); spec.loader.exec_module(lwc_simple)
raw = bytearray(lwc_simple.lwc_decode(src[idx:]))
print('raw len', len(raw), 'sha', hashlib.sha256(raw).hexdigest()[:16])
t = time.time()
stream = lwc.compress(bytes(raw), dic)
print('compressed stream', len(stream), 'time', time.time() - t)
out = src[:idx+4] + struct.pack('<II', outlen, len(stream)) + dic + stream
print('out len', len(out), 'expected header', idx + 0x10C + len(stream))
dec = lwc_simple.lwc_decode(out[idx:])
print('roundtrip', bytes(dec) == bytes(raw))
open(r'work\sceda07_roundtrip_lz.N14', 'wb').write(out)
