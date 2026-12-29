import pefile, sys, os, re, json
p=sys.argv[1]
pe=pefile.PE(p)
print('--- exports ---')
ed=getattr(pe,'DIRECTORY_ENTRY_EXPORT',None)
if ed:
    for e in ed.symbols: print(e.name,hex(e.address))
print('--- resources ---')
res=getattr(pe,'DIRECTORY_ENTRY_RESOURCE',None)
if res:
    for t in res.entries:
        print('type', t.id, t.name, len(t.directory.entries))
        for n in t.directory.entries[:16]:
            langs=n.directory.entries
            sz=langs[0].data.struct.Size if langs else 0
            print('  ', n.id, n.name, sz)
print('--- version ---')
for fi in getattr(pe,'FileInfo',[]):
    for k,v in fi:
        print(k, v)
