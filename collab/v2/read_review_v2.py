# -*- coding: utf-8 -*-
"""Doc toan bo nhan xet v2: noi dung + comment + tracked changes + ban ve."""
import zipfile
from lxml import etree

P = r"D:\hoiancomputervision\ticket_suspicion_project\review_giang_vien\nhan_xet_Dung_v2.docx"

z = zipfile.ZipFile(P)
print("== parts ==")
for n in z.namelist():
    if n.endswith(".xml") and ("word/" in n):
        print("  ", n)

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
}

print("\n== BODY PARAGRAPHS ==")
xml = z.read("word/document.xml")
root = etree.fromstring(xml)
body = root.find("w:body", NS)
for p in body.iter("{%s}p" % NS["w"]):
    text = "".join(t.text or "" for t in p.iter("{%s}t" % NS["w"]))
    ins = len(p.findall(".//w:ins", NS))
    dele = len(p.findall(".//delText", NS))
    if text.strip() or ins or dele:
        tag = ""
        if ins:
            tag += f"[ins x{ins}] "
        if dele:
            tag += f"[del x{dele}] "
        print(tag + text.strip())

print("\n== COMMENTS ==")
try:
    cx = z.read("word/comments.xml")
    croot = etree.fromstring(cx)
    for c in croot.findall("w:comment", NS):
        cid = c.get("{%s}id" % NS["w"])
        author = c.get("{%s}author" % NS["w"])
        date = c.get("{%s}date" % NS["w"])
        text = "".join(t.text or "" for t in c.iter("{%s}t" % NS["w"]))
        print(f"[{cid}] ({author} {date}) {text.strip()}")
    # comment anchor context (doan bi comment trong document)
    print("\n== COMMENT ANCHOR CONTEXT ==")
    starts = {e.get("{%s}id" % NS["w"]): e for e in body.iter("{%s}commentRangeStart" % NS["w"])}
    ends = {e.get("{%s}id" % NS["w"]): e for e in body.iter("{%s}commentRangeEnd" % NS["w"])}
    for cid, st in starts.items():
        parent_p = st.getparent()
        while parent_p is not None and not parent_p.tag.endswith("}p"):
            parent_p = parent_p.getparent()
        ctx = "".join(t.text or "" for t in parent_p.iter("{%s}t" % NS["w"]))[:220] if parent_p is not None else "?"
        print(f"[comment {cid}] tren: {ctx}")
except KeyError:
    print("(khong co comments.xml)")
