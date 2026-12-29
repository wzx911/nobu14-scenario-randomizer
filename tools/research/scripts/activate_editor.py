# -*- coding: utf-8 -*-
import subprocess, time, ctypes
from PIL import ImageGrab

ps = subprocess.run(['powershell', '-NoProfile', '-Command',
                     "Get-Process python -ErrorAction SilentlyContinue | Sort-Object StartTime -Descending | "
                     "Select-Object -First 3 | ForEach-Object { \"$($_.Id)|$($_.MainWindowHandle)|$($_.MainWindowTitle)\" }"],
                    capture_output=True, text=True, encoding='utf-8', errors='replace')
print('ps out:', ps.stdout)
lines = [l for l in ps.stdout.splitlines() if '|' in l]
u = ctypes.WinDLL('user32', use_last_error=True)
u.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
u.SetForegroundWindow.argtypes = [ctypes.c_void_p]
for line in lines:
    parts = line.split('|', 2)
    pid, hwnd, title = parts[0], int(parts[1] or 0), parts[2] if len(parts) > 2 else ''
    if '重排器' in title and hwnd:
        u.ShowWindow(hwnd, 5)
        u.SetForegroundWindow(hwnd)
        time.sleep(0.8)
        print('activated', pid, hwnd, title)
        break
im = ImageGrab.grab()
im.save(r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace\work\editor_gui.png')
print('saved', im.size)
