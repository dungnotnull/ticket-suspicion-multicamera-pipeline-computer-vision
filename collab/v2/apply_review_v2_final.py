# -*- coding: utf-8 -*-
"""PHASE 2-FINAL: (1) rua cap chuan trung lap; (2) cap chuan 1 lan/thu tu chuong;
(3) danh muc; (4) thap phan; (5) font; (6) report 587. Idempotent."""
import re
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

# ---------- (1) CLEANUP cap chuan trung lap ----------
children = list(body)
seen_h48 = set()
removed = 0
for child in children:
    if child.tag != W + "p":
        continue
    t = "".join(e.text or "" for e in child.iter(W + "t")).strip()
    if re.match(r"^Bảng \d", t) or re.match(r"^Hình \d", t) or t.startswith("  Bảng ") or t.startswith("  Hình "):
        if t.startswith("Hình 4.8."):
            if t not in seen_h48:
                seen_h48.add(t)
                continue  # giu ban dau tien cua 6 caption hinh chinh thuc
        if t.startswith("  Bảng ") or t.startswith("  Hình "):
            if t in ("",) or True:
                pass
        child.getparent().remove(child)
        removed += 1
log.append(f"cleanup removed: {removed} (giu {len(seen_h48)} caption 4.8)")

# ---------- (2) CAP CHUAN 1 LAN ----------
def make_par(text, italic=True):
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

chap = 0
seq_tab = {}
seq_fig = {}
children = list(body)
prev_text = ""
tab_caps, fig_caps = [], []
for i, child in enumerate(children):
    if child.tag == W + "p":
        p = Paragraph(child, body)
        t = p.text.strip()
        if t.startswith("CHƯƠNG "):
            try:
                chap = int(t.split()[1].rstrip("."))
            except Exception:
                pass
        h_drawing = len(child.findall(".//" + W + "drawing")) > 0
        if h_drawing:
            nxt = children[i + 1] if i + 1 < len(children) else None
            next_txt = ""
            if nxt is not None and nxt.tag == W + "p":
                next_txt = "".join(e.text or "" for e in nxt.iter(W + "t")).strip()
            if not (next_txt.startswith("Hình 4.8.") or re.match(r"^Hình \d+\.\d+", next_txt)):
                seq_fig[chap] = seq_fig.get(chap, 0) + 1
                num = f"Hình {chap}.{seq_fig[chap]}"
                desc = prev_text[:140].strip() or "hình minh hoạ pipeline"
                el = make_par(f"{num}. {desc}")
                if nxt is not None:
                    nxt.addprevious(el)
                else:
                    body.append(el)
                fig_caps.append(f"{num}. {desc}")
        if t:
            prev_text = t
    elif child.tag == W + "tbl":
        tb = Table(child, body)
        seq_tab[chap] = seq_tab.get(chap, 0) + 1
        num = f"Bảng {chap}.{seq_tab[chap]}"
        desc = prev_text[:140].strip() or "bảng số liệu kết quả"
        el = make_par(f"{num}. {desc}")
        child.addprevious(el)
        tab_caps.append(f"{num}. {desc}")

log.append(f"captions: {len(tab_caps)} bảng / {len(fig_caps)} hình mới")

# ---------- (3) DANH MUC (chi doan 'Bảng '/'Hình ' sau khi cap 1 lan) ----------
tab_list = [p.text.strip() for p in d.paragraphs if p.text.strip().startswith("Bảng ") and re.match(r"^Bảng \d", p.text.strip())]
fig_list = [p.text.strip() for p in d.paragraphs if p.text.strip().startswith("Hình ") and re.match(r"^Hình \d+\.\d+", p.text.strip())]


def fill_list(heading_prefix, lines):
    for p in d.paragraphs:
        if p.text.strip().startswith(heading_prefix) and p.style and p.style.name.lower().startswith("heading"):
            np = None
            for s in lines:
                np = p.insert_paragraph_before("", style=None)
                rn = np.add_run("  " + s)
                rn.font.highlight_color = WD_COLOR_INDEX.YELLOW
            return len(lines)
    return 0

# dan muc chi chen lan dau: kiem tra doan sau heading co dong da co chua
def already_filled(heading_prefix):
    for i, p in enumerate(d.paragraphs):
        if p.text.strip().startswith(heading_prefix) and p.style and p.style.name.lower().startswith("heading"):
            nxt = d.paragraphs[i + 1]
            return nxt.text.strip().startswith("  ")
    return False

if not already_filled("DANH MỤC BẢNG"):
    log.append(f"danh muc bang: {fill_list('DANH MỤC BẢNG', tab_list)}")
if not already_filled("DANH MỤC HÌNH"):
    log.append(f"danh muc hinh: {fill_list('DANH MỤC HÌNH', fig_list)}")

# ---------- (4) THAP PHAN: token map an toan ----------
tokens = [
    ("0.9127", "0,9127"), ("0.4500", "0,4500"), ("0.5875", "0,5875"), ("0.3996", "0,3996"), ("0.5794", "0,5794"),
    ("0.3625", "0,3625"), ("0.4052", "0,4052"), ("0.4267", "0,4267"), ("0.4897", "0,4897"), ("0.6716", "0,6716"), ("0.7996", "0,7996"),
    ("0.4118", "0,4118"), ("0.3608", "0,3608"), ("0.4731", "0,4731"), ("0.7900", "0,7900"), ("0.8462", "0,8462"),
    ("0.3483", "0,3483"), ("0.4741", "0,4741"), ("0.8055", "0,8055"), ("0.8514", "0,8514"),
    ("0.8868", "0,8868"), ("0.4208", "0,4208"), ("0.5490", "0,5490"), ("0.3612", "0,3612"), ("0.4309", "0,4309"),
    ("0.8979", "0,8979"), ("0.3615", "0,3615"), ("0.5156", "0,5156"), ("0.3193", "0,3193"), ("0.4246", "0,4246"),
    ("0.9283", "0,9283"), ("0.4211", "0,4211"), ("0.7696", "0,7696"), ("0.5818", "0,5818"), ("0.6523", "0,6523"), ("0.3939", "0,3939"), ("0.5264", "0,5264"),
    ("0.9196", "0,9196"), ("0.5900", "0,5900"), ("0.7163", "0,7163"), ("0.5343", "0,5343"), ("0.6134", "0,6134"),
    ("0.9139", "0,9139"), ("0.4588", "0,4588"), ("0.5950", "0,5950"), ("0.4087", "0,4087"), ("0.5204", "0,5204"),
    ("0.9249", "0,9249"), ("0.5814", "0,5814"), ("0.7126", "0,7126"), ("0.5313", "0,5313"), ("0.6094", "0,6094"),
    ("0.9142", "0,9142"), ("0.5985", "0,5985"), ("0.7200", "0,7200"), ("0.5373", "0,5373"), ("0.6174", "0,6174"),
    ("0.8863", "0,8863"), ("0.4248", "0,4248"), ("0.5524", "0,5524"), ("0.3643", "0,3643"), ("0.4622", "0,4622"),
    ("0.8169", "0,8169"), ("0.5478", "0,5478"), ("0.6423", "0,6423"), ("0.4128", "0,4128"), ("0.5263", "0,5263"),
    ("0.8973", "0,8973"), ("0.4693", "0,4693"), ("0.6021", "0,6021"), ("0.4071", "0,4071"), ("0.5014", "0,5014"),
    ("0.9609", "0,9609"), ("0.2810", "0,2810"), ("0.4103", "0,4103"), ("0.2679", "0,2679"), ("0.3550", "0,3550"),
    ("0.848", "0,848"), ("0.969", "0,969"), ("0.240", "0,240"), ("0.639", "0,639"),
    ("0.8922", "0,8922"), ("0.7806", "0,7806"), ("0.7085", "0,7085"), ("0.913", "0,913"), ("0.928", "0,928"),
    ("0.888", "0,888"), ("0.424", "0,424"), ("0.858", "0,858"), ("0.616", "0,616"), ("0.909", "0,909"),
    ("0.832", "0,832"), ("0.817", "0,817"), ("0.501", "0,501"), ("0.494", "0,494"), ("0.5011", "0,5011"), ("0.4941", "0,4941"),
    ("0.742", "0,742"), ("0.722", "0,722"), ("0.640", "0,640"), ("0.147", "0,147"), ("0.665", "0,665"),
    ("0.23", "0,23"), ("0.28", "0,28"),
    ("0.91", "0,91"), ("0.92", "0,92"), ("0.90", "0,90"), ("0.93", "0,93"), ("0.96", "0,96"),
    ("0.71", "0,71"), ("0.55", "0,55"), ("0.50", "0,50"), ("0.60", "0,60"), ("0.70", "0,70"),
    ("0.40", "0,40"), ("0.35", "0,35"), ("0.25", "0,25"), ("0.30", "0,30"), ("0.20", "0,20"), ("0.10", "0,10"), ("0.15", "0,15"),
    ("13.1", "13,1"), ("12.1", "12,1"), ("12.6", "12,6"), ("18.6", "18,6"), ("9.2", "9,2"), ("6.1", "6,1"),
    ("3.9", "3,9"), ("3.8", "3,8"), ("3.5", "3,5"), ("15.5", "15,5"), ("45.3", "45,3"), ("42.3", "42,3"), ("17.2", "17,2"),
    ("11.2M", "11,2M"), ("3.2M", "3,2M"), ("1.41", "1,41"), ("1.42", "1,42"), ("1.32", "1,32"), ("0.67", "0,67"),
    ("10,000", "10.000"),
]
tokens.sort(key=lambda x: -len(x[0]))


def sweep_text(t):
    for old, new in tokens:
        if old in t:
            t = t.replace(old, new)
    return t

n_dec = 0
for p in d.paragraphs:
    t = p.text
    t2 = sweep_text(t)
    if t2 != t:
        setp = None
        for r in list(p.runs)[1:]:
            r._r.getparent().remove(r._r)
        if p.runs:
            p.runs[0].text = t2
        else:
            p.add_run(t2)
        n_dec += 1
for tb in d.tables:
    for row in tb.rows:
        for c in row.cells:
            for p in c.paragraphs:
                t = p.text
                t2 = sweep_text(t)
                if t2 != t:
                    for r in list(p.runs)[1:]:
                        r._r.getparent().remove(r._r)
                    if p.runs:
                        p.runs[0].text = t2
                    else:
                        p.add_run(t2)
                    n_dec += 1
log.append("thap phan: " + str(n_dec) + " doan")

# ---------- (5) FONT TNR + eastAsia, co nho <10pt -> 12pt ----------
n_font = 0
from docx.text.run import Run
for p in d.paragraphs:
    if p.style and p.style.name.lower().startswith("heading"):
        continue
    for r in p.runs:
        try:
            r.font.name = "Times New Roman"
            rPr = r._r.get_or_add_rPr()
            rf = rPr.find(qn("w:rFonts"))
            if rf is None:
                rf = OxmlElement("w:rFonts"); rPr.append(rf)
            rf.set(qn("w:eastAsia"), "Times New Roman")
            if r.font.size is not None and r.font.size < Pt(10):
                r.font.size = Pt(12)
            n_font += 1
        except Exception:
            pass
log.append(f"font: {n_font} run")

d.save(F)
print("\n".join("OK " + s for s in log))