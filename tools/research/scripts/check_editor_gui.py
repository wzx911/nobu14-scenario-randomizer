# -*- coding: utf-8 -*-
"""找到 editor 的 tkinter 窗口，截图并尝试点击按钮（仅用于验证第一版能用）。"""
import subprocess, time, ctypes, ctypes.wintypes as wt, os, sys
from PIL import ImageGrab

u = ctypes.WinDLL('user32', use_last_error=True)
Proc = ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)

# 找命令行含 editor.py 的 python 进程
out = subprocess.run(['wmic', 'process', 'get', 'ProcessId,CommandLine', '/format:csv'],
                     capture_output=True, text=True, errors='replace').stdout
pids = []
for line in out.splitlines():
    if 'editor.py' in line:
        parts = line.rsplit(',', 1)
        try:
            pids.append(int(parts[1]))
        except Exception:
            pass
print('pids', pids)

def windows_of(pid):
    res = []
    def cb(h, l):
        x = wt.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(x))
        if x.value == pid:
            b = ctypes.create_unicode_buffer(512); u.GetWindowTextW(h, b, 512)
            c = ctypes.create_unicode_buffer(256); u.GetClassNameW(h, c, 256)
            r = wt.RECT(); u.GetWindowRect(h, ctypes.byref(r))
            res.append((h, b.value, c.value, bool(u.IsWindowVisible(h)), r.left, r.top, r.right - r.left, r.bottom - r.top))
        return True
    u.EnumWindows(Proc(cb), 0)
    return res

for pid in pids:
    ws = [w for w in windows_of(pid) if w[3]]
    print('pid', pid, 'windows', ws)
    for w in ws:
        if w[2].startswith('TK') or 'tk' in w[2].lower() or True:
            # bring to front
            u.SetForegroundWindow(w[0])
            time.sleep(0.3)
            break

im = ImageGrab.grab(); im.save(r'work\editor_gui.png'); print('screenshot saved', im.size)
