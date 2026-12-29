# -*- coding: utf-8 -*-
"""Nobu14 群雄集結(sceda07) 一键重排 —— 方案 C（2026-12-29 用户决定）

规则：
- 大名 76 人：身份/居城/军团完全不动。
- 非大名 一般(1630) + 浪人(103) + 公主(19) = 1752 人，随机平均分给 76 位大名：
  4 家 24 人、72 家 23 人。
- 一般 / 浪人 -> 身分=一般(7)、军团=新大名势力、所在=新大名的居城、仕官年=1615。
- 公主 -> 只改 军团（归属），身分保持 6、所在保持为空（与原版公主一致）。
- 非居城的 202 座城，城主字段清空。
- 据点记录：重写驻城一般武将主名单、清空城内浪人名单；arr0/arr2/arr3 原样保留。

数据来源：本机现成的编辑器导出（officers07.txt / bases07.txt）+ 原始剧本 raw。
只是为了这一台机器快速出第一版，不做普适化。
"""
import os, struct, random, collections, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ORIG_SCEN = r'C:\Users\Administrator\Desktop\Nobu14Editor1.02Build0810（中文PK）\sceda07.N14'
OFFICERS_TXT = os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt')
BASES_TXT = os.path.join(ROOT, 'work', 'bases07.txt')

LWC_SIMPLE = os.path.join(ROOT, 'nobu14_analysis', 'lwc.py')
LWC_COMP = r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu\lwc.py'

BASE_SEC_START = 0x143C0D
BASE_SEC_END = 0x2B7281
TAIL_AFTER_POP = 4611
NEW_YEAR = 1615

ST_RONIN, ST_PRINCESS, ST_GENERAL, ST_NONE = 3, 6, 7, 8


def _load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


lwc_simple = _load_mod(LWC_SIMPLE, 'lwc_simple')
lwc_comp = _load_mod(LWC_COMP, 'lwc_comp')


def read_original():
    """返回 (原始文件bytes, raw bytes, officer行, base行)"""
    src = open(ORIG_SCEN, 'rb').read()
    idx = src.find(b'LWC\x1a')
    assert idx == 0x4CE, hex(idx)
    raw = bytearray(lwc_simple.lwc_decode(src[idx:]))
    ol = open(OFFICERS_TXT, encoding='utf-8').read().splitlines()
    oh = ol[0].split('\t')
    orows = [l.split('\t') for l in ol[1:] if l.strip()]
    bl = open(BASES_TXT, encoding='utf-8').read().splitlines()
    bh = bl[0].split('\t')
    brows = [l.split('\t') for l in bl[1:] if l.strip()]
    return src, raw, (oh, orows), (bh, brows)


def find_officer_records(raw, byseq):
    """定位 2086 条武将记录 (start, k)，按游戏序号编号：
    四段记录的序号区间分别是 0-1909、1930-1959、2100-2179、2300-2365。
    k = 与下一条记录的间距推导（0xCC+2k），块内最后一条再用身分字节合法值兜底。
    """
    cands = [o for o in range(len(raw) - 0x40)
             if raw[o + 0x16:o + 0x1b] == b'dummy' and raw[o + 0x29:o + 0x2e] == b'dummy']
    blocks = []
    cur = [cands[0]]
    for s in cands[1:]:
        if s - cur[-1] > 500:
            blocks.append(cur); cur = [s]
        else:
            cur.append(s)
    blocks.append(cur)
    assert [len(b) for b in blocks[:6]] == [31, 51, 1910, 30, 80, 66]
    groups = blocks[2:6]
    ranges = [(0, 1910), (1930, 1960), (2100, 2180), (2300, 2366)]
    recs = {}
    for g, (lo, hi) in zip(groups, ranges):
        starts = g
        kmap = {}
        for i in range(len(starts) - 1):
            gap = starts[i + 1] - starts[i]
            if 0xCC <= gap <= 0xCC + 6 and (gap - 0xCC) % 2 == 0:
                kmap[starts[i]] = (gap - 0xCC) // 2
        for s in starts:
            if s not in kmap:
                for k in range(4):
                    if raw[s + 0x96 + 2 * k] in (3, 6, 7, 8):
                        kmap[s] = k
                        break
            assert s in kmap, hex(s)
        for seq, s in zip(range(lo, hi), starts):
            recs[seq] = (s, kmap[s])
    assert len(recs) == 2086 and set(recs) == set(byseq), (len(recs), len(byseq))
    return recs


def parse_bases(raw):
    """解析据点段 324 槽位。"""
    slots = []
    pos = BASE_SEC_START
    while pos < BASE_SEC_END:
        R = pos
        assert raw[R:R + 16] == b'\x00' * 16, hex(R)
        n = struct.unpack_from('<I', raw, R + 0x10)[0]
        ids = [struct.unpack_from('<H', raw, R + 0x14 + 2 * i)[0] for i in range(n)]
        q = R + 0x14 + 2 * n
        lists = []
        for _ in range(4):
            c = struct.unpack_from('<I', raw, q)[0]
            lists.append([struct.unpack_from('<H', raw, q + 4 + 2 * j)[0] for j in range(c)])
            q += 4 + 2 * c
        F = q
        bid = struct.unpack_from('<H', raw, F)[0]
        force = struct.unpack_from('<H', raw, F + 2)[0]
        cast = struct.unpack_from('<H', raw, F + 4)[0]
        P = F + 0x24
        end = P + TAIL_AFTER_POP
        slots.append(dict(R=R, F=F, P=P, end=end, bid=bid, force=force, cast=cast,
                          n=n, ids=ids, lists=lists))
        pos = end
    assert pos == BASE_SEC_END and len(slots) == 324
    return slots


def _enc_list(ids):
    return struct.pack('<I', len(ids)) + b''.join(struct.pack('<H', int(i)) for i in ids)


def generate(seed=None):
    """生成方案C剧本，返回 (file_bytes, info dict)。seed None 则随机。"""
    if seed is None:
        seed = random.SystemRandom().randrange(1, 10 ** 9)
    rng = random.Random(seed)

    src, raw, (oh, orows), (bh, brows) = read_original()
    hi = {n: j for j, n in enumerate(oh) if n}
    bhi = {n: j for j, n in enumerate(bh) if n}
    byseq = {int(r[0]): r for r in orows}

    recs = find_officer_records(raw, byseq)
    slots = parse_bases(raw)
    used = {s['bid']: s for s in slots if s['cast'] != 0xFFFF}
    assert len(used) == 278, len(used)

    def u16(sq, off):
        s, k = recs[sq]
        return struct.unpack_from('<H', raw, s + off + 2 * k)[0]

    def set_u16(sq, off, v):
        s, k = recs[sq]
        struct.pack_into('<H', raw, s + off + 2 * k, int(v))

    def u8(sq, off):
        s, k = recs[sq]
        return raw[s + off + 2 * k]

    def set_u8(sq, off, v):
        s, k = recs[sq]
        raw[s + off + 2 * k] = int(v) & 0xFF

    # 大名：导出版 身分=一般、军团非空、名称==军团
    daimyos = {}
    for r in orows:
        sq = int(r[0])
        if r[hi['身分']] == '一般' and r[hi['军团']] and r[hi['名称']] == r[hi['军团']]:
            daimyos[sq] = (u16(sq, 0x76), u16(sq, 0x7E))
    assert len(daimyos) == 76, len(daimyos)
    assert len({v[0] for v in daimyos.values()}) == 76
    assert len({v[1] for v in daimyos.values()}) == 76
    seat_bids = {v[1] for v in daimyos.values()}
    for sq, (force, base) in daimyos.items():
        assert used[base]['cast'] == sq, (sq, base, used[base]['cast'])
        assert used[base]['force'] == force, (sq, base, force, used[base]['force'])
        assert u16(sq, 0x7E) == base and u16(sq, 0x76) == force

    # 可分配池
    pool = []
    for r in orows:
        sq = int(r[0])
        if sq in daimyos:
            continue
        if r[hi['身分']] in ('一般', '浪人', '公主'):
            pool.append(sq)
    assert len(pool) == 1752, len(pool)

    # 每个大名的目标人数：4 家 24，72 家 23
    daimyo_list = list(daimyos.keys())
    rng.shuffle(daimyo_list)
    sizes = [24] * 4 + [23] * 72
    assert len(sizes) == 76 and sum(sizes) == 1752
    rng.shuffle(sizes)
    shuffled = pool[:]
    rng.shuffle(shuffled)

    assign = {}
    p = 0
    for d, sz in zip(daimyo_list, sizes):
        force, base = daimyos[d]
        for sq in shuffled[p:p + sz]:
            assign[sq] = (d, force, base)
        p += sz
    assert p == len(pool) == len(assign)

    # 应用武将改动
    for sq, (d, force, base) in assign.items():
        old_status = byseq[sq][hi['身分']]
        if old_status == '公主':
            set_u16(sq, 0x76, force)          # 仅归属，身分/所在/仕官年不动
        else:
            set_u16(sq, 0x76, force)
            set_u16(sq, 0x7E, base)
            set_u8(sq, 0x96, ST_GENERAL)
            set_u16(sq, 0xBF, NEW_YEAR)

    # 非居城城主清空
    for bid, s in used.items():
        if bid not in seat_bids:
            struct.pack_into('<H', raw, s['F'] + 4, 0xFFFF)

    # 重建据点段：主名单（身分=7 且 所在=bid）、浪人名单清空；其他子名单原样
    new_sec = bytearray()
    # 预先按 base 归组主名单
    main_by_bid = collections.defaultdict(list)
    for sq, (s, k) in recs.items():
        if raw[s + 0x96 + 2 * k] == ST_GENERAL:
            b = struct.unpack_from('<H', raw, s + 0x7E + 2 * k)[0]
            main_by_bid[b].append(sq)
    for s in slots:
        bid = s['bid']
        main = sorted(main_by_bid.get(bid, [])) if bid in used else []
        tail = bytes(raw[s['F']:s['end']])
        new_sec += bytes(raw[s['R']:s['R'] + 0x10])
        new_sec += _enc_list(main)
        new_sec += _enc_list(s['lists'][0])
        new_sec += _enc_list([])
        new_sec += _enc_list(s['lists'][2])
        new_sec += _enc_list(s['lists'][3])
        new_sec += tail
    raw[BASE_SEC_START:BASE_SEC_END] = new_sec

    # 压缩写文件
    outlen, srclen = struct.unpack_from('<II', src, 0x4CE + 4)
    dic = src[0x4CE + 12:0x4CE + 268]
    stream = lwc_comp.compress(bytes(raw), dic)
    out = src[:0x4CE + 4] + struct.pack('<II', outlen, len(stream)) + dic + stream
    assert len(out) == 0x4CE + 0x10C + len(stream)
    assert lwc_simple.lwc_decode(out[0x4CE:]) == bytes(raw)

    # 统计
    per_daimyo = collections.Counter()
    for sq, (d, force, base) in assign.items():
        per_daimyo[d] += 1
    assert sorted(per_daimyo.values()) == [23] * 72 + [24] * 4
    info = dict(seed=seed, daimyos=daimyos, assign=assign,
                per_daimyo=per_daimyo, sizes=sorted(collections.Counter(sizes).items()),
                out_bytes_len=len(out))
    return out, info


if __name__ == '__main__':
    import hashlib
    out, info = generate(20261229)
    path = os.path.join(HERE, 'sceda07_v3_preview.N14')
    open(path, 'wb').write(out)
    print('seed', info['seed'], 'size', len(out), 'sha256', hashlib.sha256(out).hexdigest())
    print('sizes', info['sizes'])
