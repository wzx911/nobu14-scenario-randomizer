import pefile,os
d=r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\nobu14_analysis'
for fn in ['KOEILW.dll','Nobu14EditorPKTC.exe']:
    pe=pefile.PE(os.path.join(d,fn))
    print(fn,'machine',hex(pe.FILE_HEADER.Machine),'imagebase',hex(pe.OPTIONAL_HEADER.ImageBase))
    if hasattr(pe,'DIRECTORY_ENTRY_EXPORT') and pe.DIRECTORY_ENTRY_EXPORT:
        for e in pe.DIRECTORY_ENTRY_EXPORT.symbols:
            print(' export',e.name,e.ordinal,hex(e.address))
