# -*- coding: utf-8 -*-
"""PHASE 2B v2 — cap chuan so bang/hinh theo chương + front matter.
Single-pass trên body (snapshot list): chèn caption trước bảng / sau hình; theo dõi chương."""
import copy
from docx import Document
from docx.enum.text import WD_COLOR_INDEX, WD_ALIGN_PARAGRAPH
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph
from docx.table import Table

ROOT = r"D:\hoiancomputervision\ticket_suspicion_project"
F = ROOT + r"\Phat_hien_nghi_van_HoiAn_V3_optimized.docx"
d = Document(F)
body = d.element.body
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
log = []


def make_par(text, hl=True, italic=False):
    el = OxmlElement("w:p")
    p = Paragraph(el, body)
    r = p.add_run(text)
    if hl:
        r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    if italic:
        r.italic = True
    return el, p


chap = 0
seq_tab = {}
seq_fig = {}
tab_captions = []
fig_captions = []
children = list(body)
prev_text = ""
for i, child in enumerate(children):
    if child.tag == W + "p":
        p = Paragraph(child, body)
        t = p.text.strip()
        if t.startswith("CHƯƠNG "):
            try:
                chap = int(t.split()[1].rstrip("."))
            except Exception:
                pass
        has_draw = len(child.findall(".//" + W + "drawing")) > 0
        if has_draw:
            # hinh: kiem tra cap chuan co san chua (phan tu ke tiep bat dau 'Hình')
            nxt = children[i + 1] if i + 1 < len(children) else None
            next_start = ""
            if nxt is not None and nxt.tag == W + "p":
                next_start = "".join(e.text or "" for e in nxt.iter(W + "t")).strip()
            seq_fig[chap] = seq_fig.get(chap, 0) + 1
            num = f"Hình {chap}.{seq_fig[chap]}"
            if not next_start.startswith("Hình"):
                el, pnew = make_par(f"{num}. {prev_text[-110:] if prev_text else 'hình minh hoạ pipeline'}", italic=True)
                if nxt is not None:
                    nxt.addprevious(el)
                else:
                    body.append(el)
                fig_captions.append((num, (prev_text[-110:] if prev_text else "")))
        if t:
            prev_text = t
    elif child.tag == W + "tbl":
        tb = Table(child, body)
        seq_tab[chap] = seq_tab.get(chap, 0) + 1
        num = f"Bảng {chap}.{seq_tab[chap]}"
        desc = (prev_text[-110:].strip() if prev_text else "bảng số liệu kết quả")
        el, pnew = make_par(f"{num}. {desc}", italic=True)
        child.addprevious(el)
        tab_captions.append((num, desc))

log.append(f"captions: {sum(seq_tab.values())} bảng, {sum(seq_fig.values())} hình")

# ---------- Front matter: chen TRUOC TÓM TẮT ----------
anchor = None
for p in d.paragraphs:
    if p.text.strip().startswith("TÓM TẮT"):
        anchor = p
        break
assert anchor is not None, "khong tim thay TÓM TẮT"


def insert_before(text, style=None, hl=True, center=False, italic=False):
    np = anchor.insert_paragraph_before("", style=style)
    r = np.add_run(text)
    if hl:
        r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    if italic:
        r.italic = True
    if center:
        np.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return np


# LỜI CAM ĐOAN
insert_before("LỜI CAM ĐOAN", style="Heading 1", center=True)
insert_before(
    "Em xin cam đoan luận văn này là công trình nghiên cứu của riêng em dưới sự hướng dẫn "
    "của giảng viên hướng dẫn. Các nội dung phân tích, số liệu và kết quả trình bày trong "
    "luận văn là trung thực, chưa từng được công bố dưới bất kỳ hình thức nào và không sao "
    "chép từ công trình của người khác. Em xin chịu hoàn toàn trách nhiệm về những khẳng "
    "định của em trong luận văn.", center=False)
insert_before("", center=True)
# MỤC LỤC (field)
pc = anchor.insert_paragraph_before("", style="Heading 1")
rc = pc.add_run("MỤC LỤC")
rc.font.highlight_color = WD_COLOR_INDEX.YELLOW
ptoc = anchor.insert_paragraph_before("")
r = ptoc.add_run()
fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
instr.text = 'TOC \\o "1-3" \\h \\z \\u'
fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "separate")
tt = OxmlElement("w:t"); tt.text = "(Mở file trong Microsoft Word và nhấn Ctrl+A rồi F9 để cập nhật mục lục)"
fld3 = OxmlElement("w:fldChar"); fld3.set(qn("w:fldCharType"), "end")
r._r.append(fld1); r._r.append(instr); r._r.append(fld2); r._r.append(tt); r._r.append(fld3)
# DANH MỤC BẢNG / HÌNH / TỪ VIẾT TẮT
insert_before("DANH MỤC BẢNG", style="Heading 1")
for num, desc in tab_captions:
    insert_before(f"{num}. {desc}")
insert_before("DANH MỤC HÌNH", style="Heading 1")
for num, desc in fig_captions:
    insert_before(f"{num}. {desc}")
insert_before("DANH MỤC TỪ VIẾT TẮT", style="Heading 1")
abbrevs = [
    ("MOT", "Multi-Object Tracking — theo dõi đa đối tượng"),
    ("MOT17", "Bộ chuẩn MOT thế hệ 17 (7 chuỗi huấn luyện)"),
    ("YOLO", "You Only Look Once — họ mô hình phát hiện đối tượng một chặng"),
    ("OSNet", "Omni-Scale Network — mạng Re-ID học đặc trưng đa tỷ mức"),
    ("Re-ID", "Person Re-identification — tái nhận diện người"),
    ("MOTA", "MULTI-OBJECT Tracking Accuracy — chỉ số tổng hợp CLEAR MOT"),
    ("MOTP", "MULTI-OBJECT Tracking Precision — độ chính xác vị trí (IoU)"),
    ("IDF1", "Identity F1 — F1 bảo toàn danh tính"),
    ("IDsw", "ID Switch — số lần đổi định danh"),
    ("HOTA", "Higher Order Tracking Accuracy — bộ chỉ số phân tách DetA/AssA"),
    ("DetA/DetPr", "Detection Accuracy/Precision — thành phần phát hiện của HOTA"),
    ("AssA/AssPr", "Association Accuracy/Precision — thành phần liên kết của HOTA"),
    ("ROI", "Region of Interest — vùng quan tâm"),
    ("GT", "Ground Truth — nhãn thật"),
    ("API", "Application Programming Interface"),
    ("DPIA", "Data Protection Impact Assessment — đánh giá tác động xử lý dữ liệu"),
    ("CI", "Confidence Interval — khoảng tin cậy"),
    ("TNR", "Times New Roman — phông chữ chuẩn trình bày"),
]
from docx.table import Table as Tbl
for k, v in abbrevs:
    insert_before(f"  {k}: {v}", hl=True)
insert_before("", center=True)

# ---------- Danh muc bang/hinh: build tu TOAN BO caption sau khi chen (bao gom 6 figure 4.8.x co san) ----------
# (xay danh sach tu cac doan bat dau bang 'Bảng '/'Hình ' — chay sau khi front matter da chen xong phan nay)

# ---------- Pass 2: day danh muc (sau khi caption da co, quet toan bo 'Bảng '/'Hình ')
tab_list, fig_list = [], []
for p in d.paragraphs:
    t = p.text.strip()
    if t.startswith("Bảng ") and len(t) > 6:
        tab_list.append(t)
    elif t.startswith("Hình ") and len(t) > 6:
        fig_list.append(t)

def fill_list(heading_prefix, lines):
    h = None
    for p in d.paragraphs:
        if p.text.strip().startswith(heading_prefix) and p.style and p.style.name.lower().startswith("heading"):
            h = p
            break
    if h is None:
        return 0
    n = 0
    for s in lines:
        np = h.insert_paragraph_before("", style=None)
        r = np.add_run("  " + s)
        r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        n += 1
    return n

n1 = fill_list("DANH MỤC BẢNG", tab_list)
n2 = fill_list("DANH MỤC HÌNH", fig_list)
log.append(f"danh muc: {n1} bang, {n2} hinh")

d.save(F)
print("\n".join("OK " + s for s in log))
print("danh muc:", len(tab_captions), "bang |", len(fig_captions), "hinh bo sung chuan")