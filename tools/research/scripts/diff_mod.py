import os, importlib.util, struct, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
def dec(p):
    b = open(p, 'rb').read()
    # find LWC anywhere
    i = b.find(b'LWC\x1a')
    if i < 0: return None
    spec = importlib.util.spec_from_file_location('m', os.path.join(ROOT, 'nobu14_analysis', 'lwc.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.lwc_decode(b[i:])
orig = dec(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.orig.N14'))
ours = dec(os.path.join(ROOT, 'output', 'sceda07_reassigned.N14'))
mod = dec(os.path.join(ROOT, 'work', 'modzip_modzip.raw'))
base = dec(os.path.join(ROOT, 'work', 'modzip_basezip.raw'))
print('lens', len(orig), len(ours), len(mod) if mod else None, len(base) if base else None)
if mod:
    # find first diff and overall diff stats vs orig/ours
    for name, ref in (('orig', orig), ('ours', ours)):
        n = min(len(mod), len(ref))
        diffs = [i for i in range(n) if mod[i] != ref[i]]
        print('mod vs', name, 'diff count', len(diffs), 'first', hex(diffs[0]) if diffs else None, 'last', hex(diffs[-1]) if diffs else None)
        # location of date header? Try to detect if mod is shifted by 4 bytes
        print('  mod first40', mod[:40].hex(' '))
        print('  ref first40', ref[:40].hex(' '))
    # check if mod = orig with 4-byte insertion at somewhere
    # find longest common prefix/suffix with orig
    i = 0
    while i < min(len(mod), len(orig)) and mod[i] == orig[i]: i += 1
    j = 0
    while j < min(len(mod), len(orig)) - i and mod[len(mod)-1-j] == orig[len(orig)-1-j]: j += 1
    print('common prefix', hex(i), 'common suffix', hex(j), 'extra', len(mod)-len(orig))
    print('mod around prefix', mod[max(0,i-16):i+32].hex(' '))
    print('orig around prefix', orig[max(0,i-16):i+32].hex(' '))
