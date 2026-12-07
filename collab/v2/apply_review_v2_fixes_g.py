# -*- coding: utf-8 -*-
"""PHASE 2-G: don dep danh muc hinh (line trung lap), chuan hoa caption desc
(bo tien to so muc), xoa caption hinh loi, nap lai danh muc sach se."""
import re
from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = r"D:\hoiancomputervision\ticket_suspicion_project"
F = ROOT + r"\Phat_hien_nghi_van_HoiAn_V3_optimized.docx"
d = Document(F)
log = []

CANON_KEYS = ["Biểu đồ trước/sau tối ưu", "Precision theo từng sequence", "Đường cong operating points",
              "HOTA/DetA/AssA theo bốn cấu hình", "Trajectory huấn luyện V4", "Khối lượng cảnh báo theo tỉ lệ"]

# ---------- 1. cap hinh loi trong body (hình 4.8. khong nam trong 6 chinh quy) ----------
removed = 0
for p in list(d.paragraphs):
    t = p.text.strip()
    if t.startswith("Hình 4.8. ") and not any(k in t for k in CANON_KEYS):
        p._p.getparent().remove(p._p)
        removed += 1
log.append("bad figure captions removed: " + str(removed))

# ---------- 2. strip tien to so muc trong desc caption 'Bảng N. 4.8.k. ...' ----------
n_strip = 0
for p in d.paragraphs:
    t = p.text.strip()
    m = re.match(r"^(Bảng \d+\.[0-9]+)\.\s+([0-9]+(?:\.[0-9]+)*\.)\s*(.+)$", t)
    if m:
        set_new = m.group(1) + ". " + m.group(3)
        set_p = p
        for r in list(p.runs)[1:]:
            r._r.getparent().remove(r._r)
        p.runs[0].text = set_new
        n_strip += 1
log.append("desc stripped: " + str(n_strip))

# ---------- 3. danh muc hinh sach se ----------
# vi tri TÓM TẮT = moc phan giua front matter va body
idx_tom = None
paras = list(d.paragraphs)
for i, p in enumerate(paras):
    if p.text.strip().startswith("TÓM TẮT"):
        idx_tom = i
        break
fig_lines_idx = []  # cac dong trong danh muc hinh: lai '  Hình...' phia truoc TÓM TẮT
h_hinh = None
for i, p in enumerate(paras):
    if p.text.strip().startswith("DANH MỤC HÌNH") and p.style and p.style.name.lower().startswith("heading"):
        h_hinh = i
        break
if h_hinh is not None and idx_tom is not None:
    for i in range(h_hinh + 1, idx_tom):
        if paras[i].text.strip().startswith("Hình ") or paras[i].text.strip().startswith("  Hình"):
            paras[i]._p.getparent().remove(paras[i]._p)
    log.append("danh muc hinh cleared")
    # nap lai tu caption body (dung truoc TÓM TẮT? captions nam sau TÓM TẮT trong body)
    body_caps = []
    seen = set()
    for i in range(idx_tom, len(paras)):
        t = paras[i].text.strip()
        if re.match(r"^Hình \d+\.\d+", t) and t not in seen:
            seen.add(t)
            body_caps.append(t)
        if re.match(r"^Bảng \d+\.\d+", t):
            pass
        # dung quet khi qua TAI LIEU
        if t.startswith("TÀI LIỆU"):
            break
    h2 = None
    for p in d.paragraphs:
        if p.text.strip().startswith("DANH MỤC HÌNH") and p.style and p.style.name.lower().startswith("heading"):
            h2 = p
            break
    for s in body_caps:
        np = h2.insert_paragraph_before("", style=None)
        rn = np.add_run("  " + s)
        rn.font.highlight_color = WD_COLOR_INDEX.YELLOW
    log.append("danh muc hinh refilled: " + str(len(body_caps)))

# ---------- 4. danh muc bang sach se nhu tren ----------
h_bang = None
for i, p in enumerate(paras):
    if p.text.strip().startswith("DANH MỤC BẢNG") and p.style and p.style.name.lower().startswith("heading"):
        h_bang = i
        break
if h_bang is not None:
    # xoa tat ca dong '  Bảng' sau heading (den khi gap heading khac)
    j = h_bang + 1
    removed_b = 0
    while j < len(paras):
        t = paras[j].text.strip()
        if t.startswith("DANH MỤC") or t.startswith("TÓM TẮT"):
            break
        if t.startswith("Bảng") or t.startswith("  Bảng"):
            paras[j]._p.getparent().remove(paras[j]._p)
            removed_b += 1
            paras = list(d.paragraphs)
            # khong tang j vi danh sach da thay doi
            continue
        j += 1
    body_caps_b = []
    seenb = set()
    idx_t2 = None
    paras = list(d.paragraphs)
    for i, p in enumerate(paras):
        if p.text.strip().startswith("TÓM TẮT"):
            idx_t2 = i
            break
    stop = False
    for p in paras[idx_t2:] if idx_t2 is not None else []:
        t = p.text.strip()
        if t.startswith("TÀI LIỆU"):
            break
        if re.match(r"^Bảng \d+\.\d+", t) and t not in seenb:
            seenb.add(t)
            body_caps_b.append(t)
    h2 = None
    for p in d.paragraphs:
        if p.text.strip().startswith("DANH MỤC BẢNG") and p.style and p.style.name.lower().startswith("heading"):
            h2 = p
            break
    for s in body_caps_b:
        np = h2.insert_paragraph_before("", style=None)
        rn = np.add_run("  " + s)
        rn.font.highlight_color = WD_COLOR_INDEX.YELLOW
    log.append("danh muc bang refilled: " + str(len(body_caps_b)))

d.save(F)
print("\n".join("OK " + s for s in log))