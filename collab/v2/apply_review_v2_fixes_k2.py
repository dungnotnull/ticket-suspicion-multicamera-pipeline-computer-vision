# -*- coding: utf-8 -*-
"""PHASE 2-K2: sap lai danh muc bang/hinh theo trong so van ban tang dan + don dup tu viet tat."""
import re
from docx import Document
from docx.enum.text import WD_COLOR_INDEX

ROOT = r"D:\hoiancomputervision\ticket_suspicion_project"
F = ROOT + r"\Phat_hien_nghi_van_HoiAn_V3_optimized.docx"
d = Document(F)
log = []


def block_after(heading_prefix):
    """tra ve (heading, [dong line]) nam giua heading nay va heading ke tiep cua danh muc."""
    paras = list(d.paragraphs)
    h_idx = None
    heads = [("DANH MỤC BẢNG", "DANH MỤC HÌNH"),
             ("DANH MỤC HÌNH", "DANH MỤC TỪ VIẾT TẮT"),
             ("DANH MỤC TỪ VIẾT TẮT", "TÓM TẮT")]
    return paras, heads, h_idx


# sap lai bang dan muc BẢNG (da phan don gian) -> dao nguoc
paras = list(d.paragraphs)
heads = {}
for i, p in enumerate(paras):
    t = p.text.strip()
    if t.startswith("DANH MỤC") and p.style and p.style.name.lower().startswith("heading"):
        heads[t[:9]] = i

b_start = heads.get("DANH MỤC BẢ", heads.get("DANH M ỤC BẢ", heads.get("DANH MỤC BẢNG", None)))
if b_start is None:
    for i, p in enumerate(paras):
        if p.text.strip().startswith("DANH MỤC BẢNG"):
            b_start = i
            break
h_hinh_start = None
for i, p in enumerate(paras):
    if p.text.strip().startswith("DANH MỤC HÌNH"):
        h_hinh_start = i
        break

lines_tab = [p for p in paras[b_start + 1:h_hinh_start] if p.text.strip()]
# dao nguoc theo thu tu van ban tang dan (hien dang giam)
lines_tab_rev = list(reversed(lines_tab))

for j, p in enumerate(lines_tab):
    p._p.getparent().remove(p._p)
# chen lai ngay truoc heading DANH MỤC HÌNH
paras = list(d.paragraphs)
h_hinh = next(p for p in paras if p.text.strip().startswith("DANH MỤC HÌNH") and p.style and p.style.name.lower().startswith("heading"))
for s in lines_tab_rev:
    np = h_hinh.insert_paragraph_before("", style=None)
    rn = np.add_run(s.text.strip())
    rn.font.highlight_color = WD_COLOR_INDEX.YELLOW
log.append("danh muc bang: " + str(len(lines_tab_rev)))

# sap lai danh muc HÌNH
paras = list(d.paragraphs)
h_tvt = next(i for i, p in enumerate(paras) if p.text.strip().startswith("DANH MỤC TỪ VIẾT TẮT"))
h_hinh = next(i for i, p in enumerate(paras) if p.text.strip().startswith("DANH MỤC HÌNH"))
lines_fig = [p for p in paras[h_hinh + 1:h_tvt] if p.text.strip()]
lines_fig_rev = list(reversed(lines_fig))
for j, p in enumerate(lines_fig):
    p._p.getparent().remove(p._p)
paras = list(d.paragraphs)
h_tvt = next(p for p in paras if p.text.strip().startswith("DANH MỤC TỪ VIẾT TẮT"))
for s in lines_fig_rev:
    np = h_tvt.insert_paragraph_before("", style=None)
    rn = np.add_run(s.text.strip())
    rn.font.highlight_color = WD_COLOR_INDEX.YELLOW
log.append("danh muc hinh: " + str(len(lines_fig_rev)))

# tu viet tat: xoa dup (giu unique theo tu tu chuan khong dedue phan dao nguoc) — xoa toan bo, nap moi chuan
paras = list(d.paragraphs)
h_tvt = next(i for i, p in enumerate(paras) if p.text.strip().startswith("DANH MỤC TỪ VIẾT TẮT"))
for i in range(h_tvt + 1, len(paras)):
    if paras[i].text.strip().startswith("TÓM TẮT"):
        end = i
        break
else:
    end = len(paras)
for p in paras[h_tvt + 1:end]:
    p._p.getparent().remove(p._p)
canon_tvt = [
    ("MOT", "Multi-Object Tracking — theo dõi đa đối tượng"),
    ("MOT17", "Bộ chuẩn MOT thế hệ 17 (bảy chuỗi huấn luyện)"),
    ("YOLO", "You Only Look Once — họ mô hình phát hiện đối tượng"),
    ("OSNet", "Omni-Scale Network — mạng Re-ID học đặc trưng đa tỷ mức"),
    ("Re-ID", "Person Re-identification — tái nhận diện người"),
    ("MOTA", "Multi-Object Tracking Accuracy — chỉ số CLEAR MOT"),
    ("MOTP", "Multi-Object Tracking Precision — độ chính xác vị trí (IoU)"),
    ("IDF1", "Identity F1 — F1 bảo toàn danh tính"),
    ("IDsw", "ID Switch — số lần đổi định danh"),
    ("HOTA", "Higher Order Tracking Accuracy"),
    ("DetA/DetPr", "Detection Accuracy/Precision (thành phần HOTA)"),
    ("AssA/AssPr", "Association Accuracy/Precision (thành phần HOTA)"),
    ("ROI", "Region of Interest — vùng quan tâm"),
    ("GT", "Ground Truth — nhãn thật"),
    ("API", "Application Programming Interface"),
    ("DPIA", "Data Protection Impact Assessment"),
    ("CI", "Confidence Interval — khoảng tin cậy"),
]
h_tvt = next(p for p in d.paragraphs if p.text.strip().startswith("DANH MỤC TỪ VIẾT TẮT"))
for k, v in canon_tvt:
    np = h_tvt.insert_paragraph_before("", style=None)
    rn = np.add_run("  " + k + ": " + v)
    rn.font.highlight_color = WD_COLOR_INDEX.YELLOW
log.append("tvt: " + str(len(canon_tvt)))

d.save(F)
print("\n".join("OK " + s for s in log))

# verify
d2 = Document(F)
paras = list(d2.paragraphs)
h_tvt = next(i for i, p in enumerate(paras) if p.text.strip().startswith("DANH MỤC TỪ VIẾT TẮT"))
print("--- danh muc bang (5 dau / 5 cuoi) ---")
bl = [p.text.strip()[:40] for p in paras if p.text.strip().startswith("Bảng ") and p.text.strip()[6].isdigit() and paras.index(p) < h_tvt]
print(bl[:5], "...", bl[-5:])
fl = [p.text.strip()[:40] for p in paras if p.text.strip().startswith("Hình ") and paras.index(p) < h_tvt]
print("--- hinh:", len(fl), "dau:", fl[:3], "...", fl[-2:])
dup_tvt = [k for k, v in Counter([p.text.strip() for p in paras if p.text.strip().startswith(("MOT","YOLO","OSNet","Re-ID","MOTA","MOTP","IDF1","IDsw","HOTA","DetA","AssA","ROI","GT:","API","DPIA","CI:"))]).items() if v > 1][:5]
from collections import Counter
dup_tvt = [k for k, v in Counter([p.text.strip() for p in paras if re.match(r"^  ?(MOT|YOLO|OSNet|Re-ID|MOTA|MOTP|IDF1|IDsw|HOTA|DetA|AssA|ROI|GT|API|DPIA|CI):", p.text.strip())]).items() if v > 1]
print("tvt dup:", dup_tvt)