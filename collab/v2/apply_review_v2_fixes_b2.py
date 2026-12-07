# -*- coding: utf-8 -*-
"""Fix batch 2 cho review v2: phan du 4B trong 'KẾT LUẬN CHƯƠNG 4B', hai cell '5.293',
kiem tra dong Tổng cua 2 bang du lieu va 15 heading '4.7.'."""
from docx import Document
from docx.enum.text import WD_COLOR_INDEX

F = r"D:\hoiancomputervision\ticket_suspicion_project\Phat_hien_nghi_van_HoiAn_V3_optimized.docx"
d = Document(F)


def set_para(p, text):
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    rn = p.add_run(text)
    rn.font.highlight_color = WD_COLOR_INDEX.YELLOW


def set_cell(c, new):
    p = c.paragraphs[0]
    for r in list(p.runs)[1:]:
        r._r.getparent().remove(r._r)
    if p.runs:
        p.runs[0].text = new
        p.runs[0].font.highlight_color = WD_COLOR_INDEX.YELLOW
    else:
        r = p.add_run(new)
        r.font.highlight_color = WD_COLOR_INDEX.YELLOW


for ti, t in enumerate(d.tables):
    for row in t.rows:
        cells = [c.text.strip() for c in row.cells]
        if "Tổng" in cells[0] and any(("5.293" in x or "5,293" in x or "5.316" in x) for x in cells):
            print("TBL", ti, "Tong row:", cells)

for p in d.paragraphs:
    t = p.text.strip()
    if t.startswith("KẾT LUẬN CHƯƠNG 4B"):
        set_para(p, t.replace("KẾT LUẬN CHƯƠNG 4B", "KẾT LUẬN của mục 4.7"))
        print("ok: ket luan 4B -> 4.7")

for ti, t in enumerate(d.tables):
    for row in t.rows:
        for c in row.cells:
            ct = c.text
            if "5.293" in ct:
                set_cell(c, ct.replace("5.293", "5.316").replace("5,293", "5.316"))
                print("ok: cell 5.316 @tbl", ti)
            elif "5,293" in ct:
                set_cell(c, ct.replace("5,293", "5.316"))
                print("ok: cell 5,316 @tbl", ti)

print("--- heading 4.7 list ---")
for p in d.paragraphs:
    t = p.text.strip()
    if t.startswith("4.7.") and p.style and p.style.name.lower().startswith("heading"):
        print("|", p.style.name, "|", t[:65])
d.save(F)
print("saved")