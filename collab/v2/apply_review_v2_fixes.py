# -*- coding: utf-8 -*-
"""APPLY REVIEW V2 (Thầy Huy, 03/12/2026) — vòng sửa lần 2, giai đoạn 1.
Phạm vi vòng này (khớp với chỉ dẫn 'xong 2 việc đầu gửi lại'):
 T1a: Gộp CHƯƠNG 4B vào Chương 4 (4.7.x), thống nhất trỏ chiếu.
 T1b: Dọn mâu thuẫn số & câu tuyệt đối trong chương bổ sung (số GT tổng, mật độ GT,
      halves 2.659, HOTA +9.2 vs +4.3, trade-off vs V2, AUC same-camera,
      operating point khu khảo sát, 365->364, eff, pipeline-throughput note).
 T2: Định vị lại đề tài (research feasibility) trong Tóm tắt + 5.1; bổ sung mục
     Đóng góp (1.9) và mục Pháp lý/Đạo đức (2.13).
Giai đoạn 2 (viết lại Chương 3, tham chiếu H.2022, mục lục/danh mục bảng, phông v.v.)
sẽ làm ở vòng sau sau khi thầy xem lại."""
import pandas as pd
from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.shared import Pt

ROOT = r"D:\hoiancomputervision\ticket_suspicion_project"
F = ROOT + r"\Phat_hien_nghi_van_HoiAn_V3_optimized.docx"

# --- số thật để nạp vào các câu sửa ---
met = pd.read_csv(ROOT + r"\collab\v2\metrics_v2s_cut055_edge.csv")
met.columns = [c.strip() for c in met.columns]
pv = met[(met["sequence"].str.strip() != "Average") & (met["sequence"].str.strip() != "Pooled")]
pmin, pmax = float(pv["precision"].min()), float(pv["precision"].max())
rmin, rmax = float(pv["recall"].min()), float(pv["recall"].max())
print(f"per-seq champion P [{pmin:.3f},{pmax:.3f}] R [{rmin:.3f},{rmax:.3f}]")

doc = Document(F)
log = []


def get_anchor(prefix):
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith(prefix):
            return p
    return None


def set_para(p, text, highlight=True):
    """Thay toan bo noi dung 1 doan thanh 1 run moi (danh dau vang = thay doi vong 2)."""
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    rn = p.add_run(text)
    if highlight:
        rn.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return rn


def replace_in_para(p, old, new):
    t = p.text
    if old in t:
        return set_para(p, t.replace(old, new))
    return False


def append_run(p, text):
    rn = p.add_run(" " + text)
    rn.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return rn


def insert_block(anchor_p, blocks):
    """blocks: list of (styleName|None, text, heading-level or None) — chen TRUOC anchor theo thu tu."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    first = True
    for style, text, align in blocks:
        np = anchor_p.insert_paragraph_before("", style=style)
        r = np.add_run(text)
        r.font.highlight_color = WD_COLOR_INDEX.YELLOW
        if align == "center":
            np.alignment = WD_ALIGN_PARAGRAPH.CENTER
        first = False


def get_para(needle):
    """Tim doan CHUA chuoi needle (contains, khoan trang/dau gach don khac nhau khong anh huong)."""
    for p in doc.paragraphs:
        if needle in p.text:
            return p
    return None


def get_heading(prefix):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix) and p.style and p.style.name.lower().startswith("heading"):
            return p
    return None


# ---------- T1b.1: 4B.1 rewrite ----------
p = get_para("precision 0.887")
new41 = (
    "CÓ — so với baseline v8n, precision 0.887 (macro-average 7 sequence) đã được nâng lên 0.913, "
    "và 0.928 theo phép gộp pooled (hai phép gộp khác nhau: macro coi mọi sequence bằng nhau, "
    "pooled trọng số theo khối lượng GT; MOT17-04 chiếm 42.3% GT nên hai góc nhìn không bằng nhau). "
    "So với baseline, recall đồng thời tăng 0.421 lên 0.450 (macro; pooled 0.362 → 0.421), F1 +3.9 điểm "
    "(0.549 → 0.588), MOTA +3.8 (0.361 → 0.400), IDF1 +6.1 (0.431 → 0.492), ID-switch giảm 18.6 ca "
    "(54.9 → 36.3). Cần nêu rõ bản chất đánh đổi: so với cấu hình V2-full chưa lọc (P 0.7696), điểm "
    "khuyến nghị chỉ trả precision cao hơn bằng mức recall giảm có chủ ý (0.5818 → 0.4500; F1 "
    "0.6523 → 0.5875; HOTA 0.4545 → 0.4052). So với baseline V1 ở HOTA, mức tăng là +4.3 điểm "
    "(0.3625 → 0.4052) — mức tăng nhỏ và chưa kèm khoảng dao động theo chuỗi; DetPr/AssPr cao hơn "
    "baseline một phần là hệ quả tự nhiên của việc lọc theo độ tin cậy cao. Mức độ cải thiện trên đây "
    "được xác định theo điểm vận hành khảo sát trên chính bảy chuỗi báo cáo (mục 4.7.4), chưa phải ước "
    "lượng tổng quát."
)
if set_para(p, new41):
    log.append("4B.1 rewritten")

# ---------- T1b.2: 4B.5 HOTA rewrite ----------
p = get_para("Ý nghĩa: HOTA +9.2")
new45 = (
    "Ý nghĩa: ở cấu hình V2-full, HOTA tăng +9.2 điểm so baseline (0.3625 → 0.4545); ở cấu hình được "
    "khuyến nghị (V3, cut 0.55 + edge 8px), HOTA tăng +4.3 điểm (0.3625 → 0.4052). Tại các điểm "
    "precision cao, DetPr và AssPr đều cao hơn baseline (0.8055/0.8514 so với 0.7610/0.8083); cần lưu ý "
    "một phần sự tăng này là hệ quả tự nhiên của việc lọc theo độ tin cậy cao. Quan trọng hơn: chất "
    "lượng precision được kiểm chứng bằng các thước đo thành phần của HOTA — không phải nhờ thay đổi "
    "ngưỡng IoU. (HOTA tính trên đúng bộ GT filter của đề án; HOTA dùng cho so sánh nội bộ giữa các "
    "cấu hình, chưa dùng để so sánh với bảng xếp hạng leaderboard vì khác quy tắc ignore-region.)"
)
if set_para(p, new45):
    log.append("4B.5 rewritten")

# ---------- T1b.3: 4B.4 append operating-point disclaimer ----------
p = get_para("Kết luận thực nghiệm quan trọng: ngưỡng conf")
append_run(p, (
    "Lưu ý phạm vi: các điểm vận hành trong mục này được khảo sát trên chính bảy chuỗi dùng để báo cáo "
    "(chưa có chuỗi riêng tách làm tập chọn tham số), do đó cần đọc là điểm vận hành khảo sát hơn là "
    "hiệu năng tổng quát; dao động theo chuỗi tại điểm khuyến nghị thuộc khoảng precision "
    f"[{pmin:.3f}, {pmax:.3f}] và recall [{rmin:.3f}, {rmax:.3f}]. Về chính sách edge-filter, sau phần "
    "review vòng 2 khuyến nghị điều chỉnh: áp bộ lọc biên 8px khi CHỌN CROP ĐẠI DIỆN cho bằng chứng "
    "minh hoạ; KHÔNG áp bộ lọc biên khi ĐẾM LƯỢT VÀO — người mới xuất hiện từ mép khung ở camera lối "
    "vào vẫn cần được đếm và theo dõi, tránh mất đúng lượt cần quan tâm."))
log.append("4B.4 disclaimer appended")

# ---------- T1b.4: 4B.6 append scope ----------
p = get_para("Thay thế thí nghiệm AUC tự mô phỏng")
new46 = replace_in_para(p, 
    "AUC 0.8922, AP 0.7806 — OSNet thực sự phân biệt tốt khi crop chất lượng.",
    "AUC 0.8922 và AP 0.7806 khi crop chất lượng. QUAN TRỌNG — phạm vi của phép thử: các cặp lấy trên "
    "CÙNG MỘT camera (cùng góc nhìn, cùng ánh sáng, cùng nền), nên số này đo khả năng phân biệt của "
    "embedding trong cùng góc quay, CHƯA đo được độ khó thật của việc tái nhận diện ĐA CAMERA (đổi góc "
    "nhìn, đổi ánh sáng, đổi nền giữa hai camera). Không thể từ đây kết luận 'khả năng chuyển giao "
    "tương đối tốt' giữa các camera; phép đánh giá chuyển giao cần Rank-1/mAP trên bộ dữ liệu "
    "Market-1501 hoặc MSMT17 (đặt trong lộ trình triển khai), hoặc dùng bộ đa camera có nhãn liên kết "
    "giữa camera.")
if new46:
    log.append("4B.6 scope fixed")

# ---------- T1b.5: 4B.10 halves correction ----------
p = get_para("Thiết lập: finetune từ trọng số COCO")
new410 = replace_in_para(p,
    "Thiết lập: finetune từ trọng số COCO pretrained trên 2,657 frame ĐẦU mỗi sequence (chiều A)",
    "Thiết lập: finetune từ trọng số COCO pretrained trên TỔNG 2.659 khung hình gồm NỬA ĐẦU của cả bảy "
    "chuỗi (mỗi chuỗi lấy mid=(seqLen+1)//2 khung đầu: 300/525/419/263/327/450/375 theo khung dài "
    "600/1050/837/525/654/900/750 — chiều A; chiều B đối xứng lấy nửa sau)")
if new410:
    log.append("4B.10 halves count fixed")
append_run(p, (
    "Caveat theo review vòng 2 (sửa lại tuyên bố cũ): hai nửa của một chuỗi vẫn cùng cảnh, cùng camera "
    "và nhiều người xuất hiện ở cả hai phía, nên protocol halves là đánh giá KHÔNG RÒ RỈ trong-domain "
    "chứ chưa phải tổng quát hóa sang cảnh mới. Hơn nữa, best.pt được chọn theo val trên nửa held và điểm cắt 0.40 được chọn để đạt P>=0.91 trên nửa đó, nên nửa held về bản chất là tập chọn "
    "mô hình/tham số, chưa phải tập kiểm tra độc lập. Các câu tuyệt đối như 'chống data leakage tuyệt "
    "đối', 'cải thiện là tổng quát hoá thật' đã được bỏ; hướng đúng nguyên tắc của mục 1.4.2 là tách "
    "theo chuỗi/ngày ghi hình và để riêng một vài chuỗi không dùng vào việc chọn gì cả."))

# ---------- T1b.6: 4B.11 conclusion fix ----------
p = get_para("Thực hiện 4 phép thử")
new411 = replace_in_para(p, "dấu eff overfit muộn mức nhẹ", "dấu hiệu overfit muộn, mức nhẹ")
if new411:
    log.append("4B.11 'eff' fixed")
new412 = replace_in_para(p,
    "Kết luận: overfitting được kiểm soát có kiểm chứng; cải thiện V4 là cải thiện tổng quát hoá thật.",
    "Kết luận: overfitting muộn có tồn tại nhưng được kiểm soát (chọn checkpoint theo đỉnh val); mức "
    "tăng V4 được đo trên nửa chưa dùng để huấn luyện. Do hai nửa cùng cảnh/camera và checkpoint được "
    "chọn theo nửa đó (xem caveat ở mục 4.7.10), mức tăng này nên đọc là tăng trong-domain, chưa phải "
    "chứng minh tổng quát hóa sang cảnh mới.")
if new412:
    log.append("4B.11 conclusion softened")

# ---------- T1b.7: 4B.12 throughput note ----------
p = get_para("Chạy scoring ở ticket_rate")
append_run(p, (
    "Theo phân loại của review vòng 2: nhóm thử nghiệm này thuộc phần KIỂM TRA LUỒNG XỬ LÝ (pipeline "
    "chạy thông, dữ liệu truyền đúng giữa các bước), không thuộc phần đo hiệu quả nghiệp vụ."))

# ---------- T1a: gộp CHƯƠNG 4B -> mục 4.7 ----------
H = get_heading("CHƯƠNG 4B.") or get_anchor("CHƯƠNG 4B.")
if H is not None:
    set_para(H, "4.7. HỆ THỐNG ĐÁNH GIÁ CHUẨN, TỐI ƯU HÓA ĐA PHIÊN BẢN VÀ FINETUNE HALVES")
    H.style = doc.styles["Heading 2"]
    log.append("CHUONG 4B -> 4.7")
order = ["4B.13", "4B.12", "4B.11", "4B.10", "4B.9", "4B.8", "4B.7", "4B.6", "4B.5", "4B.4", "4B.3", "4B.2", "4B.1"]
import re
n_ref = 0
for p in doc.paragraphs:
    if "4B." in p.text or "4B " in p.text or "Chương 4B" in p.text:
        t = p.text
        t2 = t
        for k in order:
            t2 = t2.replace("mục " + k, "mục 4.7." + str(int(k[3:]))).replace(k + ".", "4.7." + str(int(k[3:])) + ".").replace(k, "4.7." + str(int(k[3:])))
        t2 = t2.replace("Chương 4B", "mục 4.7").replace("chương 4B", "mục 4.7").replace("CHƯƠNG 4B", "mục 4.7")
        t2 = t2.replace("KẾT LUẬN mục 4.7", "KẾT LUẬN của mục 4.7")
        t2 = t2.replace("4.7.10.10", "4.7.10")
        if t2 != t:
            set_para(p, t2)
            n_ref += 1
log.append(f"4B references renumbered: {n_ref} paragraphs")

# ---------- T1b.8: 4.2.1 density sentence ----------
p = get_para("Các sequence có sự đa dạng đáng")
newden = replace_in_para(p,
    "Trong đó, MOT17-04 là cảnh đông nhất với trung bình 17,2 đối tượng/frame, trong khi MOT17-13 có mật độ thấp hơn với khoảng 4,0 đối tượng/frame.",
    "Theo NHÃN GỐC (bảng 4.2.1), MOT17-04 là cảnh đông nhất với khoảng 45.3 hộp nhãn/khung (47,557 hộp "
    "thuộc 1,049 khung), còn MOT17-13 ít nhất trong nhóm với khoảng 15.5 hộp nhãn/khung (11,642/750); "
    "số 17,2 và 4,0 trước đây nêu ở đoạn này là trung bình số PHÁT HIỆN của detector, không phải mật độ "
    "người thật, và đã được sửa để tránh làm nhẹ độ khó của cảnh.")
if newden:
    log.append("4.2.1 density corrected")
else:
    log.append("WARN: density sentence not found")

# ---------- T1b.9: table fixes (Tổng GT; imgsz; embedding 364) ----------
fixed_tot = fixed_img = fixed_emb = False
for t in doc.tables:
    for row in t.rows:
        cells = [c.text.strip() for c in row.cells]
        joined = " | ".join(cells)
        if ("Tổng" in cells[0] or "Tổng" == cells[0]) and "111.897" in joined:
            for c in row.cells:
                if "111.897" in c.text:
                    c.paragraphs[0].runs[0].text = "112.297"
                    c.paragraphs[0].runs[0].font.highlight_color = WD_COLOR_INDEX.YELLOW
                    fixed_tot = True
                if "5,293" in c.text or "5.293" in c.text:
                    c.paragraphs[0].runs[0].text = c.paragraphs[0].runs[0].text.replace("5,293", "5.316").replace("5.293", "5.316")
                    c.paragraphs[0].runs[0].font.highlight_color = WD_COLOR_INDEX.YELLOW
        if "image size 960" in joined:
            for c in row.cells:
                if "image size 960" in c.text:
                    r0 = c.paragraphs[0].runs[0]
                    r0.text = r0.text.replace("image size 960", "image size 960 (NB03 thực chạy ≈640 — lỗi đã sửa ở vòng tối ưu; cấu hình cuối dùng 1280)")
                    r0.font.highlight_color = WD_COLOR_INDEX.YELLOW
                    fixed_img = True
        if "365 × 512" in joined or "365 × 512" in c.text if False else False:
            pass
        for c in row.cells:
            if "365 × 512" in c.text:
                r0 = c.paragraphs[0].runs[0]
                r0.text = r0.text.replace("365 × 512", "364 × 512")
                r0.font.highlight_color = WD_COLOR_INDEX.YELLOW
                fixed_emb = True
            if "365 metadata records" in c.text:
                r0 = c.paragraphs[0].runs[0]
                r0.text = r0.text.replace("365 metadata records", "364 metadata records")
                r0.font.highlight_color = WD_COLOR_INDEX.YELLOW
                fixed_emb = True
log.append(f"tables: total_GT={fixed_tot}, imgsz={fixed_img}, embedding364={fixed_emb}")

# ---------- T1b.10: 4.3.6 clarification ----------
p = get_para("Giai đoạn liên kết đa camera tạo ra 218")
append_run(p, (
    "Làm rõ theo review vòng 2: số 218 là số CẠNH LIÊN KẾT giữa tracklet đã được ghép, còn số 219 là số "
    "tracklet mang bằng chứng vé — hai đại lượng khác bản chất của cùng tập tracklet, không phải hai "
    "cách đếm một đại lượng. Số hàng file embedding đã được kiểm tra lại và thống nhất bằng 364 "
    "(tracklet_embeddings.npy thực tế 364×512; bảng dưới đây đã sửa từ 365)."))

# ---------- T1b.11: 4.6.2 cross-note ----------
p = get_para("Kết quả cho thấy: (i) baseline thuần ngưỡng")
if p is None:
    p = get_para(lambda t: "0.55 là lựa chọn" in t or "0,55 là lựa chọn" in t)
if p is not None:
    append_run(p, (
        "Cập nhật sau vòng tối ưu (mục 4.7.6): khi đánh giá trên cặp crop thật, precision của ngưỡng 0.55 "
        "trên cặp khác người chỉ còn 0.28 — ngưỡng 0.55 ở cấu hình NB10 cần được hiểu trong điều kiện "
        "mô phỏng; cấu hình khuyến nghị đã dùng ngưỡng liên kết 0.71 hiệu chuẩn theo Youden."))
    log.append("4.6.2 cross-note appended")

# ---------- T2.1: Tóm tắt positioning ----------
H = get_anchor("CHƯƠNG 1.")
insert_block(H, [
    ("Heading 2", "Định vị nghiên cứu (cập nhật theo review vòng 2)", None),
    (None, "Đề tài được định vị là NGHIÊN CỨU KHẢ THI trên dữ liệu công khai: kiểm chứng tính khả thi "
           "kỹ thuật của kiến trúc pipeline trên tập huấn luyện MOT17 — nơi KHÔNG tồn tại nhãn mua vé "
           "hay camera quầy vé thật. Do đó: (a) mọi số liệu nhóm NHÓM B (tỷ lệ 60.2% có evidence, 145 "
           "cảnh báo HIGH, phân tích sweep workload) chỉ nhằm kiểm tra luồng xử lý chạy thông và dữ "
           "liệu truyền đúng giữa các bước, KHÔNG phải kết quả đo hiệu quả nghiệp vụ và đã được tách "
           "khỏi các câu kết quả chính trong tóm tắt và kết luận; (b) các chỉ số hiệu quả nghiệp vụ "
           "(độ chính xác cảnh báo, bao phủ cảnh báo, số cảnh báo sai/giờ, độ trễ cảnh báo, PR-AUC "
           "nêu ở 1.7.3/2.10.4) chưa được đo vì thiếu ground truth và được chuyển thành kế hoạch kiểm "
           "chứng cụ thể ở mục 3.15.4 (quay một tập nhỏ tại hiện trường, khoảng 196 sự kiện dương, hai "
           "người gán nhãn độc lập, tách theo ngày ghi hình); (c) nếu không bổ sung được dữ liệu "
           "thật/trong-khuôn-khổ thời gian, tên đề tài cần được hiệu chỉnh để phản ánh đúng phạm vi — "
           "gợi ý: 'Nghiên cứu khả thi pipeline hỗ trợ phát hiện nghi vấn chưa mua vé tại khu du lịch "
           "mở dựa trên theo dõi và tái nhận diện người trên dữ liệu công khai MOT17' (đề nghị giảng "
           "viên xác nhận phương án tên).", None),
    (None, "Về môi trường: toàn bộ thực nghiệm của vòng bổ sung (4.7) chạy trên GPU RTX 3050 Ti 4GB "
           "cục bộ, KHÔNG dùng Google Colab/Vast.ai như mô tả cũ ở mục 3.15.1 — mục này sẽ được viết "
           "lại ở giai đoạn 2 khớp với môi trường thực tế.", None),
])
log.append("tom tat positioning inserted")

# ---------- T2.2: 5.1 RQ framing fix ----------
p = get_para("Đối chiếu với ba câu hỏi nghiên cứu: RQ1")
append_run(p, (
    "Sửa theo review vòng 2: câu 'từ 145 cảnh báo cao xuống 0' không phải một kết quả cải thiện hiệu "
    "quả vì không có nhãn để biết tốt hay xấu — nó chỉ thể hiện thay đổi CƠ CHẾ sinh cảnh báo khi yêu "
    "cầu chuỗi bằng chứng đầy đủ; câu này được sửa thành mô tả cơ chế như trên. Đồng thời cách tường "
    "trình được chỉnh lại thành: RQ1/RQ2 mới trả lời được ở mức định tính/cơ chế trong môi trường mô "
    "phỏng; RQ3 mới được đánh giá gián tiếp; các phép đo định lượng cấp sự kiện chưa thực hiện được và "
    "nằm ở kế hoạch 3.15.4. Định vị tổng thể: nghiên cứu khả thi trên dữ liệu công khai."))
log.append("5.1 RQ framing fixed")

# ---------- T2.3: muc 1.9 Dong gop truoc CHUONG 2 ----------
H = get_anchor("CHƯƠNG 2.")
insert_block(H, [
    ("Heading 2", "1.9. Đóng góp chính của đề tài", None),
    (None, "1) Kiến trúc pipeline end-to-end đa camera hướng human-in-the-loop: phát hiện — theo "
           "vết — tracklet/crop — Re-ID (OSNet) — liên kết định danh toàn cục — hành trình 5 trạng thái "
           "— scoring — cảnh báo kèm bằng chứng; kèm nguyên tắc 'từ chối kết luận khi thiếu bằng chứng' "
           "(uncertain_insufficient_evidence) thay vì đoán bừa khi độ tin cậy Re-ID thấp.", None),
    (None, "2) Chuẩn hóa đánh giá: chuyển toàn bộ số liệu sang py-motmetrics 1.4.0 (CLEAR MOT, IDF1, "
           "ID-switch) và TrackEval (HOTA/DetA/AssA/DetPr/AssPr); GT filter thống nhất "
           "(class_id==1 & conf!=0, IoU 0.5); trình bày song song macro và pooled; đồng thời tự phát "
           "hiện và ghi nhận 5 lỗi của bộ đo bản đầu (imgsz không truyền xuống tracker, khóa liên kết "
           "trùng, MOTP gán cứng 0, IDF1/MOTA tự viết không chuẩn, NaN trong ablation).", None),
    (None, "3) Nghiên cứu tối ưu đa phiên bản có kiểm chứng (mục 4.7): quét detector/tracker/operating "
           "point (confidence cut, edge-filter margin, buffer, ngưỡng liên kết) với cả kết quả dương "
           "lẫn âm; chọn được cấu hình khuyến nghị duy nhất và bộ điểm vận hành P từ 0.90 đến 0.96.", None),
    (None, "4) Protocol finetune chống rò rỉ dữ liệu kiểu halves 2 chiều cùng bộ 4 phép thử đánh giá "
           "overfitting (halves, memorization probe, trajectory theo epoch với best.pt, đối chiếu "
           "like-for-like) — kết luận được nêu đúng phạm vi trong-domain (mục 4.7.10–4.7.11).", None),
    (None, "5) Hiệu chuẩn Re-ID bằng phép thử trên cặp crop thật (418 positive / 1,500 negative; AUC "
           "0.8922 — phạm vi same-camera, mục 4.7.6) dẫn tới tăng ngưỡng liên kết 0.55 → 0.71; và một "
           "quy trình tái lập hoàn chỉnh: scripts + bảng số sinh từ cùng tệp kết quả + audit 108/108 "
           "phép đối chiếu (collab/v2).", None),
])
log.append("1.9 contributions inserted")

# ---------- T2.4: muc 2.13 Phap ly & dao duc truoc CHUONG 3 ----------
H = get_anchor("CHƯƠNG 3.")
insert_block(H, [
    ("Heading 2", "2.13. Pháp lý, đạo đức và quyền riêng tư", None),
    (None, "2.13.1. Khung pháp lý hiện hành. Theo quy định số 91/2025/QH15 về bảo vệ dữ liệu cá nhân "
           "(hiệu lực từ 01/01/2026) và nghị định chi tiết số 356/2025/NĐ-CP (ban hành 31/12/2025, hiệu "
           "lực cùng ngày, thay thế Nghị định 13/2023/NĐ-CP), việc theo dõi một người qua nhiều camera "
           "bằng đặc trưng ngoại hình là xử lý dữ liệu cá nhân. Nhắc đến Nghị định 13/2023/NĐ-CP chỉ "
           "mang tính bối cảnh lịch sử vì văn bản này đã hết hiệu lực. Nếu đề cập GDPR thì chỉ dùng "
           "tham chiếu so sánh, không làm căn cứ xử lý trực tiếp cho hoạt động tại Việt Nam. Học viên "
           "cần tự đối chiếu điều khoản cụ thể trên công báo/cơ sở dữ liệu văn bản pháp luật quốc gia "
           "trước khi nộp bản cuối — mục này nêu khung các vấn đề cần phủ, chưa trích từng điều khoản "
           "nguyên văn.", None),
    (None, "2.13.2. Phân loại dữ liệu đề tài tạo ra. Ảnh cắt (representative crops) có thể chứa khuôn "
           "mặt và ghi nhận hành vi di chuyển — cần được xem là dữ liệu cá nhân, có khả năng là dữ liệu "
           "cá nhân nhạy cảm. Vector đặc trưng (embedding 512 chiều) không thể đảo ngược trực tiếp thành "
           "ảnh, nhưng vẫn có thể gắn kết với một cá nhân cụ thể, do đó nên xử lý với cùng cơ chế bảo vệ "
           "như dữ liệu cá nhân. Mã định danh toàn cục chỉ là mã tạm thời trong phạm vi hệ thống, không "
           "dùng nhận diện khuôn mặt hay gán với căn cước.", None),
    (None, "2.13.3. Bên kiểm soát dữ liệu và căn cứ xử lý (đề xuất). Đơn vị quản lý khu du lịch là bên "
           "kiểm soát dữ liệu; đề tài/bộ phận kỹ thuật là bên xử lý theo ủy quyền. Căn cứ xử lý dữ liệu "
           "cho mục tiêu phòng ngừa tổn thất cần được xây dựng theo khung của đơn vị quản lý (đồng ý, "
           "hoặc lợi ích hợp pháp tùy tình huống cụ thể được pháp luật hiện hành công nhận) và phải "
           "được thông báo công khai tại lối vào khu vực (biển báo khu vực camera giám sát, mục đích, "
           "thời gian lưu trữ, kênh liên hệ).", None),
    (None, "2.13.4. Lưu trữ, truy cập và xóa (đề xuất). Ảnh cắt và embedding chỉ dùng cho mục đích xếp "
           "hạng nghi vấn tại thời điểm diễn ra; lưu trữ tối đa 7–30 ngày (chốt theo quy định của đơn "
           "vị quản lý), sau đó xóa; mã định danh tạm thời không liên kết cơ sở dữ liệu người thật; "
           "quyền truy cập gắn theo vai trò nhân viên soát vé, có ghi nhật ký truy cập; thực hiện đánh "
           "giá tác động xử lý dữ liệu (DPIA) trước khi triển khai thật.", None),
    (None, "2.13.5. Xử lý khi cảnh báo sai. Hệ thống không chặn lối vào, không cấm tham quan, không sinh "
           "danh sách đen tự động; khi nhân viên kiểm tra và xác định khách đã có vé/mua vé hợp lệ thì "
           "kết thúc phiên xem, xin lỗi và ghi nhận thống kê cảnh báo sai để tinh chỉnh ngưỡng; khiếu "
           "nại của du khách có kênh tiếp nhận và người phản hồi được chỉ định.", None),
    (None, "2.13.6. Rủi ro thiên lệch cần theo dõi. Trang phục/vật phẩm che khuất làm giảm chất lượng "
           "crop; khách đi theo đoàn (một người mua hộ) hoặc mua vé online không tạo evidence tại quầy "
           "nên dễ tạo cảnh báo sai; trẻ em thường không thuộc đối tượng mua vé; nhân viên và người "
           "cư dân địa phương không mua vé nhưng là trường hợp hợp lệ. Cần cơ chế loại trừ (danh sách "
           "nhân viên, khu vực dân cư) và theo dõi tỷ lệ cảnh báo sai theo từng nhóm khi có dữ liệu "
           "thật.", None),
    (None, "2.13.7. Nếu thu dữ liệu thực địa tại Hội An. Cần (a) thỏa thuận bằng văn bản với đơn vị "
           "quản lý camera về phạm vi, thời gian, mục đích sử dụng; (b) quy trình ẩn danh hóa trước khi "
           "rời hiện trường; (c) nơi lưu trữ và ai được truy cập; (d) hai người gán nhãn độc lập theo "
           "kế hoạch mục 3.15.4; (e) hoàn thiện hồ sơ xét duyệt đạo đức nghiên cứu của cơ sở đào tạo "
           "trước khi thu.", None),
    (None, "2.13.8. Rành mạch trách nhiệm. Hệ thống chỉ xếp hạng trường hợp cần kiểm tra; mọi quyết "
           "định xử lý thuộc con người; trước khi thương mại hóa cần rà soát pháp lý chuyên sâu. Phần "
           "này là khung tuân thủ của đề tài, không thay thế tư vấn pháp lý chuyên ngành.", None),
])
log.append("2.13 legal ethics inserted")

doc.save(F)
print("\n".join("OK " + s for s in log))