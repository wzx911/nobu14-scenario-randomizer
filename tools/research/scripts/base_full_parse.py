# -*- coding: utf-8 -*-
"""精确解析据点记录（新结构），并检查 arr3 的含义候选"""
import os, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
raw = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t'); orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}; hi = {n: j for j, n in enumerate(oh)}
bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t'); brows = [l.split('\t') for l in bl[1:] if l.strip()]
bhi = {n: j for j, n in enumerate(bh)}
bn = {int(r[0]): r for r in brows}
order = sorted(bn)
name2seq = {}
for r in orows: name2seq.setdefault(r[1], []).append(int(r[0]))
loc2base = {bn[b][bhi['名称']]: b for b in order}

P = {}
for r in brows:
    bid = int(r[0])
    pat = struct.pack('<II', int(r[bhi['人口']]), int(r[bhi['民忠']]))
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    if len(hits) > 1:
        c = name2seq[r[bhi['城主']]][0]
        hits = [q for q in hits if struct.unpack_from('<H', raw, q - 0x24)[0] == bid]
    P[bid] = hits[0]
print('P verify baseid at P-0x24:', sum(1 for b in order if struct.unpack_from('<H', raw, P[b]-0x24)[0] == b), '/', len(order))

def find_main(b):
    exp = sorted(sq for sq in byseq if byseq[sq][hi['身分']] == '一般' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    n = len(exp); expset = set(exp); p0 = P[b]
    for cp in range(p0 - 0x500, p0 - 0x20, 2):
        if cp < 0 or cp + 4 + 2*n > len(raw): continue
        if struct.unpack_from('<I', raw, cp)[0] != n: continue
        ids = [struct.unpack_from('<H', raw, cp + 4 + 2*i)[0] for i in range(n)]
        if set(ids) == expset and len(set(ids)) == n:
            R = cp - 0x10
            return R, cp, ids
    return None, None, None

records = {}
for b in order:
    R, cp, ids = find_main(b)
    n = struct.unpack_from('<I', raw, cp)[0]
    pos = cp + 4 + 2 * n
    lists = []
    for k in range(4):
        c = struct.unpack_from('<I', raw, pos)[0]
        l = [struct.unpack_from('<H', raw, pos + 4 + 2*j)[0] for j in range(c)]
        lists.append(l)
        pos += 4 + 2 * c
    F = pos
    assert F == P[b] - 0x24, (b, hex(F), hex(P[b]-0x24))
    assert not any(raw[R:R+16])
    records[b] = dict(R=R, cp=cp, ids=ids, lists=lists, F=F, P=P[b])

Rlist = sorted((records[b]['R'], b) for b in order)
for i, (R, b) in enumerate(Rlist):
    end = records[b]['P'] + 4611
    records[b]['end'] = end
    if i + 1 < len(Rlist):
        assert end == Rlist[i + 1][0], (b, hex(end), hex(Rlist[i+1][0]))
print('record ends chained OK; last record end =', hex(records[Rlist[-1][1]]['end']), 'raw len', hex(len(raw)))
print('bytes after last record (64):', raw[records[Rlist[-1][1]]['end']:records[Rlist[-1][1]]['end']+64].hex(' '))
print('bytes before first record (32):', raw[Rlist[0][0]-32:Rlist[0][0]].hex(' '))
print('first record R', hex(Rlist[0][0]))

# largest arr3
big = sorted(((len(records[b]['lists'][3]), b) for b in order), reverse=True)[:5]
print('largest arr3:', big)
for cnt, b in big[:2]:
    print('\nbase', b, bn[b][bhi['名称']], 'owner', bn[b][bhi['军团']], 'arr3 n', cnt)
    for i in records[b]['lists'][3]:
        r = byseq[i]
        print('  ', i, r[hi['名称']], r[hi['身分']], '军团', r[hi['军团']], '所在', r[hi['所在']], '生年', r[hi['生年']], '没年', r[hi['没年']], '登场', r[hi['登场年']], '仕官', r[hi['仕官年']], '相性', r[hi['相性']])

# arr3 field checks
all3 = [i for b in order for i in records[b]['lists'][3]]
print('\narr3 total', len(all3), 'unique', len(set(all3)))
print('生年 1400 count', sum(1 for i in all3 if byseq[i][hi['生年']] == '1400'), '没年 1700', sum(1 for i in all3 if byseq[i][hi['没年']] == '1700'))
print('仕官年 dist', collections.Counter(byseq[i][hi['仕官年']] for i in all3).most_common(5))
print('身分', collections.Counter(byseq[i][hi['身分']] for i in all3))
# is arr3 id's 所在 == its own force's seat base (daimyo base)?
force_to_seat = {}
# daimyo: force by 军团 name == officer name and base castellan; map force name -> seat base id
for sq, r in byseq.items():
    if r[hi['身分']] == '一般' and r[hi['军团']] and r[hi['名称']] == r[hi['军团']]:
        # daimyo
        pass
# simpler: force clan name -> daimyo officer seq by matching name
clan_daimyo = {}
for sq, r in byseq.items():
    if r[hi['军团']] and r[hi['名称']] == r[hi['军团']]:
        clan_daimyo[r[hi['军团']]] = sq
seat_base = {}
for b in order:
    o = bn[b][bhi['军团']]
    if o in clan_daimyo and bn[b][bhi['城主']] == bn[b][bhi['军团']]:
        seat_base[o] = b
print('clans with seat:', len(seat_base), 'of', len(clan_daimyo))
own_seat = 0; tot = 0
for b in order:
    for i in records[b]['lists'][3]:
        r = byseq[i]; clan = r[hi['军团']]
        if clan in seat_base:
            lb = loc2base.get(r[hi['所在']])
            tot += 1
            if lb == seat_base[clan]: own_seat += 1
print('arr3 officers located at own clan seat:', own_seat, '/', tot)
# arr3 vs clan base? and vs 血族 etc.
# print arr3 grouped by base owner clan count
print('base owners with arr3:', collections.Counter(bn[b][bhi['军团']] for b in order if records[b]['lists'][3]).most_common(10))
print('arr3 officer clans:', collections.Counter(byseq[i][hi['军团']] for i in all3).most_common(10)) 
# check any arr3 list has length and see whether arr2 always empty
print('arr2 total', sum(len(records[b]['lists'][2]) for b in order), 'arr0 total', sum(len(records[b]['lists'][0]) for b in order))
# check arr1 equals ronin located at base exactly
bad1 = 0
for b in order:
    exp = set(sq for sq in byseq if byseq[sq][hi['身分']] == '浪人' and byseq[sq][hi['所在']] == bn[b][bhi['名称']])
    if set(records[b]['lists'][1]) != exp: bad1 += 1
print('arr1 == ronin located at base mismatches:', bad1)
