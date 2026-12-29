# -*- coding: utf-8 -*-
"""信长之野望14PK 群雄集結 剧本随机重排器（第一版）

用法：双击本文件（或 run_editor.bat）
- 点「生成新剧本」：随机重排 → 写入游戏（stock.n14 + MOD 的 sceda07.N14，自动备份原文件）
- 然后照常点「创造中文启动器.exe」→ 保存并启动 → 选「群雄集結」

规则（方案C）：
- 76 位大名不动。
- 其余 一般 + 浪人 + 公主 共 1752 人，随机平均分给 76 家（4 家 24 人，72 家 23 人）。
- 一般/浪人：变成该大名居城的「一般」武将。
- 公主：只改归属（军团），身分保持「公主」，所在保持为空。
- 非居城城主清空。
"""
import os, sys, tkinter as tk
from tkinter import ttk, messagebox
import threading, traceback, hashlib, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scenario_gen as sg

GAME_ROOT = r'D:\gezixiazai\nobu14'
STOCK = os.path.join(GAME_ROOT, 'rosters', 'scenarios', 'stock.n14')
MOD_SCEN = os.path.join(GAME_ROOT, 'mods', 'czyj-v21', 'files', 'SCENARIO_PK', 'sceda07.N14')
BACKUP_DIR = os.path.join(HERE, 'backups')


def _backup(path):
    if not os.path.exists(path):
        return None
    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    dst = os.path.join(BACKUP_DIR, os.path.basename(path) + '.' + stamp + '.bak')
    with open(path, 'rb') as f, open(dst, 'wb') as g:
        g.write(f.read())
    return dst


def make_scenario(log):
    log('开始生成……')
    out, info = sg.generate()
    log('生成完成，seed=%d，%d 字节，sha256=%s' % (info['seed'], len(out), hashlib.sha256(out).hexdigest()))
    log('每家分配人数：%s' % info['sizes'])
    for path in (STOCK, MOD_SCEN):
        if os.path.exists(path):
            bak = _backup(path)
            log('已备份 %s -> %s' % (path, bak))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            f.write(out)
        log('已写入 %s' % path)
    return info


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('信长之野望14PK 群雄集結 武将重排器 v1')
        self.geometry('660x420')
        self.resizable(False, False)

        tk.Label(self, text='群雄集結 武将重排（第一版）', font=('Microsoft YaHei UI', 16, 'bold')).pack(pady=(14, 4))
        tk.Label(self, text='点下面按钮 → 生成随机剧本并写入游戏 → 再用 创造中文启动器.exe 正常启动游戏',
                 fg='#555').pack()

        self.btn = tk.Button(self, text='生成新剧本并写入游戏', font=('Microsoft YaHei UI', 14, 'bold'),
                             height=2, bg='#2d7ff9', fg='white', command=self.on_click)
        self.btn.pack(pady=12, padx=30, fill='x')

        tk.Label(self, text='规则：76 位大名不动；其余一般/浪人/公主 1752 人随机平均分给 76 家（24×4 家、23×72 家）。\n'
                            '公主保留“公主”身分只改归属；非居城城主清空。', justify='left', fg='#333').pack(anchor='w', padx=30)

        self.status = tk.Label(self, text='就绪。', fg='#0a7', font=('Microsoft YaHei UI', 10, 'bold'), anchor='w')
        self.status.pack(fill='x', padx=30, pady=(8, 2))

        frame = tk.Frame(self)
        frame.pack(fill='both', expand=True, padx=30, pady=(0, 12))
        self.text = tk.Text(frame, height=10, font=('Consolas', 9), state='disabled')
        self.text.pack(side='left', fill='both', expand=True)
        sb = tk.Scrollbar(frame, command=self.text.yview)
        sb.pack(side='right', fill='y')
        self.text.configure(yscrollcommand=sb.set)

    def log(self, msg):
        def _do():
            self.text.configure(state='normal')
            self.text.insert('end', msg + '\n')
            self.text.see('end')
            self.text.configure(state='disabled')
        self.after(0, _do)

    def set_status(self, msg, color='#0a7'):
        self.after(0, lambda: self.status.configure(text=msg, fg=color))

    def on_click(self):
        self.btn.configure(state='disabled')
        self.set_status('生成中…（压缩可能需要几十秒）', '#c60')
        self.log('—— 新一次生成 ——')

        def work():
            try:
                info = make_scenario(self.log)
                self.set_status('完成！请用「创造中文启动器.exe」启动游戏，选「群雄集結」。', '#0a7')
                self.log('完成。')
                self.after(0, lambda: messagebox.showinfo(
                    '完成', '剧本已生成并写入游戏。\n\n请点「创造中文启动器.exe」→ 保存并启动 → 选「群雄集結」。'))
            except Exception as e:
                self.log(traceback.format_exc())
                self.set_status('失败：%s' % e, '#c00')
                self.after(0, lambda: messagebox.showerror('失败', str(e)))
            finally:
                self.after(0, lambda: self.btn.configure(state='normal'))

        threading.Thread(target=work, daemon=True).start()


if __name__ == '__main__':
    App().mainloop()
