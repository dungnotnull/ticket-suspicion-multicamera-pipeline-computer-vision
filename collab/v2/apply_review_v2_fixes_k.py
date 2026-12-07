# -*- coding: utf-8 -*-
"""PHASE 2-K: don dep front matter cuoi cung — mot heading moi danh muc, fill dung so dong."""
import re
from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = r"D:\hoiancomputervision\ticket_suspicion_project"
F = ROOT + r"\Phat_hien_nghi_van_HoiAn_V3_optimized.docx"
d = Document(F)
log = []
paras = list(d.paragraphs)
idx_tom = next(i for i, p in enumerate(paras) if p.text.strip().startswith("TÓM TẮT"))

# in cau truc front matter hien tai
print("--- front matter hien tai ---")
for i, p in enumerate(paras[:idx_tom + 2]):
    print(i, '|', (p.style.name if p.style else '?')[:10], '|', p.text.strip()[:58])

# 1. xoa stale: heading DANH MỤC trung lap + cac line '  Hình/Bảng' + caption hinh loi truoc TÓM TẮT
seen_head = {}
i = 0
fm = paras[:idx_tom]
removed_h = 0
for p in fm:
    t = p.text.strip()
    if t.startswith(("DANH MỤC BẢNG", "DANH MỤC HÌNH", "DANH MỤC TỪ VIẾT TẮT")) and p.style and p.style.name.lower().startswith("heading"):
        seen_head[t] = seen_head.get(t, 0) + 1
        if seen_head[t] > 1:
            p._p.getparent().remove(p._p)
            removed_h += 1
for p in list(d.paragraphs)[:idx_tom - removed_h]:
    t = p.text.strip()
    if re.match(r"^\s*(Hình|Bảng) \d", t) or re.match(r"^Hình \d", t) or re.match(r"^Bảng \d", t):
        if not t.startswith("TÓM TẮT"):
            p._p.getparent().remove(p._p)
log.append("stale headings removed: " + str(removed_h))

# 2. fill danh muc: bang (tu body), hinh (tu body), tu viet tat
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


def fill_after(heading_exact, lines):
    # chen ngay SAU heading (heading.insert_paragraph_before cua phan tu ke tiep)
    h = None
    idx = None
    for j, p in enumerate(d.paragraphs):
        if p.text.strip().startswith(heading_exact) and p.style and p.style.name.lower().startswith("heading"):
            h = p
            idx = j
            break
    if h is None:
        log.append("MISS " + heading_exact)
        return
    nxt_para = d.paragraphs[idx + 1]
    for s in reversed(lines):
        np = nxt_para.insert_paragraph_before("", style=None)
        rn = np.add_run("  " + s)
        rn.font.highlight_color = WD_COLOR_INDEX.YELLOW


fill_after("DANH MỤC BẢNG", tab_list)
fill_after("DANH MỤC HÌNH", fig_list)
fill_after("DANH MỤC TỪ VIẾT TẮT", [
    "  MOT: Multi-Object Tracking — theo dõi đa đối tượng",
    "  MOT17: Bộ chuẩn MOT thế hệ 17 (bảy chuỗi huấn luyện)",
    "  YOLO: You Only Look Once — họ mô hình phát hiện đối tượng",
    "  OSNet: Omni-Scale Network — mạng Re-ID học đặc trưng đa tỷ mức",
    "  Re-ID: Person Re-identification — tái nhận diện người",
    "  MOTA: Multi-Object Tracking Accuracy — chỉ số CLEAR MOT",
    "  MOTP: Multi-Object Tracking Precision — độ chính xác vị trí (IoU)",
    "  IDF1: Identity F1 — F1 bảo toàn danh tính",
    "  IDsw: ID Switch — số lần đổi định danh",
    "  HOTA: Higher Order Tracking Accuracy",
    "  DetA/DetPr: Detection Accuracy/Precision (thành phần HOTA)",
    "  AssA/AssPr: Association Accuracy/Precision (thành phần HOTA)",
    "  ROI: Region of Interest — vùng quan tâm",
    "  GT: Ground Truth — nhãn thật",
    "  API: Application Programming Interface",
    "  DPIA: Data Protection Impact Assessment",
    "  CI: Confidence Interval — khoảng tin cậy",
])
log.append("filled: bang " + str(len(tab_list)) + " / hinh " + str(len(fig_list)))

d.save(F)

# print final structure front
d2 = Document(F)
paras = list(d2.paragraphs)
idx_tom = next(i for i, p in enumerate(paras) if p.text.strip().startswith("TÓM TẮT"))
print("--- front matter sau khi sua ---")
for i, p in enumerate(paras[:idx_tom]):
    print(i, '|', p.text.strip()[:55])
print("TÓM TẮT idx:", idx_tom, "| tổng đoạn:", len(paras))