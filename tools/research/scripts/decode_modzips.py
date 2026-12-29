import zipfile, sys, os, struct, hashlib, importlib.util, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
sys.path.insert(0, r'C:\Users\Administrator\WorkBuddy\2026-12-28-17-40-53\nobu')
spec = importlib.util.spec_from_file_location('lwc_simple', os.path.join(ROOT, 'nobu14_analysis', 'lwc.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def dec(b):
    i = b.find(b'LWC\x1a')
    return m.lwc_decode(b[i:]) if i >= 0 else None

paths = {
 'modzip': r'D:\gezixiazai\nobu14\mods\czyj-v21\files\SCENARIO_PK\sceda07.zip',
 'basezip': r'D:\gezixiazai\nobu14\SCENARIO_PK\sceda07.zip',
 '280zip': r'D:\280Games\XCZYW14CZWLJQB[ZW]\SCENARIO\sceda07.zip',
}
for name, z in paths.items():
    with zipfile.ZipFile(z) as zf:
        for info in zf.infolist():
            d = zf.read(info.filename)
            raw = dec(d)
            print(name, info.filename, len(d), 'raw', len(raw) if raw else None, 'sha', hashlib.sha256(d).hexdigest()[:12], 'rawsha', hashlib.sha256(raw).hexdigest()[:12] if raw else None)
            if raw:
                open(os.path.join(ROOT, 'work', 'modzip_' + name + '.raw'), 'wb').write(raw)
# compare with ours
ours = dec(open(os.path.join(ROOT, 'output', 'sceda07_reassigned.N14'), 'rb').read())
orig = dec(open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.orig.N14'), 'rb').read())
for name in paths:
    p = os.path.join(ROOT, 'work', 'modzip_' + name + '.raw')
    if os.path.exists(p):
        r = open(p, 'rb').read()
        print(name, '== ours?', r == ours, '== orig?', r == orig)
