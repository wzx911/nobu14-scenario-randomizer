# -*- coding: utf-8 -*-
"""统计群雄集結(sceda07)全部武将的成长类型，输出 Excel + CSV + Markdown。"""
import os, collections, csv
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference

ROOT = r'C:\Users\Administrator\Documents\deepseek-harness\default-workspace'
SRC = os.path.join(ROOT, 'nobu14_analysis', 'sceda07', 'officers07.txt')
OUT_XLSX = os.path.join(ROOT, 'output', '群雄集結_成长类型统计.xlsx')
OUT_SUM_CSV = os.path.join(ROOT, 'output', '群雄集結_成长类型统计.csv')
OUT_ALL_CSV = os.path.join(ROOT, 'output', '群雄集結_武将成长类型清单.csv')
OUT_MD = os.path.join(ROOT, 'output', '群雄集結_成长类型统计.md')

ls = open(SRC, encoding='utf-8-sig').read().splitlines()
header = ls[0].split('\t')
rows = [l.split('\t') for l in ls[1:] if l.strip()]
assert len(rows) == 2086
H = {n: i for i, n in enumerate(header) if n}
GI = H['成長タイプ']; SI = H['身分']; NI = H['名称']; SEX = H['性別']

# 原始数据校验
assert all(len(r) == len(header) for r in rows)
assert all(r[GI].strip() for r in rows)

# ---------------- 汇总 ----------------
all_types = collections.Counter(r[GI] for r in rows)
active_types = collections.Counter(r[GI] for r in rows if r[SI] != '-')
statuses = ['一般', '浪人', '公主', '-']
status_counts = {st: collections.Counter(r[GI] for r in rows if r[SI] == st) for st in statuses}
sex_counts = {sx: collections.Counter(r[GI] for r in rows if r[SEX] == sx) for sx in ('男', '女')}
placeholder = collections.Counter(r[GI] for r in rows if r[SI] == '-' and r[NI].startswith('预备'))
names_active = collections.defaultdict(list)
for r in rows:
    if r[SI] != '-':
        names_active[r[GI]].append(r[NI])

# 排序：全部记录数降序，同数按名称
ordered = sorted(all_types, key=lambda t: (-all_types[t], t))
TOTAL = len(rows)                    # 2086
ACTIVE = sum(active_types.values())  # 1828

summary = []
for rank, t in enumerate(ordered, 1):
    summary.append(dict(
        rank=rank, type=t, total=all_types[t], pct_all=all_types[t] / TOTAL,
        active=active_types.get(t, 0), pct_active=(active_types.get(t, 0) / ACTIVE if ACTIVE else 0),
        general=status_counts['一般'].get(t, 0), ronin=status_counts['浪人'].get(t, 0),
        princess=status_counts['公主'].get(t, 0), inactive=status_counts['-'].get(t, 0),
        placeholder=placeholder.get(t, 0), male=sex_counts['男'].get(t, 0), female=sex_counts['女'].get(t, 0),
        names='、'.join(names_active.get(t, [])),
    ))

# ---------------- 样式 ----------------
HEAD_FILL = PatternFill('solid', fgColor='1F4E78')
HEAD_FONT = Font(name='Microsoft YaHei', bold=True, color='FFFFFF', size=10)
BODY_FONT = Font(name='Microsoft YaHei', size=10)
TITLE_FONT = Font(name='Microsoft YaHei', size=16, bold=True, color='1F4E78')
SUB_FONT = Font(name='Microsoft YaHei', size=11, bold=True, color='1F4E78')
thin = Side(style='thin', color='BFBFBF')
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
ALT_FILL = PatternFill('solid', fgColor='EAF1FB')
WARN_FILL = PatternFill('solid', fgColor='FFF2CC')

def style_header(ws, row, ncol):
    for c in range(1, ncol + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = HEAD_FILL; cell.font = HEAD_FONT
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = BORDER

def style_body(ws, r1, r2, ncol, alt=True, wrap_cols=()):
    for r in range(r1, r2 + 1):
        for c in range(1, ncol + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = BODY_FONT; cell.border = BORDER
            cell.alignment = Alignment(vertical='center', wrap_text=(c in wrap_cols))
            if alt and (r - r1) % 2 == 1:
                cell.fill = ALT_FILL

wb = Workbook()

# ================= 说明 =================
ws = wb.active
ws.title = '说明'
ws.sheet_view.showGridLines = False
ws['A1'] = '信长之野望14PK 群雄集結 · 全武将成长类型统计'
ws['A1'].font = TITLE_FONT
ws.merge_cells('A1:D1')
ws['A3'] = '一、基本信息'
ws['A3'].font = SUB_FONT
info = [
    ('剧本', '群雄集結（sceda07.N14），开局 1615 年'),
    ('数据来源', 'Nobu14EditorPKTC 导出的 officers07.txt（原始剧本）'),
    ('统计日期', '2026-12-30'),
    ('武将记录总数', '2086 条'),
    ('成长类型种类', '102 种（全量）'),
    ('有效武将', '1828 人（身分 ≠ "-"），涉及 99 种成长类型'),
    ('未登场 / 占位', '258 条（身分 = "-"），涉及 41 种成长类型；其中名称"预备预备"的占位记录 44 条'),
    ('人数最多（全量）', '统率型 283 人（13.57%）'),
    ('人数最多（有效武将）', '中庸型 238 人（13.02%）'),
]
r = 4
for k, v in info:
    ws.cell(row=r, column=1, value=k).font = Font(name='Microsoft YaHei', bold=True, size=10)
    ws.cell(row=r, column=2, value=v).font = BODY_FONT
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
    r += 1

r += 1
ws.cell(row=r, column=1, value='二、说明').font = SUB_FONT; r += 1
notes = [
    '1. "成长类型"取自编辑器导出的「成長タイプ」列，名称保持导出原文。',
    '2. 全部 2086 条武将记录都参与统计（包含身分 "-" 的未登场/占位记录）；「有效武将」列只统计身分 ≠ "-" 的 1828 人。',
    '3. 本次方案C重排只改军团/所在/身分/仕官年，没有改成长类型。已逐条比对原版与重排后(v3)导出：成长类型 0 处差异，故本表同样适用于当前随机版剧本。',
    '4. 「全部武将」表里的 军团 / 所在 / 身分 是原版（重排前）的值，仅作参考；重排后归属请以游戏内或 officer_assignments 为准。',
    '5. 身分 = "-" 的 258 条中：214 条是有名字但本剧本未登场的武将，44 条是"预备预备"占位记录。',
    '6. 同一类型内"有效武将名单"按原导出顺序排列，仅用于查看；完整字段见「全部武将」表。',
]
for n in notes:
    ws.cell(row=r, column=1, value=n).font = BODY_FONT
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
    ws.cell(row=r, column=1).alignment = Alignment(wrap_text=True, vertical='top')
    ws.row_dimensions[r].height = 32
    r += 1

r += 1
ws.cell(row=r, column=1, value='三、工作表').font = SUB_FONT; r += 1
sheets_desc = [
    ('成长类型统计', '102 种成长类型的人数、占比、按身分/性别拆分、有效武将名单'),
    ('全部武将', '2086 条武将记录：序号、名称、成长类型、性别、身分、生年、四维等'),
    ('成长类型分布图', '人数前 20 的成长类型柱状图（有效武将口径）'),
]
for k, v in sheets_desc:
    ws.cell(row=r, column=1, value=k).font = Font(name='Microsoft YaHei', bold=True, size=10)
    ws.cell(row=r, column=2, value=v).font = BODY_FONT
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
    r += 1

ws.column_dimensions['A'].width = 24
ws.column_dimensions['B'].width = 60
ws.column_dimensions['C'].width = 24
ws.column_dimensions['D'].width = 24

# ================= 成长类型统计 =================
ws2 = wb.create_sheet('成长类型统计')
cols = ['排名', '成长类型', '全部记录数', '占全部%', '有效武将数', '占有效%',
        '一般(原版)', '浪人(原版)', '公主(原版)', '未登场/占位(-)', '其中占位记录', '男', '女', '有效武将名单']
ws2.append(cols)
style_header(ws2, 1, len(cols))
for s in summary:
    ws2.append([s['rank'], s['type'], s['total'], s['pct_all'], s['active'], s['pct_active'],
                s['general'], s['ronin'], s['princess'], s['inactive'], s['placeholder'],
                s['male'], s['female'], s['names']])
style_body(ws2, 2, 1 + len(summary), len(cols), wrap_cols=(14,))
for rr in range(2, 2 + len(summary)):
    ws2.cell(row=rr, column=4).number_format = '0.00%'
    ws2.cell(row=rr, column=6).number_format = '0.00%'
    for c in range(1, 15):
        ws2.cell(row=rr, column=c).alignment = Alignment(horizontal='center' if c != 14 else 'left', vertical='center', wrap_text=(c == 14))
# 合计行
tr = 2 + len(summary)
ws2.cell(row=tr, column=1, value='合计')
ws2.cell(row=tr, column=2, value=f'{len(summary)} 种')
ws2.cell(row=tr, column=3, value=TOTAL)
ws2.cell(row=tr, column=4, value=1.0).number_format = '0.00%'
ws2.cell(row=tr, column=5, value=ACTIVE)
ws2.cell(row=tr, column=6, value=1.0).number_format = '0.00%'
for c, v in zip(range(7, 14), [status_counts['一般'] and sum(status_counts['一般'].values()), sum(status_counts['浪人'].values()), sum(status_counts['公主'].values()), sum(status_counts['-'].values()), sum(placeholder.values()), sum(sex_counts['男'].values()), sum(sex_counts['女'].values())]):
    ws2.cell(row=tr, column=c, value=v)
for c in range(1, 15):
    cell = ws2.cell(row=tr, column=c); cell.font = Font(name='Microsoft YaHei', bold=True, size=10); cell.fill = WARN_FILL; cell.border = BORDER
    cell.alignment = Alignment(horizontal='center' if c != 14 else 'left', vertical='center')

widths = [6, 20, 12, 10, 12, 10, 10, 10, 10, 14, 12, 7, 7, 70]
for i, w in enumerate(widths, 1):
    ws2.column_dimensions[get_column_letter(i)].width = w
ws2.freeze_panes = 'C2'
ws2.auto_filter.ref = f'A1:N{1 + len(summary)}'
ws2.row_dimensions[1].height = 32

# ================= 全部武将 =================
ws3 = wb.create_sheet('全部武将')
cols3 = ['序号', '名称', '成长类型', '性别', '身分(原版)', '军团(原版)', '所在(原版)',
         '生年', '登场年', '没年', '仕官年', '統率', '武勇', '知略', '政治', '战法', '相性', '格付']
ws3.append(cols3)
style_header(ws3, 1, len(cols3))
mapping = ['序号', '名称', '成長タイプ', '性別', '身分', '军团', '所在', '生年', '登场年', '没年', '仕官年',
           '統率', '武勇', '知略', '政治', '战法', '相性', '格付']
for row in rows:
    out = []
    for m in mapping:
        v = row[H[m]]
        if m in ('序号', '生年', '登场年', '没年', '仕官年', '統率', '武勇', '知略', '政治', '相性'):
            try:
                v = int(v)
            except Exception:
                pass
        out.append(v)
    ws3.append(out)
style_body(ws3, 2, 1 + len(rows), len(cols3), alt=False)
for i, w in enumerate([6, 16, 20, 6, 10, 16, 14, 8, 8, 8, 8, 6, 6, 6, 6, 16, 6, 6], 1):
    ws3.column_dimensions[get_column_letter(i)].width = w
ws3.freeze_panes = 'C2'
ws3.auto_filter.ref = f'A1:R{1 + len(rows)}'
ws3.row_dimensions[1].height = 28

# ================= 成长类型分布图 =================
ws4 = wb.create_sheet('成长类型分布图')
top_n = 20
top = sorted(active_types.items(), key=lambda kv: (-kv[1], kv[0]))[:top_n]
ws4.append(['成长类型', '有效武将数'])
for t, c in top:
    ws4.append([t, c])
style_header(ws4, 1, 2)
style_body(ws4, 2, 1 + len(top), 2, alt=False)
ws4.column_dimensions['A'].width = 22
ws4.column_dimensions['B'].width = 12
chart = BarChart()
chart.type = 'bar'
chart.style = 10
chart.title = '群雄集結 成长类型人数 Top 20（有效武将 1828 人）'
chart.y_axis.title = '人数'
chart.x_axis.title = '成长类型'
data = Reference(ws4, min_col=2, min_row=1, max_row=1 + len(top))
cats = Reference(ws4, min_col=1, min_row=2, max_row=1 + len(top))
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
chart.height = 14
chart.width = 24
chart.legend = None
ws4.add_chart(chart, 'D2')

wb.save(OUT_XLSX)

# ---------------- CSV ----------------
with open(OUT_SUM_CSV, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(cols)
    for s in summary:
        w.writerow([s['rank'], s['type'], s['total'], f"{s['pct_all']*100:.2f}%", s['active'], f"{s['pct_active']*100:.2f}%",
                    s['general'], s['ronin'], s['princess'], s['inactive'], s['placeholder'], s['male'], s['female'], s['names']])
    w.writerow(['合计', f'{len(summary)} 种', TOTAL, '100.00%', ACTIVE, '100.00%',
                sum(status_counts['一般'].values()), sum(status_counts['浪人'].values()), sum(status_counts['公主'].values()),
                sum(status_counts['-'].values()), sum(placeholder.values()), sum(sex_counts['男'].values()), sum(sex_counts['女'].values()), ''])

with open(OUT_ALL_CSV, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(cols3)
    for row in rows:
        w.writerow([row[H[m]] for m in mapping])

# ---------------- Markdown ----------------
md = []
md.append('# 群雄集結 · 全武将成长类型统计\n')
md.append('- 剧本：群雄集結（sceda07.N14），开局 1615 年')
md.append('- 数据来源：Nobu14EditorPKTC 导出的 officers07.txt（2086 条武将记录）')
md.append('- 统计日期：2026-12-30')
md.append(f'- 成长类型：{len(all_types)} 种（全量 2086 条）；有效武将 1828 人涉及 {len(active_types)} 种')
md.append('- 注：成长类型未在方案 C 重排中修改（原版 vs v3 逐条比对 0 差异）\n')
md.append('## 汇总表（按全部记录数降序）\n')
md.append('| 排名 | 成长类型 | 全部记录数 | 占比 | 有效武将数 | 占有效% | 一般 | 浪人 | 公主 | 未登场(-) | 男 | 女 |')
md.append('|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
for s in summary:
    md.append(f"| {s['rank']} | {s['type']} | {s['total']} | {s['pct_all']*100:.2f}% | {s['active']} | {s['pct_active']*100:.2f}% | {s['general']} | {s['ronin']} | {s['princess']} | {s['inactive']} | {s['male']} | {s['female']} |")
md.append(f"| | **合计** | **{TOTAL}** | **100.00%** | **{ACTIVE}** | **100.00%** | **{sum(status_counts['一般'].values())}** | **{sum(status_counts['浪人'].values())}** | **{sum(status_counts['公主'].values())}** | **{sum(status_counts['-'].values())}** | **{sum(sex_counts['男'].values())}** | **{sum(sex_counts['女'].values())}** |")
md.append('\n> 一般/浪人/公主/未登场 列为原版（重排前）身分。重排后一般 1809、公主 19、浪人 0、未登场 258；成长类型本身未变。')
md.append('\n## 说明\n')
for n in notes:
    md.append('- ' + n)
md.append('\n完整武将级清单见 `群雄集結_武将成长类型清单.csv` / Excel 的「全部武将」表。')
open(OUT_MD, 'w', encoding='utf-8').write('\n'.join(md) + '\n')

print('wrote', OUT_XLSX, os.path.getsize(OUT_XLSX))
print('summary rows', len(summary), 'top5', [(s['type'], s['total'], s['active']) for s in summary[:5]])
print('status totals', {k: sum(v.values()) for k, v in status_counts.items()}, 'placeholder', sum(placeholder.values()))
print('sex', {k: sum(v.values()) for k, v in sex_counts.items()})
