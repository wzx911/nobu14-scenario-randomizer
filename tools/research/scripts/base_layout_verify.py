# -*- coding: utf-8 -*-
"""解析 sceda07 raw 的据点记录段：每条 = 16字节头 + u32数量 + u16武将ID数组 + 固定0x1239字节尾。"""
import os, struct, collections, importlib.util, json
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'

def load_raw(p):
    b = open(p, 'rb').read()
    i = b.find(b'LWC\x1a')
    spec = importlib.util.spec_from_file_location('lwc_simple', os.path.join(ROOT, 'nobu14_analysis', 'lwc.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.lwc_decode(b[i:])

orig = load_raw(r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14')
# Save orig raw already exists but recompute to be safe
cur = load_raw(os.path.join(ROOT, 'output', 'sceda07_reassigned.N14'))
print('orig len', len(orig), 'cur len', len(cur))

BASE_START = 0x143c0d
TAIL = 0x1239

def parse_bases(raw, start=BASE_START, count=278):
    out = []
    R = start
    for i in range(count):
        head16 = raw[R:R+16]
        n = struct.unpack_from('<I', raw, R+0x10)[0]
        ids = [struct.unpack_from('<H', raw, R+0x14+2*j)[0] for j in range(n)]
        tail_start = R + 0x14 + 2*n
        tail = raw[tail_start:tail_start+TAIL]
        rec = dict(i=i, R=R, head16=head16, n=n, ids=ids, tail_start=tail_start, tail=tail,
                   nextR=tail_start+TAIL)
        # tail fields
        rec['base_id'] = struct.unpack_from('<H', tail, 0x12)[0]
        rec['owner_force'] = struct.unpack_from('<H', tail, 0x14)[0]
        rec['castellan'] = struct.unpack_from('<H', tail, 0x16)[0]
        rec['building'] = struct.unpack_from('<H', tail, 0x18)[0]
        out.append(rec)
        R = rec['nextR']
    return out, R

ob, oend = parse_bases(orig)
cb, cend = parse_bases(cur)
print('orig end', hex(oend), 'cur end', hex(cend), 'raw len', len(orig), len(cur))
print('base ids seq equal sorted?', [r['base_id'] for r in ob] == sorted(r['base_id'] for r in ob))
print('base ids first 10', [r['base_id'] for r in ob[:10]], 'last', [r['base_id'] for r in ob[-5:]])
print('head16 all zero?', all(not any(r['head16']) for r in ob), 'cur all zero?', all(not any(r['head16']) for r in cb))
print('cur base ids equal orig?', [r['base_id'] for r in ob] == [r['base_id'] for r in cb])
print('orig n sum', sum(r['n'] for r in ob), 'cur n sum', sum(r['n'] for r in cb))
print('orig tail equal cur tail?', all(a['tail'] == b['tail'] for a, b in zip(ob, cb)))
# bytes after end
print('after orig end 64:', orig[oend:oend+64].hex(' '))
print('after cur end 64:', cur[cend:cend+64].hex(' '))
print('orig record sizes distribution', collections.Counter(r['nextR']-r['R'] for r in ob).most_common(5))
print('orig total size', oend-BASE_START, 'cur', cend-BASE_START)
# Check tail offsets consistent via base export: building at +0x18? verify with export
bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}
bn = {int(r[0]): r for r in brows}
print('building matches export:', sum(1 for r in ob if r['building'] == int(bn[r['base_id']][bhi['建筑']])), '/', len(ob))
print('owner force/castellan check sample:', [(r['base_id'], r['owner_force'], r['castellan'], r['building']) for r in ob[:5]])
