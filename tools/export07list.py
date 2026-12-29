import os, subprocess, time, ctypes, ctypes.wintypes as wt, sys
base = os.path.dirname(os.path.abspath(__file__))
src_editor = os.path.join(base, '..', 'nobu14_analysis', 'sceda07', 'editor')
exe = os.path.join(src_editor, 'Nobu14EditorPKTC.exe')
scen = sys.argv[1]
menu = int(sys.argv[2])
outfile = sys.argv[3]
u = ctypes.WinDLL('user32', use_last_error=True)
Proc = ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)

def run(menu, outfile):
    p = subprocess.Popen([exe], cwd=src_editor); time.sleep(2.8)
    def wins():
        out = []
        def cb(h, l):
            x = wt.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(x))
            if x.value == p.pid:
                b = ctypes.create_unicode_buffer(512); u.GetWindowTextW(h, b, 512)
                c = ctypes.create_unicode_buffer(256); u.GetClassNameW(h, c, 256)
                r = wt.RECT(); u.GetWindowRect(h, ctypes.byref(r))
                out.append((h, b.value, c.value, bool(u.IsWindowVisible(h)), r.right - r.left, r.bottom - r.top))
            return True
        u.EnumWindows(Proc(cb), 0); return out
    def children(h):
        out = []
        def cb(ch, l):
            c = ctypes.create_unicode_buffer(256); u.GetClassNameW(ch, c, 256)
            cid = u.GetDlgCtrlID(ch); b = ctypes.create_unicode_buffer(512); u.GetWindowTextW(ch, b, 512)
            out.append((ch, cid, c.value, b.value)); return True
        u.EnumChildWindows(h, Proc(cb), 0); return out
    main = sorted([w for w in wins() if w[2].startswith('Afx') and w[3]], key=lambda w: -w[4] * w[5])[0][0]
    u.PostMessageW(main, 0x111, 32774, 0)
    dlg = None
    for _ in range(40):
        time.sleep(0.15)
        ds = [w for w in wins() if w[2] == '#32770' and w[3]]
        if ds: dlg = ds[0][0]; break
    if dlg is None:
        print('NO DIALOG'); p.terminate(); return ''
    ed = [c for c in children(dlg) if c[2] == 'Edit' and c[1] == 1148][0][0]
    u.SendMessageW(ed, 0xC, 0, ctypes.c_wchar_p(scen)); time.sleep(0.15)
    u.PostMessageW(dlg, 0x111, 1, 0); time.sleep(3.0)
    # check for possible dialog (e.g. unsupported) 
    for w in wins():
        if w[3] and w[2] == '#32770':
            print('DIALOG AFTER OPEN:', w, [c for c in children(w[0])][:6])
    u.PostMessageW(main, 0x111, menu, 0); time.sleep(1.8)
    u.PostMessageW(main, 0x111, 32790, 0); time.sleep(0.5)
    u.PostMessageW(main, 0x111, 32778, 0); time.sleep(1.2)
    p.terminate(); time.sleep(0.5)
    ps = subprocess.run(['powershell', '-NoProfile', '-Command', "$t=Get-Clipboard -Format Text; [Console]::OutputEncoding=[Text.Encoding]::UTF8; [Console]::Out.Write($t)"], capture_output=True)
    txt = ps.stdout.decode('utf-8', errors='replace')
    open(outfile, 'w', encoding='utf-8').write(txt)
    print(outfile, 'chars', len(txt), 'lines', len(txt.splitlines()))
    return txt

t = run(menu, outfile)
if t:
    print('first 2 lines:', [l[:300] for l in t.splitlines()[:3]])
