import struct, collections, json
raw = open(r'nobu14_analysis\sceda07\sceda07.raw.bin', 'rb').read()
ol = open(r'nobu14_analysis\sceda07\officers07.txt', encoding='utf-8').read().splitlines()
orows = [l.split('\t') for l in ol[1:] if l.strip()]
byseq = {int(r[0]): r for r in orows}
name2seq = {r[1]: int(r[0]) for r in orows}
fl = open(r'work\forces07_re.txt', encoding='utf-8').read().splitlines()
fh = fl[0].split('\t'); frows = [l.split('\t') for l in fl[1:] if l.strip()]
print('force rows', len(frows), 'first', frows[0], 'last', frows[-1])
# map force name to id
force_by_lord = {int(r[0]): r[3] for r in frows}
force_name = {int(r[0]): r[1] for r in frows}
# check daimyo name exists in officer list and clan name in force name
bad = []
for fid, lord in force_by_lord.items():
    if lord not in name2seq: bad.append((fid, lord))
print('lords not found', bad)
# clan names: officer 军团 equals lord name? In export officer 军团 is lord name (daimyo name), not clan name!
# Indeed earlier officer 军团 = '蛎崎季广', base 军团 = '蛎崎季广'. So column is leader name in officer list.
# map each officer's 军团 to force id via forces07 name == lord name
lord2fid = {r[3]: int(r[0]) for r in frows}
# derive from binary: clan field 0x76 -> verify for all
clan2fid = {}
for sq in range(0, 1910):
    pass
