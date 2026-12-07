# -*- coding: utf-8 -*-
"""PHASE 2-H: tai tao FRONT MATER dung thu tu (xoa block cu, chen block moi ngay truoc TÓM TẮT)."""
import re
from docx import Document
from docx.enum.text import WD_COLOR_INDEX, WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = r"D:\hoiancomputervision\ticket_suspicion_project"
F = ROOT + r"\Phat_hien_nghi_van_HoiAn_V3_optimized.docx"
d = Document(F)
log = []

# ---------- 1. xoa front matter cu (tat ca doan truoc TÓM TẮT) ----------
paras = list(d.paragraphs)
idx_tom = next(i for i, p in enumerate(paras) if p.text.strip().startswith("TÓM TẮT"))
removed = 0
for p in paras[:idx_tom]:
    p._p.getparent().remove(p._p)
    removed += 1
log.append("old front matter removed: " + str(removed))

# ---------- 2. thu du lieu tu body (sau TÓM TẮT) ----------
paras = list(d.paragraphs)
tab_list, fig_list, seen_t, seen_f = [], [], set(), set()
for p in paras:
    t = p.text.strip()
    if re.match(r"^Bảng \d", t) and t not in seen_t:
        seen_t.add(t)
        tab_list.append(t)
    if re.match(r"^Hình \d+\.\d+", t) and t not in seen_f:
        seen_f.add(t)
        fig_list.append(t)
log.append("collected: " + str(len(tab_list)) + " bang / " + str(len(fig_list)) + " hinh")

# ---------- 3. chen front matter moi theo thu tu ----------
tom = list(d.paragraphs)[0]  # doan dau tien hien lai TÓM TẮT


def insert(text, style=None, center=False, italic=False):
    np = tom.insert_paragraph_before("", style=style)
    r = np.add_run(text)
    r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    if italic:
        r.italic = True
    if center:
        np.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return np


insert("LỜI CAM ĐOAN", style="Heading 1", center=True)
insert("Tôi xin cam đoan luận văn này là công trình nghiên cứu của riêng tôi dưới sự hướng dẫn "
       "của giảng viên hướng dẫn. Các nội dung phân tích, số liệu và kết quả trình bày trong luận "
       "văn là trung thực, chưa từng được công bố dưới bất kỳ hình thức nào và không sao chép từ "
       "công trình của người khác. Tôi xin chịu hoàn toàn trách nhiệm về những khẳng định của tôi "
       "trong luận văn.")
insert("", center=True)
insert("MỤC LỤC", style="Heading 1", center=True)
ptoc = tom.insert_paragraph_before("")
r = ptoc.add_run()
f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
ins = OxmlElement("w:instrText"); ins.set(qn("xml:space"), "preserve")
ins.text = 'TOC \\o "1-3" \\h \\z \\u'
f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
t_el = OxmlElement("w:t"); t_el.text = "(Mở file trong Word, nhấn Ctrl+A rồi F9 để cập nhật mục lục)"
f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
r._r.append(f1); r._r.append(ins); r._r.append(f2); r._r.append(t_el); r._r.append(f3)
insert("DANH MỤC BẢNG", style="Heading 1")
for s in tab_list:
    insert("  " + s)
insert("", center=True)
insert("DANH MỤC HÌNH", style="Heading 1")
for s in fig_list:
    insert("  " + s)
insert("", center=True)
insert("DANH MỤC TỪ VIẾT TẮT", style="Heading 1")
for k, v in [
    ("MOT", "Multi-Object Tracking — theo dõi đa đối tượng"),
    ("MOT17", "Bộ chuẩn MOT thế hệ 17 (bảy chuỗi huấn luyện)"),
    ("YOLO", "You Only Look Once — họ mô hình phát hiện đối tượng"),
    ("OSNet", "Omni-Scale Network — mạng Re-ID học đặc trưng đa tỷ mức"),
    ("Re-ID", "Person Re-identification — tái nhận diện người"),
    ("MOTA", "Multi-Object Tracking Accuracy — chỉ số tổng hợp CLEAR MOT"),
    ("MOTP", "Multi-Object Tracking Precision — độ chính xác vị trí (IoU)"),
    ("IDF1", "Identity F1 — F1 bảo toàn danh tính"),
    ("IDsw", "ID Switch — số lần đổi định danh"),
    ("HOTA", "Higher Order Tracking Accuracy"),
    ("DetA/DetPr", "Detection Accuracy/Precision — thành phần phát hiện của HOTA"),
    ("AssA/AssPr", "Association Accuracy/Precision — thành phần liên kết của HOTA"),
    ("ROI", "Region of Interest — vùng quan tâm"),
    ("GT", "Ground Truth — nhãn thật"),
    ("API", "Application Programming Interface"),
    ("DPIA", "Data Protection Impact Assessment — đánh giá tác động xử lý dữ liệu"),
    ("CI", "Confidence Interval — khoảng tin cậy"),
]:
    insert(f"  {k}: {v}")
insert("", center=True)

log.append("new front matter inserted")
d.save(F)
print("\n".join("OK " + s for s in log))