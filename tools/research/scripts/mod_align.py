import os, struct, importlib.util
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
spec = importlib.util.spec_from_file_location('m', os.path.join(ROOT, 'nobu14_analysis', 'lwc.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
b = open(os.path.join(ROOT, 'output', 'sceda07_reassigned.N14'), 'rb').read()
ours = m.lwc_decode(b[b.find(b'LWC\x1a'):])
mod = open(os.path.join(ROOT, 'work', 'modzip_modzip.raw'), 'rb').read()
orig = open(os.path.join(ROOT, 'work', 'modzip_basezip.raw'), 'rb').read()
print('lens ours/mod/orig', len(ours), len(mod), len(orig))
# first diff positions
def firstdiff(a, b):
    n = min(len(a), len(b))
    for i in range(n):
        if a[i] != b[i]:
            return i
    return n
print('first diff mod vs ours', hex(firstdiff(mod, ours)))
print('first diff mod vs orig', hex(firstdiff(mod, orig)))
print('first diff orig vs ours', hex(firstdiff(orig, ours)))
# check if mod is orig with 4 bytes inserted near start
i = firstdiff(mod, orig)
print('mod[i-16:i+32]', mod[max(0,i-16):i+32].hex(' '))
print('orig[i-16:i+32]', orig[max(0,i-16):i+32].hex(' '))
# try find insertion: find longest prefix of orig in mod then align
# scan for where mod[i:] matches orig[i-4:]
for delta in range(-8, 9):
    ok = 0
    for k in range(100000, min(len(orig), len(mod)) - 100):
        if mod[k+delta] == orig[k]:
            ok += 1
    print('delta', delta, 'match in sample', ok)
