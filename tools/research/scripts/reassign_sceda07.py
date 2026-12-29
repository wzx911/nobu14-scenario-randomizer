# -*- coding: utf-8 -*-
"""sceda07.N14 批量重排：大名武将身份/所在城池不动；其余身份=一般的武将随机配属，
每位大名配齐 15 名同城（大名居城）武将；剩余改为浪人（军团=无、仕官年=1617、所在保留）。
非居城的 202 座城的城主字段清空。
只改：一般非大名武将的 军团/所在/身分/仕官年，以及非居城的城主。
"""
import sys, os, struct, random, csv, json, time, hashlib, importlib.util

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
sys.path.insert(0, r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu')
import lwc  # LZ compressor
spec = importlib.util.spec_from_file_location('lwc_simple', os.path.join(ROOT, 'nobu14_analysis', 'lwc.py'))
lwc_simple = importlib.util.module_from_spec(spec); spec.loader.exec_module(lwc_simple)

SRC = r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14'
OUTDIR = os.path.join(ROOT, 'output')
os.makedirs(OUTDIR, exist_ok=True)
OUT = os.path.join(OUTDIR, 'sceda07_reassigned.N14')
SEED = 20261229
PER_DAIMYO = 15
NEW_YEAR = 1617

# ---------- load original ----------
src = open(SRC, 'rb').read()
idx = src.find(b'LWC\x1a')
assert idx == 0x4CE, hex(idx)
outlen, srclen = struct.unpack_from('<II', src, idx + 4)
dic = src[idx + 12:idx + 268]
raw = bytearray(lwc_simple.lwc_decode(src[idx:]))
assert len(raw) == outlen
orig_raw = bytes(raw)

# ---------- officers export ----------
ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
oh = ol[0].split('\t')
orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}
assert len(orows) == 2086

# ---------- find officer record starts / k ----------
cands = [o for o in range(0, len(raw) - 0x40)
         if raw[o + 0x16:o + 0x1b] == b'dummy' and raw[o + 0x29:o + 0x2e] == b'dummy']
blocks = []
cur = [cands[0]]
for s in cands[1:]:
    if s - cur[-1] > 500:
        blocks.append(cur); cur = [s]
    else:
        cur.append(s)
blocks.append(cur)
recs = {}
for blk, (lo, hi) in zip(blocks[2:], [(0, 1910), (1930, 1960), (2100, 2180), (2300, 2366)]):
    for s, sq in zip(blk, range(lo, hi)):
        r = byseq[sq]
        target = bytes(int(r[18 + c]) for c in range(4))
        found = None
        for off in (0x92, 0x94, 0x96, 0x98):
            if raw[s + off:s + off + 4] == target:
                found = off; break
        assert found is not None, sq
        recs[sq] = (s, (found - 0x92) // 2)
assert len(recs) == 2086

def u16(sq, off):
    s, k = recs[sq]
    return struct.unpack_from('<H', raw, s + off + 2 * k)[0]

def set_u16(sq, off, v):
    s, k = recs[sq]
    struct.pack_into('<H', raw, s + off + 2 * k, v)

def u8(sq, off):
    s, k = recs[sq]
    return raw[s + off + 2 * k]

def set_u8(sq, off, v):
    s, k = recs[sq]
    raw[s + off + 2 * k] = v

# ---------- bases export & base record starts ----------
bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
bh = bl[0].split('\t')
brows = [l.split('\t') for l in bl[1:] if l.strip()]
assert len(brows) == 278
base_by_id = {int(r[0]): r for r in brows}
name2seq = {}
for r in orows:
    name2seq.setdefault(r[1], []).append(int(r[0]))

base_starts = {}
amb = []
for r in brows:
    bid = int(r[0]); pop = int(r[8]); loy = int(r[18])
    pat = struct.pack('<II', pop, loy)
    hits = []; p = 0
    while True:
        q = raw.find(pat, p)
        if q < 0: break
        hits.append(q); p = q + 1
    if len(hits) == 1:
        base_starts[bid] = hits[0] - 0x60
    else:
        amb.append((bid, hits))
for bid, hits in amb:
    cseq = name2seq[base_by_id[bid][4]][0]
    good = [q for q in hits if struct.unpack_from('<H', raw, q - 0x60 + 0x40)[0] == cseq]
    assert len(good) == 1, (bid, hits)
    base_starts[bid] = good[0] - 0x60
assert len(base_starts) == 278
# sanity: base id at +0x40? no; castellan at +0x40, owner force at +0x3e
for bid, st in base_starts.items():
    assert struct.unpack_from('<H', raw, st + 0x40)[0] == name2seq[base_by_id[bid][4]][0], bid

# ---------- identify daimyo ----------
# daimyo: officer whose name == clan (军团) and status == 一般
daimyos = {}
for sq in recs:
    r = byseq[sq]
    if r[6] == '一般' and r[4] and r[1] == r[4]:
        force = u16(sq, 0x76)
        base = u16(sq, 0x7e)
        daimyos[sq] = (force, base)
assert len(daimyos) == 76, len(daimyos)
assert len({v[0] for v in daimyos.values()}) == 76
assert len({v[1] for v in daimyos.values()}) == 76
seat_by_daimyo = {sq: base for sq, (force, base) in daimyos.items()}
seat_base_ids = set(seat_by_daimyo.values())
# verify seat base castellan == daimyo, owner force == daimyo force
for sq, (force, base) in daimyos.items():
    st = base_starts[base]
    assert struct.unpack_from('<H', raw, st + 0x40)[0] == sq
    assert struct.unpack_from('<H', raw, st + 0x3e)[0] == force
    assert u16(sq, 0x7e) == base

# ---------- pool ----------
pool = [sq for sq in recs if byseq[sq][6] == '一般' and sq not in daimyos]
assert len(pool) == 1630, len(pool)
need = len(daimyos) * PER_DAIMYO
assert need <= len(pool)
print('daimyo', len(daimyos), 'pool', len(pool), 'need', need, 'ronin', len(pool) - need)

# ---------- random assignment ----------
rng = random.Random(SEED)
pool_shuffled = pool[:]
rng.shuffle(pool_shuffled)
daimyo_list = list(daimyos.keys())
rng.shuffle(daimyo_list)
assignments = {}
p = 0
for d in daimyo_list:
    force, base = daimyos[d]
    for sq in pool_shuffled[p:p + PER_DAIMYO]:
        assignments[sq] = (d, force, base)
    p += PER_DAIMYO
assert len(assignments) == need
assert len(set(assignments)) == need
assigned_set = set(assignments)
remaining = [sq for sq in pool if sq not in assigned_set]
assert len(remaining) == len(pool) - need == 490

# ---------- record old values for report ----------
old = {}
for sq in pool:
    old[sq] = dict(force=u16(sq, 0x76), base=u16(sq, 0x7e), status=u8(sq, 0x96), year=u16(sq, 0xBF))
old_bases = {bid: struct.unpack_from('<H', raw, st + 0x40)[0] for bid, st in base_starts.items()}

# ---------- apply officer changes ----------
for sq, (d, force, base) in assignments.items():
    set_u16(sq, 0x76, force)
    set_u16(sq, 0x7e, base)
    # status stays 7, year stays original 1615 (only remaining get 1617)
for sq in remaining:
    set_u16(sq, 0x76, 0xFFFF)
    set_u8(sq, 0x96, 3)
    set_u16(sq, 0xBF, NEW_YEAR)
    # base (0x7e) stays; month/day stays 1/1
# ---------- clear non-seat castellans ----------
cleared = []
for bid, st in base_starts.items():
    if bid not in seat_base_ids:
        struct.pack_into('<H', raw, st + 0x40, 0xFFFF)
        cleared.append(bid)
assert len(cleared) == 278 - 76 == 202

# ---------- verify in-memory before compress ----------
# 1) daimyo untouched
for sq, (force, base) in daimyos.items():
    s, k = recs[sq]
    assert u16(sq, 0x76) == force and u16(sq, 0x7e) == base
    assert u8(sq, 0x96) == 7
    assert orig_raw[s + 0xBF + 2*k:s + 0xBF + 2*k + 2] == raw[s + 0xBF + 2*k:s + 0xBF + 2*k + 2]
# 2) each daimyo has exactly 15 same-force same-base non-daimyo officers
for d in daimyos:
    force, base = daimyos[d]
    got = [sq for sq in recs if sq != d and u8(sq, 0x96) == 7
           and u16(sq, 0x76) == force and u16(sq, 0x7e) == base and sq in pool]
    assert len(got) == PER_DAIMYO, (d, len(got))
# 3) remaining ronin
for sq in remaining:
    assert u16(sq, 0x76) == 0xFFFF and u8(sq, 0x96) == 3 and u16(sq, 0xBF) == NEW_YEAR
    assert u16(sq, 0x7e) == old[sq]['base']
# 4) untouched officers
for sq in recs:
    r = byseq[sq]
    if r[6] != '一般' or sq in daimyos:
        for off, v in ((0x76, old.get(sq, {}).get('force')),):
            pass
# compare copy of original for untouched
for sq in recs:
    r = byseq[sq]
    if r[6] != '一般' or sq in daimyos:
        s, k = recs[sq]
        sh = 2 * k
        assert raw[s + 0x76 + sh:s + 0x78 + sh] == orig_raw[s + 0x76 + sh:s + 0x78 + sh]
        assert raw[s + 0x7e + sh:s + 0x80 + sh] == orig_raw[s + 0x7e + sh:s + 0x80 + sh]
        assert raw[s + 0x96 + sh] == orig_raw[s + 0x96 + sh]
        assert raw[s + 0xBF + sh:s + 0xC1 + sh] == orig_raw[s + 0xBF + sh:s + 0xC1 + sh]
# 5) non-seat castellan cleared, seat unchanged
for bid, st in base_starts.items():
    v = struct.unpack_from('<H', raw, st + 0x40)[0]
    if bid in seat_base_ids:
        assert v == old_bases[bid]
    else:
        assert v == 0xFFFF

# ---------- compress and write ----------
t = time.time()
stream = lwc.compress(bytes(raw), dic)
out = src[:idx + 4] + struct.pack('<II', outlen, len(stream)) + dic + stream
assert len(out) == idx + 0x10C + len(stream)
assert lwc_simple.lwc_decode(out[idx:]) == bytes(raw)
open(OUT, 'wb').write(out)
print('wrote', OUT, 'size', len(out), 'compress_time', round(time.time() - t, 1))
print('sha256', hashlib.sha256(out).hexdigest())

# ---------- report CSV ----------
with open(os.path.join(OUTDIR, 'officer_assignments.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['序号', '名称', '原军团', '原所在', '原身分', '原仕官年', '新军团', '新所在', '新身分', '新仕官年', '类别', '配属大名'])
    for sq in sorted(recs):
        r = byseq[sq]
        if sq in daimyos:
            cat = '大名(未动)'
            new_force = old.get(sq, {}).get('force', u16(sq, 0x76))
            new_base = old.get(sq, {}).get('base', u16(sq, 0x7e))
            new_status = u8(sq, 0x96)
            new_year = u16(sq, 0xBF)
            lord = r[1]
        elif sq in assignments:
            cat = '配属15人'
            d, force, base = assignments[sq]
            new_force = u16(sq, 0x76); new_base = u16(sq, 0x7e)
            new_status = u8(sq, 0x96); new_year = u16(sq, 0xBF)
            lord = byseq[d][1]
        elif sq in remaining:
            cat = '转为浪人'
            new_force = u16(sq, 0x76); new_base = u16(sq, 0x7e)
            new_status = u8(sq, 0x96); new_year = u16(sq, 0xBF)
            lord = ''
        else:
            cat = '未动'
            new_force = u16(sq, 0x76); new_base = u16(sq, 0x7e)
            new_status = u8(sq, 0x96); new_year = u16(sq, 0xBF)
            lord = ''
        of = old.get(sq, {}).get('force', new_force)
        ob = old.get(sq, {}).get('base', new_base)
        os_ = old.get(sq, {}).get('status', new_status)
        oy = old.get(sq, {}).get('year', new_year)
        w.writerow([sq, r[1], of, ob, os_, oy, new_force, new_base, new_status, new_year, cat, lord])

# ---------- summary ----------
with open(os.path.join(OUTDIR, 'summary.txt'), 'w', encoding='utf-8') as f:
    f.write('sceda07.N14 批量重排说明\n')
    f.write('源文件: %s\n' % SRC)
    f.write('输出: %s\n' % OUT)
    f.write('源SHA256: %s\n' % hashlib.sha256(src).hexdigest())
    f.write('输出SHA256: %s\n' % hashlib.sha256(out).hexdigest())
    f.write('随机种子: %d\n' % SEED)
    f.write('剧本: 群雄集結，开始年 1615\n')
    f.write('规则: 大名76人不动；其余一般武将1630人随机分配，76×15=1140人配到各大大名居城；剩余490人改浪人(军团=无、仕官年=%d、所在保留)。\n' % NEW_YEAR)
    f.write('非居城202座城的城主字段清空(0xFFFF)；居城76座的城主仍为大名本人。\n')
    f.write('所有其他身份(浪人/公主/-)的武将未动。\n')
    f.write('配属武将保留原仕官年1615；仅转为浪人的490人改为1617-01-01。\n')
    f.write('\n配属名单:\n')
    for d in daimyo_list:
        force, base = daimyos[d]
        names = [byseq[sq][1] for sq in sorted(assignments) if assignments[sq][0] == d]
        f.write('%s (%s, base %d): %s\n' % (byseq[d][1], byseq[d][4], base, '、'.join(names)))
print('reports written')
