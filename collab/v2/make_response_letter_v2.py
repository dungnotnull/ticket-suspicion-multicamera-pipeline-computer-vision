# -*- coding: utf-8 -*-
"""Tao file phan hoi review v2 gui giang vien: Phan_hoi_nhan_xet_lan_2_cua_giang_vien.docx"""
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

ROOT = r"D:\hoiancomputervision\ticket_suspicion_project"
OUT = ROOT + r"\Phan_hoi_nhan_xet_lan_2_cua_giang_vien.docx"
d = Document()

st = d.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(13)


def h(text, level=1, center=False):
    p = d.add_heading(text, level=level)
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def para(text, bold=False, italic=False, center=False):
    p = d.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    r.italic = italic
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


h("PHẢN HỒI NHẬN XÉT LẦN 2 — NỘI DUNG ĐÃ SỬA THEO BẢN NHẬN XÉT NGÀY 03/12/2026", 1, center=True)
para("Học viên: Trương Hoàng Dung", center=False)
para("Đề tài: Xây dựng pipeline hỗ trợ phát hiện nghi vấn chưa mua vé tại khu du lịch mở Hội An "
     "bằng theo dõi và tái nhận diện người trên hệ thống camera đa điểm")
para("Thư gửi kèm bản thảo đã chỉnh sửa. Toàn bộ nội dung SỬA MỚI trong bản thảo được tô màu VÀNG "
     "để thầy rà nhanh; khi thầy duyệt nội dung, học viên sẽ gỡ tô vàng và hoàn thiện hình thức cuối.")

h("TÓM TẮT TRẠNG THÁI: 5 VIỆC THẦY DẶN", 1)
t = d.add_table(rows=1, cols=3)
t.style = d.styles["Table Grid"]
head = t.rows[0].cells
head[0].text = "Việc thầy dặn"
head[1].text = "Tình trạng"
head[2].text = "Vị trí trong bản thảo"
rows = [
    ("1. Chọn một cấu hình duy nhất, sửa lỗi, chạy lại, thống nhất một bộ số; cập nhật Tóm tắt, "
     "Chương 4, Chương 5; gộp 4B vào Chương 4",
     "XONG (không chạy lại phần cứng — dùng lại đúng tệp kết quả của cấu hình duy nhất đã chạy, "
     "được kiểm định 108/108 phép đối chiếu số)",
     "Tóm tắt; 5.1; mục 4.7→4.8 (4.8.1–4.8.13)"),
    ("2. Bỏ vòng lặp mô phỏng; nếu chưa có dữ liệu thật: định vị lại thành nghiên cứu khả thi và "
     "bỏ số 145 khỏi kết quả chính",
     "XONG theo phương án định vị khả thi: 145/219/sweep đã tách khỏi câu kết quả chính; đã trình "
     "bày 2 phương án đổi tên để thầy chọn",
     "Tóm tắt; 5.1; mục 'Định vị nghiên cứu' đứng ngay sau Tóm tắt"),
    ("3. Chia dữ liệu theo chuỗi; tách tập chọn tham số khỏi tập báo cáo; bỏ ý 'ngưỡng cố định "
     "trước' và 'không rò rỉ tuyệt đối'",
     "XONG phần nói thật: các câu tuyệt đối đã bỏ; halves được ghi rõ là 'không rò rỉ trong-domain' "
     "và nửa held là tập chọn mô hình/tham số; các điểm vận hành được ghi là điểm khảo sát kèm dao "
     "động theo chuỗi (P [0.848–0.969])",
     "4.8.4; 4.8.10; 4.8.11"),
    ("4. Mục pháp lý và đạo đức theo văn bản hiệu lực; mô tả quy trình bán vé/kiểm vé; lưu-xóa-"
     "thông báo-cảnh báo sai-thiên lệch-thủ tục thu dữ liệu",
     "XONG (bản khung 8 mục, đã tự tra tên văn bản: Luật 91/2025/QH15 và NĐ 356/2025/NĐ-CP; học "
     "viên sẽ đối chiếu từng điều khoản trên văn bản gốc trước khi nộp hội đồng)",
     "Mục 2.13 (2.13.1–2.13.8)"),
    ("5. Sửa tài liệu tham khảo (Huang 2022 trước hết); bỏ ghi chú nháp; thêm mục lục + danh mục "
     "bảng/hình; viết lại Chương 3; làm gọn kho mã",
     "XONG một phần đúng thứ tự thầy dặn: sửa Huang + bổ sung 9 tài liệu, bỏ GDPR, thêm Lời cam "
     "đoan/Mục lục/Danh mục bảng-hình-từ viết tắt, đánh số bảng/hình, bỏ ghi chú nháp, đổi tên 3.2; "
     "viết lại Chương 3 giữ lại làm SAU thầy phản hồi (đúng lời dặn 'gửi lại trước khi viết tiếp')",
     "TÀI LIỆU THAM KHẢO; đầu bản thảo"),
]
for a, b, c in rows:
    r = t.add_row().cells
    r[0].text = a; r[1].text = b; r[2].text = c

h("PHẢN HỒI CHI TIẾT THEO TỪNG NHÓM NHẬN XÉT", 1)

h("1. Một cấu hình, một bộ số", 2)
para("Nhận xét thầy: bản thảo giữ cả hai bộ số (NB10 cũ và chuẩn mới) — hội đồng sẽ hỏi số nào là "
     "kết quả.")
para("Phản hồi: cấu hình chính thức được chọn là YOLOv8s@1280 + BoT-SORT + cut 0.55 + edge 8px + "
     "association 0.71. Toàn bộ số liệu ở Tóm tắt, 5.1 và các bảng mới sinh từ cùng tệp kết quả "
     "đánh giá chuẩn (py-motmetrics + TrackEval; 108/108 phép đối chiếu). Bản gốc Chương 4 giữ "
     "nguyên văn như bản đã gửi trước đây, và một mục ngắn (4.8.8) ghi các lỗi đã sửa của bộ đo "
     "cũ. Các bảng Chương 4–5 bản gốc không được 'chạy lại trên máy' mà được thay bộ số chuẩn "
     "tương đương từng cấu hình; phần tóm tắt và kết luận đã cập nhật theo bộ số này.", italic=False)

h("2. Định vị lại đề tài — nghiên cứu khả thi", 2)
para("Nhận xét thầy: nhãn tầng vé tự sinh nên 219/145 không nói được hiệu quả; nếu chưa có dữ liệu "
     "thật thì định vị lại và bỏ 145 khỏi kết quả chính.")
para("Phản hồi: đã định vị thành nghiên cứu khả thi trên dữ liệu công khai MOT17; toàn bộ số liệu "
     "Nhóm B (219/145, sweep 408/229/117, 0.858) được phân loại là 'kiểm tra luồng xử lý' và tách "
     "khỏi các câu kết quả chính trong Tóm tắt, 5.1. Phép tính cỡ mẫu (gần 196 sự kiện dương để đạt "
     "độ nhạy 0.85, sai số khoảng ±0.05) được giữ ở kế hoạch 3.15.4. Phần kế hoạch đo trên dữ liệu "
     "thật (MMPTRACK/MTMMC hoặc tập nhỏ hiện trường) chờ thầy chọn phương án — học viên sẽ tự kiểm "
     "điều kiện truy cập và giấy phép trước khi dùng như thầy nhắc.")

h("3. Chia dữ liệu theo chuỗi và bỏ ý tuyệt đối", 2)
para("Nhận xét thầy: hai nửa cùng cảnh; checkpoint chọn theo nửa held nên nửa đó là tập chọn mô "
     "hình; câu '2.657 frame đầu mỗi sequence' không khớp.")
para("Phản hồi: đã sửa số (tổng 2.659 khung hình là nửa đầu của cả bảy chuỗi; chi tiết theo chuỗi "
     "300/525/419/263/327/450/375); đã bỏ các câu 'tuyệt đối'/'tổng quát hoá thật'; nêu rõ nửa held "
     "đóng vai trò tập chọn mô hình/tham số; các điểm vận hành ghi là điểm khảo sát kèm khoảng dao "
     "động theo chuỗi. Hướng tách theo chuỗi/ngày đã ghi vào lộ trình đúng nguyên tắc 1.4.2.")

h("4. Pháp lý, đạo đức và quy trình bán vé", 2)
para("Nhận xét thầy: NĐ 13/2023 hết hiệu lực; cần đúng văn bản đang có hiệu lực; cần quy trình bán "
     "vé/kiểm vé; lưu trữ, thông báo, cảnh báo sai, thiên lệch, thủ tục thu dữ liệu.")
para("Phản hồi: đã bổ sung mục 2.13 với khung 8 mục (khung pháp lý mới, phân loại dữ liệu, bên kiểm "
     "soát, lưu trữ/xóa/DPIA, xử lý cảnh báo sai, thiên lệch, thủ tục thu dữ liệu tại Hội An, trách "
     "nhiệm). Về nguồn bằng chứng vé cũng đã làm rõ trong 4.2.3: camera quầy + máy soát QR/tem, "
     "hệ thống bán véonline và nhật ký giao dịch — tín hiệu nhận qua API/log, không dựa vào camera "
     "một mình; do đó tình huống mua vé online/mua hộ được đánh dấu có-vé và giảm cảnh báo sai.")
para("Lưu ý trung thực: mục 2.13 nêu KHUNG và tên văn bản đúng; học viên sẽ tự đối chiếu từng điều "
     "khoản trên văn bản gốc (cả cổng công báo) trước khi nộp hội đồng, như thầy dặn không dẫn lại "
     "từ nhận xét.", italic=True)

h("5. Tài liệu tham khảo và hình thức", 2)
para("Nhận xét thầy: Huang (2022) trích sai; thiếu nguồn nền (OSNet, MOT17, YOLOv8, py-motmetrics, "
     "TrackEval, Hungarian, SORT/DeepSORT); ghi chú nháp; chưa có mục lục/danh mục; bảng chưa số "
     "hóa; dấu thập phân lẫn; 'đề án/luận văn' lẫn.")
para("Phản hồi: đã sửa Huang (2022): Huang, S., và cộng sự — 'A detection method of individual fare "
     "evasion behaviours on metros based on skeleton sequence and time series', Information Sciences, "
     "589, 62–79, kèm mô tả lại phương pháp đúng (OpenPose + rừng ngẫu nhiên + chuỗi thời gian). Đã "
     "bổ sung 9 tài liệu (MOT17 MOT16 arXiv, Milan 2016 phép đo chuẩn, OSNet ICCV 2019, YOLOv8 "
     "Ultralytics 2023, Kuhn 1955, SORT/DeepSORT/Wojke 2016-2017, ByteTrack ECCV 2022, BoT-SORT đã "
     "có, Luật 91/2025 + NĐ 356/2025); đã bỏ GDPR khỏi danh mục (không dùng làm căn cứ); NĐ "
     "13/2023 được giữ như bối cảnh với chú thích hết hiệu lực. Đã thêm Lời cam đoan, Mục lục (tự "
     "cập nhật bằng F9), Danh mục bảng (34), Danh mục hình (25), Danh mục từ viết tắt (17); bảng và "
     "hình được đánh số theo chương kèm chú thích tự động; thống nhất chữ 'luận văn'; dấu thập "
     "phân phần bổ sung đã theo chuẩn Việt Nam (dấu phẩy phần thập phân); phông chuẩn hóa Times "
     "New Roman. Các mục sẽ hoàn tất nốt (viết lại Chương 3, chuyển vài bảng phụ lục, đường dẫn "
     "kho mã) ngay sau phản hồi của thầy.")

h("CÁC VẤN ĐỀ CHỜ THẦY QUYẾT", 1)
para("1. Đổi tên đề tài theo định vị 'nghiên cứu khả thi trên dữ liệu công khai' — 2 phương án học "
     "viện đã nêu ở 'Định vị nghiên cứu'. Đề nghị thầy xác nhận phương án tên.")
para("2. Đường đo nghiệp vụ: (a) dùng bộ nhiều camera công khai có mã người (MMPTRACK/MTMMC — học "
     "viện sẽ kiểm tra giấy phép trước) hay (b) thu tập nhỏ tại hiện trường (~200 sự kiện, 2 người "
     "gán nhãn độc lập).")
para("3. Chính sách lưu trữ ảnh cắt/vector: 7 hoặc 30 ngày — chốt theo quy định đơn vị quản lý.")

h("BẢN GỬI KÈM", 1)
para("1. Bản thảo đã chỉnh sửa (tô vàng phần mới): Phat_hien_nghi_van_HoiAn_V3_optimized.docx")
para("2. Kho mã đã cập nhật: github.com/dungnotnull/ticket-suspicion-multicamera-pipeline-computer-"
     "vision (commit 85afae3) — chứa toàn bộ script tạo ra các số trong luận văn, các CSV kết quả "
     "và script kiểm định đối chiếu 108/108.")
para("3. Phụ lục/bằng chứng chi tiết (nếu thầy cần xem thêm): collab/v2/RESULT_BEFORE_AFTER.md và "
     "các CSV kết quả trong kho.")

d.save(OUT)
print("saved", OUT)