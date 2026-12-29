# -*- coding: utf-8 -*-
import sys, os, struct, collections, importlib.util
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
sys.path.insert(0, r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu')
spec = importlib.util.spec_from_file_location('lwc_simple', os.path.join(ROOT, 'nobu14_analysis', 'lwc.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
src = open(r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14', 'rb').read()
out = open(os.path.join(ROOT, 'output', 'sceda07_reassigned.N14'), 'rb').read()

def raw_of(b):
    idx = b.find(b'LWC\x1a')
    return m.lwc_decode(b[idx:])

def setup(raw):
    ol = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt'), encoding='utf-8').read().splitlines()
    orows = [l.split('\t') for l in ol[1:] if l.strip()]
    byseq = {int(r[0]): r for r in orows}
    cands = [o for o in range(0, len(raw) - 0x40) if raw[o+0x16:o+0x1b] == b'dummy' and raw[o+0x29:o+0x2e] == b'dummy']
    blocks = []; cur = [cands[0]]
    for s in cands[1:]:
        if s - cur[-1] > 500: blocks.append(cur); cur = [s]
        else: cur.append(s)
    blocks.append(cur)
    recs = {}
    for blk, (lo, hi) in zip(blocks[2:], [(0,1910),(1930,1960),(2100,2180),(2300,2366)]):
        for s, sq in zip(blk, range(lo, hi)):
            r = byseq[sq]; target = bytes(int(r[18+c]) for c in range(4))
            found = next(off for off in (0x92,0x94,0x96,0x98) if raw[s+off:s+off+4] == target)
            recs[sq] = (s, (found-0x92)//2)
    return recs, byseq

for tag, b in (('orig', src), ('out', out)):
    raw = raw_of(b)
    recs, byseq = setup(raw)
    print('====', tag)
    # field values for Oda daimyo seq
    oda_seq = next(sq for sq, r in byseq.items() if r[1] == '织田信长')
    s, k = recs[oda_seq]
    def u16(sq, off):
        s, k = recs[sq]; return struct.unpack_from('<H', raw, s + off + 2*k)[0]
    def u8(sq, off):
        s, k = recs[sq]; return raw[s + off + 2*k]
    print('oda seq', oda_seq, 'force', u16(oda_seq, 0x76), 'base', u16(oda_seq, 0x7e), 'status', u8(oda_seq, 0x96), 'blood', u16(oda_seq, 0x82), 'flags', struct.unpack_from('<HH', raw, s+0xBE+2*k))
    # count by various fields
    oda_force = u16(oda_seq, 0x76)
    print('officers with force=Oda:', sum(1 for sq in recs if u16(sq,0x76)==oda_force))
    print('  by status:', collections.Counter(byseq[sq][6] for sq in recs if u16(sq,0x76)==oda_force))
    # Oda bases from bases export (use current base owner force==oda_force) - need base starts; use names from original export
    bl = open(os.path.join(ROOT, 'work', 'bases07.txt'), encoding='utf-8').read().splitlines()
    brows = [l.split('\t') for l in bl[1:] if l.strip()]
    # use out data for base owner? original bases all Oda 6; just names
    oda_bases = {r[1] for r in brows if r[3] == '织田信长'}
    print('oda bases', oda_bases)
    # base ids from location name mapping in orig records: derive from orig? use out recs loc field = 0x7e and find base name via base id: we don't have id->name map here; use editor out base export
    # Instead count officers by 0x7e base id where name in oda_bases: map base id via offsets not here; use text in officer export not matching out? skip, use seq -> base name from officers export out
    # read out officers export
    ep = os.path.join(ROOT, 'work', 'officers07_out.txt') if tag == 'out' else os.path.join(ROOT, 'work', 'officers07_recheck.txt')
    el = open(ep, encoding='utf-8').read().splitlines(); eh = el[0].split('\t'); erows = [l.split('\t') for l in el[1:] if l.strip()]
    bysq = {int(r[0]): r for r in erows}
    print('officers at Oda bases:', sum(1 for sq in recs if bysq[sq][eh.index('所在')] in oda_bases),
          collections.Counter(bysq[sq][eh.index('身分')] for sq in recs if bysq[sq][eh.index('所在')] in oda_bases))
    # blood族 count matching oda blood
    oda_blood = u16(oda_seq, 0x82)
    print('officers with blood族=Oda blood:', sum(1 for sq in recs if u16(sq,0x82)==oda_blood))
    # candidates: count all fields equal to Oda force id or Oda base owner
    # field 0x74 etc
    for off in (0x74,0x76,0x78,0x7a,0x7c,0x7e,0x80,0x82):
        c = collections.Counter(u16(sq, off) for sq in recs)
        print('off', hex(off), 'Oda value count', c.get(oda_force), 'oda base?', c.get(u16(oda_seq,0x7e)), 'top', c.most_common(3))
