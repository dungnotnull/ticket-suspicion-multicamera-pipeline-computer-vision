# -*- coding: utf-8 -*-
"""Fix batch 3: doi so nhom gop 4.7 -> 4.8 (tram vi Chương 4 da co 4.7 Thảo luận),
sua cap tieu de 4.3.1-4.3.8 (Heading 2 -> Heading 3)."""
import re
from docx import Document

F = r"D:\hoiancomputervision\ticket_suspicion_project\Phat_hien_nghi_van_HoiAn_V3_optimized.docx"
d = Document(F)
paras = list(d.paragraphs)

band_lo = band_hi = None
for i, p in enumerate(paras):
    t = p.text.strip()
    if t.startswith("4.7. HỆ THỐNG ĐÁNH GIÁ CHUẨN"):
        band_lo = i
    if t.startswith("CHƯƠNG 5."):
        band_hi = i
        break
print("band:", band_lo, band_hi)
n_band = n_ref = 0
for i, p in enumerate(paras):
    t = p.text
    t2 = t
    if band_lo is not None and band_hi is not None and band_lo <= i < band_hi:
        t2 = t2.replace("4.7.", "4.8.").replace("mục 4.7", "mục 4.8")
        if t2 != t:
            # giu format: ghi de run dau, xoa run con lai
            for r in list(p.runs)[1:]:
                r._r.getparent().remove(r._r)
            if p.runs:
                p.runs[0].text = t2
            else:
                p.add_run(t2)
            n_band += 1
    else:
        t2 = t2.replace("mục 4.7", "mục 4.8").replace("–4.7.", "–4.8.")
        if t2 != t:
            for r in list(p.runs)[1:]:
                r._r.getparent().remove(r._r)
            if p.runs:
                p.runs[0].text = t2
            else:
                p.add_run(t2)
            n_ref += 1

# sua cap tieu de 4.3.x
fixed_lvl = 0
for p in paras:
    t = p.text.strip()
    if re.match(r"^4\.3\.(1[0-9]?|[1-9])\. ", t) and p.style and p.style.name == "Heading 2":
        p.style = d.styles["Heading 3"]
        fixed_lvl += 1

d.save(F)
print(f"band replaced: {n_band} | outside refs: {n_ref} | 4.3.x Heading3: {fixed_lvl}")

# verify
d2 = Document(F)
h47 = [p.text.strip()[:40] for p in d2.paragraphs if p.text.strip().startswith("4.7.") and p.style.name.lower().startswith("heading")]
h48 = [p.text.strip()[:40] for p in d2.paragraphs if p.text.strip().startswith("4.8.") and p.style.name.lower().startswith("heading")]
print("4.7 headings:", h47)
print("4.8 headings:", len(h48), h48[0], "...", h48[-1])
txt = chr(10).join(p.text for p in d2.paragraphs)
print("residue 4B:", txt.count("4B"), "| so muc 4.8 trong 4.7 band:", len(h48))