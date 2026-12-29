# -*- coding: utf-8 -*-
"""完整解析据点段全部324个槽位（含未使用的空槽），检查主名单/浪人名单原始顺序。"""
import os, struct, collections, json
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()

ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}
hi = {n: j for j, n in enumerate(oh) if n}
bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh) if n}
bn = {int(r[0]): r for r in brows}; order = sorted(bn)
name2seq = {}
for r in orows: name2seq.setdefault(r[1], []).append(int(r[0]))

START = 0x143c0d
END = 0x2b7281
slots = []
pos = START
while pos < END:
    R = pos
    assert raw[R:R+16] == b'\x00' * 16, hex(R)
    n = struct.unpack_from('<I', raw, R + 0x10)[0]
    assert n < 200, (hex(R), n)
    ids = [struct.unpack_from('<H', raw, R + 0x14 + 2*i)[0] for i in range(n)]
    p = R + 0x14 + 2*n
    lists = []
    for k in range(4):
        c = struct.unpack_from('<I', raw, p)[0]
        assert c < 300, (hex(R), k, c)
        lists.append([struct.unpack_from('<H', raw, p + 4 + 2*j)[0] for j in range(c)])
        p += 4 + 2*c
    F = p
    bid = struct.unpack_from('<H', raw, F)[0]
    cast = struct.unpack_from('<H', raw, F + 4)[0]
    bld = struct.unpack_from('<H', raw, F + 6)[0]
    # find next R: after P+4611, but P = F+0x24
    P = F + 0x24
    end = P + 4611
    slots.append(dict(R=R, n=n, ids=ids, lists=lists, F=F, bid=bid, cast=cast, bld=bld, P=P, end=end))
    pos = end
print('slots', len(slots), 'end', hex(pos), '== END?', pos == END)
# base ids
print('bids length', len(slots), 'first 5', [s['bid'] for s in slots[:5]], 'last', [s['bid'] for s in slots[-3:]])
print('bid sorted increasing?', [s['bid'] for s in slots] == sorted(s['bid'] for s in slots))
print('missing ids:', [i for i in range(324) if i not in set(s['bid'] for s in slots)])
print('empty slots (n==0 and all lists empty):', sum(1 for s in slots if s['n'] == 0 and all(len(l) == 0 for l in s['lists'])))
print('F+0 == bid check for first 80:', [(s['bid']) for s in slots[:80]])

# order equality checks for original
exact_main = exact_ronin = 0
for s in slots:
    b = s['bid']
    if b not in bn: continue
    nm = bn[b][bhi['名称']]
    exp_main = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == nm)
    exp_ron = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '浪人' and byseq[sq][hi['所在']] == nm)
    if s['ids'] == exp_main: exact_main += 1
    if s['lists'][1] == exp_ron: exact_ronin += 1
print('order-exact main:', exact_main, 'order-exact ronin:', exact_ronin, 'of', len(order))
# check first few actual lists vs sorted
for s in slots[:4]:
    print(s['bid'], 'main', s['ids'][:8], 'sorted?', s['ids'] == sorted(s['ids']), 'arr1', s['lists'][1][:8], 'sorted?', s['lists'][1] == sorted(s['lists'][1]))
# total entries
print('totals main', sum(s['n'] for s in slots), 'arr1', sum(len(s['lists'][1]) for s in slots),
      'arr3', sum(len(s['lists'][3]) for s in slots))
print('section size', END - START)
# save
json.dump([{'R': s['R'], 'bid': s['bid'], 'n': s['n'], 'ids': s['ids'], 'lists': s['lists'],
            'F': s['F'], 'cast': s['cast'], 'bld': s['bld'], 'P': s['P'], 'end': s['end']} for s in slots],
          open(os.path.join(ROOT, 'work', 'base_slots07.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('saved base_slots07.json')
