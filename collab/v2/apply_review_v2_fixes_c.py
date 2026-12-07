# -*- coding: utf-8 -*-
"""PHASE 2A — review v2: tai lieu tham khao, bo so thap nhat, mo ta Huang, tham so,
nguon evidence, MOT20, giọng văn (2.5.3/4.6/3.2), 'đề án'->'luận văn'."""
from docx import Document
from docx.enum.text import WD_COLOR_INDEX

ROOT = r"D:\hoiancomputervision\ticket_suspicion_project"
F = ROOT + r"\Phat_hien_nghi_van_HoiAn_V3_optimized.docx"
d = Document(F)
log = []


def set_para(p, text, hl=True):
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    rn = p.add_run(text)
    if hl:
        rn.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return rn


def append_run(p, text):
    rn = p.add_run(" " + text)
    rn.font.highlight_color = WD_COLOR_INDEX.YELLOW


def replace_in(p, old, new):
    t = p.text
    if old in t:
        set_para(p, t.replace(old, new))
        return True
    return False


def get_para(needle):
    for p in d.paragraphs:
        if needle in p.text:
            return p
    return None


def next_para(p):
    paras = list(d.paragraphs)
    i = paras.index(p)
    return paras[i + 1] if i + 1 < len(paras) else None


# ---------- 1. TAI LIEU: Huang + bo sung + NĐ13/GDPR ----------
huang = get_para("Video-based fare evasion detection at metro gates")
if huang is not None:
    set_para(huang,
             "Huang, S., và cộng sự. (2022). A detection method of individual fare evasion behaviours "
             "on metros based on skeleton sequence and time series. Information Sciences, 589, 62–79.")
    log.append("Huang citation fixed")

h2115 = get_para("2.11.5.")
if h2115 is not None:
    new = replace_in(h2115,
        "Huang và cộng sự (2022) nghiên cứu phát hiện trốn vé dựa trên video tại cổng metro, trong đó",
        "Huang và cộng sự (2022) nghiên cứu phát hiện hành vi trốn vé cá nhân tại cổng metro theo "
        "cách tiếp cận nhận dạng tư thế: khung xương người được trích bằng OpenPose, sau đó rừng "
        "ngẫu nhiên kết hợp chuỗi thời gian được dùng để nhận diện các hành vi cụ thể (nhảy qua, cúi "
        "chui qua cổng). Cần lưu ý phạm vi: đây là bài toán nhận dạng action ở cổng soát có rào chắn; ")
    if new:
        log.append("2.11.5 Huang description fixed")

nd13 = get_para("Nghị định số 13/2023/NĐ-CP")
if nd13 is not None:
    append_run(nd13, "(bối cảnh; đã hết hiệu lực từ 01/01/2026 theo Nghị định số 356/2025/NĐ-CP).")
    # them Luat 91 + ND 356 sau doan nay
    import copy
    from docx.oxml.ns import qn
    for txt in [
        "Luật Bảo vệ dữ liệu cá nhân. (2025). Luật số 91/2025/QH15 (hiệu lực từ 01/01/2026). QH15.",
        "Chính phủ Việt Nam. (2025). Nghị định số 356/2025/NĐ-CP quy định chi tiết một số điều của "
        "Luật Bảo vệ dữ liệu cá nhân (hiệu lực từ 31/12/2025, thay thế Nghị định 13/2023/NĐ-CP).",
    ]:
        np = copy.deepcopy(nd13._p)
        nd13._p.addnext(np)
        set_para_from_xml = None
        # gan chuoi moi vao doan vua chen
        from docx.text.paragraph import Paragraph
        pnew = Paragraph(np, nd13._p.getparent())
        set_para(pnew, txt)
        nd13 = pnew
    log.append("Luat 91 + ND 356 inserted after ND13")

gdpr = get_para("Regulation (EU) 2016/679")
if gdpr is not None:
    gdpr._p.getparent().remove(gdpr._p)
    log.append("GDPR removed (khong su dung lam can cu)")

# bo sung cac muc con thieu, chen theo vi tri bang chu cai:
ins_after = {
    "He, S., Luo, H.": [
        "Jocher, G., Chaurasia, A., & Qiu, J. (2023). Ultralytics YOLO (version 8.0.0) [Computer "
        "software]. https://github.com/ultralytics/ultralytics",
    ],
    "Karim, N.": [
        "Kuhn, H. W. (1955). The Hungarian method for the assignment problem. Naval Research "
        "Logistics Quarterly, 2, 83–97.",
    ],
    "Luo, H., Jiang, W.": [
        "Milan, A., Leal-Taixé, L., Reid, I., Roth, S., & Schindler, K. (2016). MOT16: A benchmark "
        "for multi-object tracking. arXiv preprint arXiv:1603.00831.",
        "Milan, A., Schindler, K., & Dick, A. R. (2016). Performance measures and a data set for "
        "multi-target, multi-camera tracking. In European Conference on Computer Vision (ECCV).",
        "Wojke, N., Bewley, A., & Paulus, D. (2017). Simple online and realtime tracking with a "
        "deep association metric. In IEEE International Conference on Image Processing (ICIP).",
        "Zhang, Y., Sun, P., Liu, Y., Eskeland, D., Lu, X., Li, D., & Wang, J. (2022). ByteTrack: "
        "Multi-object tracking by associating every detection box. In European Conference on "
        "Computer Vision (ECCV).",
        "Zhou, K., Yang, Y., Cavallaro, A., & Xiang, T. (2019). Omni-scale feature learning for "
        "person re-identification. In IEEE/CVF International Conference on Computer Vision (ICCV).",
    ],
}
import copy
from docx.text.paragraph import Paragraph
for needle, entries in ins_after.items():
    anchor = get_para(needle)
    if anchor is None:
        log.append("MISS ref anchor: " + needle)
        continue
    cur = anchor
    for txt in entries:
        np_e = copy.deepcopy(cur._p)
        cur._p.addnext(np_e)
        pnew = Paragraph(np_e, cur._p.getparent())
        set_para(pnew, txt)
        cur = pnew
    log.append("refs inserted for " + needle[:12])

# ---------- 2. Mo ta nguon evidence thuc te (4.2.3) ----------
p = get_para("Trong mô phỏng, các sequence MOT17 được dùng làm nguồn dữ liệu camera lối vào")
if p is not None:
    append_run(p, (
        "Nguồn bằng chứng vé trong triển khai thật (làm rõ theo review vòng 2): (i) camera quầy vé "
        "kết hợp máy soát vé mã QR/tem; (ii) hệ thống bán vé online gán mã nhóm cho khách đoàn; "
        "(iii) nhật ký giao dịch/lượt soát vé. Tín hiệu bằng chứng tiếp nhận qua API/log, KHÔNG "
        "đoán từ camera một mình. Các tình huống mua vé online hoặc mua hộ vì vậy có thể được đánh "
        "dấu có-vé từ log bán vé, giảm cảnh báo sai."))
    log.append("evidence sources clarified")

# ---------- 3. Ghi chu do nhay he so & cua so thoi gian (Chuong 3) ----------
p = get_para("Trong phạm vi đề án, công thức này có thể được thiết kế rule-based")
if p is not None:
    append_run(p, (
        "Ghi chú rõ theo review vòng 2: hệ số 0.25/0.30/0.20/0.10/0.15 là TRỌNG SỐ KHỞI TẠO theo "
        "thiết kế nghiệp vụ (chưa có phân tích độ nhạy); cửa sổ thời gian 30–600 giây và thời gian "
        "dừng 5–15 giây cũng là tham số khởi tạo chưa dựa trên khảo sát hiện trường. Cả hai nhóm "
        "tham số cần phân tích độ nhạy và hiệu chỉnh bằng dữ liệu vận hành khi chuyển sang dữ liệu "
        "thật (kế hoạch ở mục 3.15.4)."))
    log.append("weights sensitivity note")

# ---------- 4. 4.6.3 lam ro bang ablation ----------
p = get_para("Cần nhấn mạnh rằng feature ablation")
if p is not None:
    append_run(p, (
        "Làm rõ theo review vòng 2: dòng 'full' của bảng ablation nguồn thông tin = cấu hình yêu cầu "
        "CHUỖI BẰNG CHỨNG ĐẦY ĐỦ (liên kết Re-ID tin cậy + tín hiệu vùng vé + ràng buộc thời gian "
        "đồng thời), khác với cấu hình chấm điểm chính của lần chạy 4.3.8 (đó là lý do hai bảng nêu "
        "số khác nhau: 145/15/204 tại 4.3.8 đối với 0/219/145 của bảng ablation này). Khi bỏ Re-ID, "
        "mọi tracklet được chấm điểm theo tín hiệu mô phỏng, không còn trạng thái 'từ chối kết "
        "luận', nên 219 tracklet có bằng chứng rơi vào watchlist và 145 vào HIGH — tương đương "
        "baseline thuần ngưỡng."))
    log.append("4.6.3 clarified")

# ---------- 5. 4.6 giong van 'theo khuyen nghi...' ----------
p = get_para("Theo khuyến nghị về phương pháp nghiên cứu")
if p is not None:
    t = p.text
    set_para(p, t.replace(
        "Theo khuyến nghị về phương pháp nghiên cứu, nghiên cứu bổ sung loại ablation đúng nghĩa",
        "Do đó, ngoài phân tích độ nhạy tham số, phần thực nghiệm bổ sung thêm một dạng ablation "
        "đúng nghĩa").replace("nghiên cứu bổ sung loại ablation đúng nghĩa",
        "phần thực nghiệm bổ sung một dạng ablation đúng nghĩa"))
    log.append("4.6 draft note rewritten")

# ---------- 6. 2.5.3 'trước 2020' note (neu co) ----------
p = get_para("lý do giữ lại tài liệu trước 2020")
if p is not None:
    replace_in(p, "Khi sử dụng các mô hình này, đề tài cần nêu rõ lý do giữ lại tài liệu trước 2020",
                "Khi sử dụng các mô hình này, đề tài chỉ dẫn các tài liệu nền tảng còn giá trị khoa học")
    log.append("2.5.3 note cleaned")
else:
    log.append("2.5.3 note khong tim thay (bo qua)")

# ---------- 7. 3.2 tieu de ----------
p = get_heading_stub = None
pp = None
for q in d.paragraphs:
    if q.text.strip().startswith("3.2. Định hướng nghiên cứu Problem-solver"):
        pp = q
        break
if pp is not None:
    set_para(pp, "3.2. Định hướng nghiên cứu theo tiếp cận giải bài toán (problem-solving approach)")
    log.append("3.2 title renamed")

# ---------- 8. 'đề án' -> 'luận văn' ----------
n_sw = 0
for q in list(d.paragraphs):
    t = q.text
    if "đề án" in t or "Đề án" in t:
        t2 = t.replace("đề án", "luận văn").replace("Đề án", "Luận văn")
        set_para(q, t2)
        n_sw += 1
log.append(f"de_an -> luan_van: {n_sw}")

# ---------- 9. MOT20: sua cac cau khang dinh 'sử dụng' ----------
p = get_para("Đề tài sử dụng các dataset công khai cho từng thành phần")
if p is not None:
    replace_in(p,
        "Đề tài sử dụng các dataset công khai cho từng thành phần như MOT20 cho tracking, Market-1501 hoặc MSMT17 cho Re-ID,",
        "Đề tài sử dụng dữ liệu công khai như sau: MOT17 (bảy chuỗi huấn luyện) cho tracking; "
        "Market-1501 và MSMT17 được nhắc dành cho đánh giá Re-ID ở bước tiếp theo, chưa thực hiện "
        "trong phạm vi hiện tại;")
    log.append("1.x MOT20 usage fixed")
p = get_para("Đề tài sử dụng MOT20 hoặc các benchmark MOT phù hợp")
if p is not None:
    replace_in(p, "Đề tài sử dụng MOT20 hoặc các benchmark MOT phù hợp",
               "Đề tài sử dụng bảy chuỗi huấn luyện của MOT17; các benchmark MOT khác (MOT20) được "
               "nhắc như khả năng mở rộng")
    log.append("1.x MOT20 (2) fixed")

d.save(F)
for s in log:
    print("OK " + s)