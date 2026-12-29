import sys, struct, importlib.util
sys.path.insert(0, r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu')
import lwc
spec = importlib.util.spec_from_file_location('lwc_simple', r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis\lwc.py')
lwc_simple = importlib.util.module_from_spec(spec); spec.loader.exec_module(lwc_simple)
src = open(r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14', 'rb').read()
idx = src.find(b'LWC\x1a'); outlen, srclen = struct.unpack_from('<II', src, idx+4); dic = src[idx+12:idx+268]
raw = bytearray(lwc_simple.lwc_decode(src[idx:]))
# officer seq 1 start 0x27079 k=0: move to force 1 / base 1 (南部晴政/三户城), status stays 7
s1 = 0x27079
struct.pack_into('<H', raw, s1 + 0x76, 1)
struct.pack_into('<H', raw, s1 + 0x7e, 1)
# officer seq 2 start 0x27145? compute via gaps. Use known: seq 0 start 0x26fad, seq1 0x27079, seq2 = 0x27079+0xcc=0x27145
s2 = 0x27145
struct.pack_into('<H', raw, s2 + 0x76, 0xFFFF)
raw[s2 + 0x96] = 3
struct.pack_into('<H', raw, s2 + 0xBF, 1617)
raw[s2 + 0xC1] = 1; raw[s2 + 0xC2] = 1
# keep base 0
stream = lwc.compress(bytes(raw), dic)
out = src[:idx+4] + struct.pack('<II', outlen, len(stream)) + dic + stream
open(r'work\sceda07_test_assign.N14', 'wb').write(out)
print('ok', len(out))
