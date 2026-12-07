# -*- coding: utf-8 -*-
"""PHASE 2-J: danh muc dinh tuyen — xoa tat ca line danh muc cu, nap lai mot lan tu body."""
import re
from docx import Document
from docx.enum.text import WD_COLOR_INDEX

ROOT = r"D:\hoiancomputervision\ticket_suspicion_project"
F = ROOT + r"\Phat_hien_nghi_van_HoiAn_V3_optimized.docx"
d = Document(F)
log = []

# moc TÓM TẮT
idx_tom = None
paras = list(d.paragraphs)
for i, p in enumerate(paras):
    if p.text.strip().startswith("TÓM TẮT"):
        idx_tom = i
        break
log.append("TÓM TẮT index: " + str(idx_tom))

# 1. xoa tat ca line list o front matter (trước TÓM TẮT): 'Bảng digit'/'Hình digit' (co/khong indent)
removed = 0
for p in paras[:idx_tom]:
    t = p.text.strip()
    if re.match(r"^(Bảng|Hình) \d", t):
        p._p.getparent().remove(p._p)
        removed += 1
log.append("old list lines removed: " + str(removed))

# 2. thu du lieu tu body SAU moc (dedup, giu thu tu)
paras = list(d.paragraphs)
idx_tom = next(i for i, p in enumerate(paras) if p.text.strip().startswith("TÓM TẮT"))
tab_list, seen_t = [], set()
fig_list, seen_f = [], set()
for p in paras[idx_tom:]:
    t = p.text.strip()
    if re.match(r"^Bảng \d+\.\d+\.", t) and t not in seen_t:
        seen_t.add(t)
        tab_list.append(t)
    elif re.match(r"^Hình \d+\.\d+", t) and t not in seen_f:
        seen_f.add(t)
        fig_list.append(t)
log.append("collected: bang " + str(len(tab_list)) + " / hinh " + str(len(fig_list)))

# 3. chen lai truoc heading DANH MỤC tuong ung
def refill(heading_prefix, lines):
    h = None
    for p in d.paragraphs:
        if p.text.strip().startswith(heading_prefix) and p.style and p.style.name.lower().startswith("heading"):
            h = p
            break
    if h is None:
        log.append("MISS heading " + heading_prefix)
        return
    for s in lines:
        np = h.insert_paragraph_before("", style=None)
        rn = np.add_run("  " + s)
        rn.font.highlight_color = WD_COLOR_INDEX.YELLOW

refill("DANH MỤC BẢNG", tab_list)
refill("DANH MỤC HÌNH", fig_list)
log.append("refilled")

d.save(F)

# verify
d2 = Document(F)
paras = list(d2.paragraphs)
idx_tom = next(i for i, p in enumerate(paras) if p.text.strip().startswith("TÓM TẮT"))
front_b = sum(1 for p in paras[:idx_tom] if re.match(r"^\s*(Bảng|Hình) \d", p.text.strip()))
body_tab = sum(1 for p in paras[idx_tom:] if p.text.strip().startswith("Bảng "))
body_fig = sum(1 for p in paras[idx_tom:] if re.match(r"^Hình \d+\.\d+", p.text.strip()))
print("front list lines:", front_b, "| body tables:", body_tab, "| body figure captions:", body_fig, "| tổng đoạn:", len(paras))