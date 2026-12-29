# -*- coding: utf-8 -*-
"""无界面验证 editor 的按钮逻辑：生成 → 备份 → 写入游戏目录。"""
import os, sys
ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
sys.path.insert(0, os.path.join(ROOT, 'output'))
import editor

logs = []
info = editor.make_scenario(lambda m: (logs.append(m), print(m)))
print('--- result ---')
print('seed', info['seed'], 'sizes', info['sizes'])
for p in (editor.STOCK, editor.MOD_SCEN):
    print(p, os.path.getsize(p), os.path.exists(p))
print('backup dir files:', os.listdir(editor.BACKUP_DIR) if os.path.isdir(editor.BACKUP_DIR) else None)
