import zipfile, os
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
z = r'D:\gezixiazai\nobu14\mods\czyj-v21\files\SCENARIO_PK\sceda07.zip'
with zipfile.ZipFile(z) as zf:
    for i in zf.infolist():
        print(i.filename, i.file_size)
        d = zf.read(i.filename)
        open(os.path.join(ROOT, 'work', 'mod_sc07.N14'), 'wb').write(d)
print('written')
