# -*- coding: utf-8 -*-
"""测试 editor 的生成逻辑（不启动 GUI，不写游戏文件）。"""
import os, sys
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
sys.path.insert(0, os.path.join(ROOT, 'output'))
import scenario_gen as sg
out, info = sg.generate(12345)
print('ok', len(out), info['sizes'], info['seed'])
print('per daimyo min/max', min(info['per_daimyo'].values()), max(info['per_daimyo'].values()))
print('sum assigned', sum(info['per_daimyo'].values()))
