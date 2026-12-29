import pefile, sys, os, re, json
p=sys.argv[1]
pe=pefile.PE(p)
print('Machine',hex(pe.FILE_HEADER.Machine),'TimeDateStamp',pe.FILE_HEADER.TimeDateStamp,'Subsystem',pe.OPTIONAL_HEADER.Subsystem)
print('ImageBase',hex(pe.OPTIONAL_HEADER.ImageBase),'Entry',hex(pe.OPTIONAL_HEADER.AddressOfEntryPoint))
for s in pe.sections:
    print(s.Name.rstrip(b'\0').decode(errors='replace'), hex(s.VirtualAddress), hex(s.Misc_VirtualSize), hex(s.PointerToRawData), hex(s.SizeOfRawData), 'entropy', round(s.get_entropy(),2))
print('--- imports ---')
for e in getattr(pe,'DIRECTORY_ENTRY_IMPORT',[]):
    print(e.dll.decode(errors='replace'))
    print(', '.join((i.name or b'').decode(errors='replace') or f'ord{i.ordinal}' for i in e.imports))
print('--- exports ---')
for e in getattr(pe,'DIRECTORY_ENTRY_EXPORT',[]).symbols:
    print(e.name.decode(errors='replace'), hex(e.address))
print('--- resources ---')
if hasattr(pe,'DIRECTORY_ENTRY_RESOURCE'):
    for t in pe.DIRECTORY_ENTRY_RESOURCE.entries:
        print('type', t.id, t.name, len(t.directory.entries))
        for n in t.directory.entries[:8]:
            print('  ', n.id, n.name, n.directory.entries[0].data.struct.Size if n.directory.entries else 0)
