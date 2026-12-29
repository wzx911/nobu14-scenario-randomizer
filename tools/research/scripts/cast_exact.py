import struct, collections
raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
ol = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}
name2seq = {r[1]: int(r[0]) for r in orows}
bl = open(r'work\bases07.txt', encoding='utf-8').read().splitlines()
brows = [l.split('\t') for l in bl[1:] if l.strip()]
seats = [r for r in brows if r[4] == r[3]]
non_seats = [r for r in brows if r[4] != r[3]]
print('seats', len(seats), 'non-seats', len(non_seats))
daimyo_names = {r[4] for r in brows if r[4] == r[3]}
print('non-seat castellans that are daimyo names:', [(r[0], r[1], r[3], r[4]) for r in non_seats if r[4] in daimyo_names][:20], 'count', sum(1 for r in non_seats if r[4] in daimyo_names))
print('non-seat castellans status not 一般:', [(r[0], r[1], r[4], byseq[name2seq[r[4]]][6]) for r in non_seats if byseq[name2seq[r[4]]][6] != '一般'])
print('seat castellans != daimyo?', [(r[0], r[1], r[3], r[4]) for r in seats if r[4] != r[3]])
# unique castellan count
print('unique castellan names', len({r[4] for r in brows}), 'total bases', len(brows))
# officers that are castellan and daimyo (name==own clan), and whether base clan==own
for r in brows:
    off = byseq[name2seq[r[4]]]
    if off[1] == off[4]:
        if r[3] != off[4]:
            print('daimyo castellan of foreign base', r[0], r[1], 'base clan', r[3], 'cast', r[4], 'own clan', off[4])
# are all non-seat castellan different from base clan?
print('non-seat cast==clan?', [(r[0], r[1], r[3], r[4]) for r in non_seats if r[4] == r[3]][:5], 'count', sum(1 for r in non_seats if r[4] == r[3]))
