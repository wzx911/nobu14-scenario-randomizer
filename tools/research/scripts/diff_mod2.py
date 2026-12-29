import os, struct
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
mod = open(os.path.join(ROOT, 'work', 'modzip_modzip.raw'), 'rb').read()
orig = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.raw.bin'), 'rb').read()
ours = None
import importlib.util
spec = importlib.util.spec_from_file_location('m', os.path.join(ROOT, 'nobu14_analysis', 'lwc.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
b = open(os.path.join(ROOT, 'output', 'sceda07_reassigned.N14'), 'rb').read()
ours = m.lwc_decode(b[b.find(b'LWC\x1a'):])
print('lens mod orig ours', len(mod), len(orig), len(ours))
for name, ref in (('orig', orig), ('ours', ours)):
    n = min(len(mod), len(ref))
    d = [i for i in range(n) if mod[i] != ref[i]]
    print('mod vs', name, 'diffs', len(d), 'first', hex(d[0]) if d else None)
# find first differing index with orig and insertion point
i = 0
while i < min(len(mod), len(orig)) and mod[i] == orig[i]: i += 1
j = 0
while j < min(len(mod), len(orig)) - i and mod[len(mod)-1-j] == orig[len(orig)-1-j]: j += 1
print('prefix', hex(i), 'suffix', hex(j))
print('mod seg', mod[max(0,i-32):i+48].hex(' '))
print('orig seg', orig[max(0,i-32):i+48].hex(' '))
print('mod insert', mod[i:len(mod)-j].hex(' '))
# check if mod after insertion equals orig tail, and does it include our changes?
print('mod around oda seq 338 expected orig offset 0x2d1b3 + insertion?')
# diffs vs ours with alignment after insert
for shift_extra in (4,):
    k = i + shift_extra
    # compare mod[k:] with orig[i:]
    print('after insert equal to orig tail:', mod[k:] == orig[i:])
    print('mod equals ours shifted?', mod[k:] == ours[i:])
