# -*- coding: utf-8 -*-
import os, sys, struct, importlib.util, json, collections
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
sys.path.insert(0, os.path.join(ROOT, 'output'))
import scenario_gen_core as core
spec = importlib.util.spec_from_file_location('lwc_simple', os.path.join(ROOT, 'nobu14_analysis', 'lwc.py'))
L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)

src = open(os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'sceda07.orig.N14'), 'rb').read()
raw = L.lwc_decode(src[src.find(b'LWC\x1a'):])
slots = core.parse_bases(raw)
print('slots', len(slots))
print('cast==0 slots:', sum(1 for s in slots if s['cast'] == 0))
print('cast==0xFFFF slots:', sum(1 for s in slots if s['cast'] == 0xFFFF))
print('used by _is_used:', sum(1 for s in slots if core._is_used_slot(s)))
# detail of empty ones
empty = [s for s in slots if not core._is_used_slot(s)]
print('empty sample:', [(s['bid'], s['n'], s['force'], s['cast'], [len(x) for x in s['lists']]) for s in empty[:5]])
# run generate
raw2, info = core.generate(raw, seed=20261229)
print('seed', info['seed'], 'sizes', info['sizes'], 'pool', info['pool'], 'used bases', info['used_bases'])
print('per_lord min/max', info['per_daimyo_min'], info['per_daimyo_max'])
# validate: each used base main list = 23/24 + daimyo
new_slots = core.parse_bases(raw2)
by_bid = {s['bid']: s for s in new_slots}
vals = collections.Counter()
for bid, s in by_bid.items():
    if core._is_used_slot(s):
        # count only for original used
        pass
print('new used bases', sum(1 for s in new_slots if core._is_used_slot(s)))
# check sizes of seat bases
seat_bids = info['seat_bids']
sizes = collections.Counter(len(by_bid[b]['ids']) for b in seat_bids)
print('seat base main list size (incl daimyo):', sizes)
print('non-seat non-empty main lists:', sum(1 for s in new_slots if s['bid'] not in seat_bids and len(s['ids']) > 0))
print('arr1 total after:', sum(len(s['lists'][1]) for s in new_slots))
print('arr3 total after:', sum(len(s['lists'][3]) for s in new_slots))
# total main list
print('main total:', sum(len(s['ids']) for s in new_slots))
