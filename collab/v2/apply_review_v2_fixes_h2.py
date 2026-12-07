# -*- coding: utf-8 -*-
"""PHASE 2-H2: tao caption cho 19 hinh (6 hinh 4.8 theo chuan) + sua so muc bi phay + refill danh muc."""
import re
from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = r"D:\hoiancomputervision\ticket_suspicion_project"
F = ROOT + r"\Phat_hien_nghi_van_HoiAn_V3_optimized.docx"
d = Document(F)
body = d.element.body
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
log = []

CANON = ["Biểu đồ trước/sau tối ưu (macro 7 sequence và pooled): precision Và recall đồng thời "
         "tăng - chuẩn py-motmetrics, GT filter class==1 & conf≠0.",
         "Precision theo từng sequence ở các điểm vận hành - tính nhất quán giữa camera.",
         "Đường cong operating points: trade-off P/R theo ngưỡng cut + edge-filter; mốc điểm khuyến nghị.",
         "HOTA/DetA/AssA theo bốn cấu hình (TrackEval): chất lượng precision kiểm chứng bằng DetPr/AssPr.",
         "Trajectory huấn luyện V4 hai chiều: đỉnh val mAP50-95 tại ep15/ep16 (vạch best.pt); train loss "
         "giảm còn val phẳng - overfit muộn mức nhẹ, được kiểm soát.",
         "Khối lượng cảnh báo theo tỉ lệ có vé (Nhóm B): 408/229/117 cảnh báo; mean score 0,82/0,67/0,58 - "
         "precision trong phép thử = GT mô phỏng theo cấu trúc."]


def make_par(text):
    el = OxmlElement("w:p")
    r_el = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    hl = OxmlElement("w:highlight"); hl.set(qn("w:val"), "yellow")
    rPr.append(hl)
    i_el = OxmlElement("w:i"); rPr.append(i_el)
    r_el.append(rPr)
    t_el = OxmlElement("w:t"); t_el.text = text
    r_el.append(t_el)
    el.append(r_el)
    return el


from docx.text.paragraph import Paragraph

# phuc hoi so muc bi token thap phan lam hong (restore list)
RESTORE = [
    ("3,9.1", "3.9.1"), ("3,9,2", "3.9.2"), ("3,9.2", "3.9.2"), ("3,9.3", "3.9.3"),
    ("3,9.4", "3.9.4"), ("3,9.5", "3.9.5"), ("3,5.1", "3.5.1"), ("3,5.2", "3.5.2"),
    ("3,5.3", "3.5.3"), ("3.6,1", "3.6.1"), ("3.13,1", "3.13.1"), ("4.3,5", "4.3.5"),
    ("4.3,8", "4.3.8"), ("4.6,1", "4.6.1"), ("1.6,1", "1.6.1"), ("2.6,1", "2.6.1"),
    ("2.9,2", "2.9.2"), ("2.13,1", "2.13.1"), ("3,5", "3.5"), ("3,8", "3.8"), ("3,9", "3.9"),
]

# thu tu hinh band: xac dinh bang index h drawing
paras = list(d.paragraphs)
children = list(body)
draw_idx = [i for i, ch in enumerate(children) if ch.tag == W + "p" and ch.findall(".//" + W + "drawing")]
band_start = None
for i, ch in enumerate(children):
    if ch.tag == W + "p":
        t = "".join(e.text or "" for e in ch.iter(W + "t")).strip()
        if t.startswith("4.8. HỆ THỐNG"):
            band_start = i
draw_pos = {i: children[i] for i in draw_idx}
band_draw = [i for i in draw_idx if band_start is not None and i >= band_start]
band_draw_sorted = band_draw
log.append("tổng drawing: " + str(len(draw_idx)) + " | band: " + str(len(band_draw_sorted)))

# chap cho cac hinh khong nam band
chap = 0
seq = {}
prev_text = ""
n_new = 0
band_used = dict.fromkeys(range(len(CANON)), False)
children = list(body)
for i, child in enumerate(children):
    if child.tag != W + "p":
        continue
    p = Paragraph(child, body)
    t = p.text.strip()
    if t.startswith("CHƯƠNG "):
        try:
            chap = int(t.split()[1].rstrip("."))
        except Exception:
            pass
    if child.findall(".//" + W + "drawing"):
        nxt = child.getnext()
        nxt_txt = ""
        if nxt is not None and nxt.tag == W + "p":
            nxt_txt = "".join(e.text or "" for e in nxt.iter(W + "t")).strip()
        if nxt_txt.startswith("Hình 4.8.") and any(k in nxt_txt for k in CANON):
            continue  # da dung cap chuan
        prev_text_holder = ""
        # lay doan van truoc (tu cac phan tu truoc)
        j = i - 1
        while j >= 0:
            tt = "".join(e.text or "" for e in children[j].iter(W + "t")).strip()
            if tt:
                prev_text_holder = tt
                break
            j -= 1
        desc = prev_text_holder[:120].strip() or "hình minh hoạ pipeline"
        seq[chap] = seq.get(chap, 0) + 1
        el = make_par("Hình {}.{}. {}".format(chap, seq[chap], desc))
        if nxt is not None:
            nxt.addprevious(el)
        else:
            body.append(el)
        n_new += 1
log.append("cap hinh thuong: " + str(n_new))

# chap chuan cho 6 hinh band (theo thu tu band_draw)
k = 0
for i in band_draw_sorted:
    child = children[i]
    nxt = child.getnext()
    k2 = k + 1
    el = make_par("Hình 4.8.{}. {}".format(k2, CANON[k]))
    if nxt is not None:
        nxt.addprevious(el)
    else:
        body.append(el)
    k += 1
log.append("cap chuan 4.8: " + str(k))

# ---------- sua so muc bi phay: 'X.Y,z' -> 'X.Y.z' + restore list ----------
n_fix = 0
for p in d.paragraphs:
    t = p.text
    t3 = re.sub(r"(\d\.\d+),(\d+)(?=[\s.()–\-])", r"\1.\2", t)
    for old, new in RESTORE:
        t3 = t3.replace(old, new)
    if t3 != t:
        for r in list(p.runs)[1:]:
            r._r.getparent().remove(r._r)
        if p.runs:
            p.runs[0].text = t3
        else:
            p.add_run(t3)
        n_fix += 1
for tb in d.tables:
    for row in tb.rows:
        for c in row.cells:
            for p in c.paragraphs:
                t = p.text
                t3 = re.sub(r"(\d\.\d+),(\d+)(?=[\s.()–\-])", r"\1.\2", t)
                for old, new in RESTORE:
                    t3 = t3.replace(old, new)
                if t3 != t:
                    for r in list(p.runs)[1:]:
                        r._r.getparent().remove(r._r)
                    if p.runs:
                        p.runs[0].text = t3
                    else:
                        p.add_run(t3)
                    n_fix += 1
log.append("so muc sua: " + str(n_fix))
d.save(F)

# ---------- refill danh muc hinh + bang ----------
d2 = Document(F)
tab_list, seen_t = [], set()
fig_list, seen_f = [], set()
started = False
for p in d2.paragraphs:
    t = p.text.strip()
    if t.startswith("TÓM TẮT"):
        started = True
        continue
    if started:
        m = re.match(r"^Bảng \d+\.\d+\.", t)
        if m and t not in seen_t:
            seen_t.add(t); tab_list.append(t)
        m2 = re.match(r"^Hình \d+\.", t)
        if m2 and t not in seen_f:
            seen_f.add(t); fig_list.append(t)


def refill(heading_prefix, lines):
    for p in d2.paragraphs:
        if p.text.strip().startswith(heading_prefix) and p.style and p.style.name.lower().startswith("heading"):
            for s in lines:
                np = p.insert_paragraph_before("", style=None)
                rn = np.add_run("  " + s)
                rn.font.highlight_color = WD_COLOR_INDEX.YELLOW
            return len(lines)
    return 0

# don dep dong cu (neu co) trong danh muc
for p in list(d2.paragraphs):
    if p.text.strip().startswith("  Bảng ") or p.text.strip().startswith("  Hình "):
        p._p.getparent().remove(p._p)

n1 = refill("DANH MỤC BẢNG", tab_list)
n2 = refill("DANH MỤC HÌNH", fig_list)
log.append("danh muc: bang " + str(n1) + " / hinh " + str(n2))
d2.save(F)
print("\n".join("OK " + s for s in log))