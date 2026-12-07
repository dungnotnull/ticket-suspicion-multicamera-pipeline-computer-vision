# KỊCH BẢN BẢO VỆ LUẬN ÁN — Ticket Suspicion Multi-Camera Analytics
Độ dài mục tiêu: 10 phút trình bày + phần Q&A. Dành cho hội đồng/reviewer nghe và đặt câu hỏi.
In kèm: defense_qa.md (bảng số nhanh + câu trả lời chi tiết).

## Gợi ý thứ tự slide (SL1-SL10 — khớp với hình đã có)
- SL1: Tiêu đề đề tài + tác giả + GVHD
- SL2: Vấn đề nghiệp vụ (ảnh quầy vé đông — dùng ảnh minh họa khu du lịch)
- SL3: Kiến trúc pipeline 8 bước (ảnh src notebook sơ đồ)
- SL4: Luồng dữ liệu & số (704 -> 364 -> 583 -> 145)
- SL5: Journey 5 trạng thái + công thức scoring
- SL6: Phương pháp đánh giá (2 chuẩn: py-motmetrics + TrackEval HOTA; GT filter; macro vs pooled)
- SL7: Bảng before/after V1->V3 (mở Hình 4B.1)
- SL8: Ablation (Hình 4B.3 operating_curve + 4B.4 hota_components tùy hỏi)
- SL9: V4 finetune + overfitting (Hình 4B.5 trajectory — vạch best.pt)
- SL10: Sự thật + đóng góp + đường tương lai (Hình 4B.6 sweep workload)

---

## BÀI TRÌNH BÀY (lời nguyên văn, gợi ý 10 phút)

### [0:00] Mở đầu (SL1)
Kính thưa các thầy trong hội đồng, cùng quý anh chị tham dự. Em xin được trình bày
luận án tốt nghiệp mang tên: "Phát hiện nghi vấn chưa mua vé tại khu du lịch Hội An
bằng theo dõi và tái nhận diện người trên hệ thống camera đa điểm".

Phải nêu rõ ngay từ đầu một điểm quan trọng nhất của đề tài: hệ thống của em
KHÔNG tự kết luận ai có lỗi. Hệ thống chỉ làm đúng ba việc: phát hiện người bằng
tracking đa camera, tính điểm nghi vấn, và giao bằng chứng hình ảnh cho con người
ra quyết định. Đây là tư duy human-in-the-loop — và mọi số liệu của em đều tách
bạch rõ "số có ground truth" với "số minh họa nghiệp vụ".

### [0:45] Vấn đề nghiệp vụ (SL2)
Tại khu du lịch Hội An, soát vé thủ công ở quầy gặp hai vấn đề: khi dòng khách
khổng lồ, việc soát bằng mắt lọt một tỷ lệ người chưa mua vé; và không thể theo
một người qua nhiều camera để xác định họ đã mua vé hay chưa.

Vấn đề kỹ thuật của em đặt ra là: kết hợp nhận diện người giữa nhiều camera với
tín hiệu nghiệp vụ — người đó đã vào khu vực mua vé chưa, đã ở đó bao lâu, có
tín hiệu quẹt vé không — để sinh cảnh báo nghi vấn đáng tin.

### [1:30] Kiến trúc hệ thống (SL3-SL5)
Pipeline của em gồm tám bước, em xin đi bằng một dòng dữ liệu thật:

Trên 7 sequence MOT17 tổng 5.316 khung hình — hệ thống phát hiện và theo dõi được
45.445 bản ghi detection-track; hình thành 704 local tracks, lọc còn 364 tracklet
hợp lệ và gán 364 mã global ID qua các camera. Với mỗi tracklet, OSNet 512 chiều
trích embedding; association giữa camera dùng Hungarian matching, kết hợp độ
tương đồng dáng vẻ với topology camera và thời gian đi lại hợp lý. Ngưỡng liên
kết đặt ở 0.71 — con số này đến từ phép thử Re-ID thật của em sau này, em xin
quay lại ở phần kết quả.

Trên 364 tracklet đó, journey engine phân loại 5 trạng thái hành trình — từ
"đang quan sát" đến "suspected_no_ticket_evidence", trong đó có một trạng thái
đặc biệt "uncertain_insufficient_evidence": khi độ tin cậy Re-ID dưới 0.60, hệ
thống chủ động từ chối kết luận thay vì đoán bừa. Cuối cùng, điểm nghi vấn tính
theo công thức minh bạch năm thành phần — vào khu vực 0.25, thiếu bằng chứng vé
0.30, quá thời gian 0.20, chất lượng tracking 0.10, độ tin association 0.15 —
với điều kiện hiệu chỉnh khi bất định cao. Điểm từ 0.70 lên là HIGH: xuất gói
bằng chứng cho con người. Trong mô phỏng: 583 sự kiện, 145 cảnh báo HIGH.

Em nhấn một lần nữa: điểm này hệ thống tự học không phải từ mô hình, mà là
quy tắc công khai — reviewer kiểm tra được từng thành phần điểm.

### [3:30] Phương pháp đánh giá — nền móng của mọi số liệu (SL6)
Muốn nói "kết quả cải thiện", trước hết phải đo đúng — vì em phát hiện chính bộ
đo cũ có năm lỗi: imgsz không truyền xuống tracker, key trùng khi association,
NaN trong ablation, MOTP bị hardcode bằng 0, IDF1 tự viết không chuẩn. Em tái
toàn bộ đánh giá bằng hai công cụ chuẩn quốc tế độc lập với nhau: py-motmetrics
cho CLEAR MOT, IDF1, ID-switch; và TrackEval cho HOTA, DetA, AssA.

Quy tắc đánh giá thống nhất toàn bộ thí nghiệm: GT filter chỉ lấy class "person"
với confidence khác 0, IoU 0.5 — mọi cấu hình dùng chung một quy tắc. Và khi gộp
7 sequence: em BÁO CÁO SONG SONG macro — mỗi camera một phiếu — và pooled — phiếu
theo khối lượng GT — vì MOT17-04 chiếm 42.3% tổng GT. Em chọn cách này để tuyệt
đối tránh "chọn phép gộp thuận lợi".

### [5:00] Nghiên cứu tối ưu đa phiên bản — trọng tâm luận án (SL7-SL8)
Sau phản hồi của giảng viên với câu hỏi "88% đã tối ưu được nữa không", em đã
thực hiện một loạt phiên bản có kiểm chứng, mỗi phiên bản một biến số:

V1 baseline v8n + ByteTrack: precision 0.887. V2 đổi detector/tracker lên
YOLOv8s@1280 + BoT-SORT. V3 thêm chính sách điểm vận hành priority-precision:
ngưỡng cut 0.55 cộng edge-filter 8 pixel - chỉ cảnh báo người hiển thị trọn
vẹn trong khung. Số đạt được tại điểm khuyến nghị: precision 0.913 macro và
0.928 pooled — vượt ngưỡng 0.90 mà đề tài đã hứa - khi recall KHÔNG giảm mà
TĂNG nhẹ 0.421 lên 0.450. Đồng thời F1, MOTA, IDF1 tăng và ID-switch giảm
hơn 19 lần. Với HOTA, DetPr đạt 0.8055 và AssPr 0.8514 — nghĩa là chất lượng
precision được hai thước đo chi tiết hơn xác nhận, không phải nhờ nới ngưỡng.

Phép thử ablation sáu thí nghiệm cho thấy cái nào đáng giá cái nào không:
BoT-SORT thắng ByteTrack; imgsz 1600 và YOLOv8m bị loại vì kém; buffer 30/60
không khác nhau; margin 8 tối ưu. Em giữ cả kết quả âm trong luận văn vì đó
là bằng chứng quy trình, không phải chọn dại.

### [6:45] Re-ID thật — sửa lỗi phương pháp (SL7)
Một điểm em muốn nhấn mạnh: phép thử AUC Re-ID cũ bị chỉ trích là circular —
tự vẽ số tự cho. Em thay bằng phép thử trên cặp crop THẬT của v8s: 418 positive
và 1.500 negative: AUC 0.892. Từ Youden tối ưu 0.7085, em nâng ngưỡng association
từ 0.55 lên 0.71 — số liên kết giảm nhưng chất lượng liên kết tăng mạnh trung
bình 0.911. Đây là sự hiệu chỉnh có số liệu, không phải tùy chỉnh tay.

### [7:15] V4 finetune và đánh giá overfitting (SL9)
Vì giảng viên hỏi có thể cải thiện hơn nữa không, em thực hiện finetune YOLOv8s
trên chính dữ liệu MOT17 — nhưng bằng protocol chống leakage halves: train
nửa A đánh giá nửa B chưa từng thấy rồi đối xứng B hướng A. Kết quả trung bình
hai chiều tại điểm P lớn hơn 0.90: precision 0.9196, recall 0.5900 — tăng 13.1
điểm recall so v8s pretrained trên cùng nửa held, mAP50 trên nửa held 0.83.

Và em đánh giá overfitting bằng bốn phép thử, vì finetune trên dữ liệu cùng
domain là rủi ro ghi nhớ cao nhất: một — halves protocol bảo mọi số trên frame
chưa thấy; hai — probe memorization: best.pt chấm trên chính tập train mAP50-95
0.74 so với 0.50 trên nửa held — gap plus 0.23, chứng tỏ có ghi nhớ nhưng đã
loại khỏi mọi số báo cáo; ba — đường cong val đạt peak epoch 15-16 rồi giảm nhẹ
lập checkpoint cuối; em dùng best.pt, không dùng last; bốn — đối chiếu
like-for-like pretrained trên cùng nửa held: precision VÀ recall cùng tăng —
nghĩa là tăng thật tổng quát hoá, không phải ăn gian bằng ghi nhớ.

### [8:45] Độ tin cậy và tính ứng dụng (SL10)
Khoảng tin cậy bootstrap cluster 7 sequence: champion precision [0.881 - 0.944]
so baseline [0.865 - 0.907]. CI rộng vì n=7 — em báo cáo trung thực và đề xuất
bootstrap ở cấp frame. Về nghiệp vụ, sweep tỉ lệ khách có vé 30/60/80% cho thấy
khối lượng cảnh báo 408/229/117 — chính là công cụ quy hoạch lực luợng cho đội
soát vé; em xác nhận rõ đây là phân tích workload trên mô phỏng, không phải
độ chính xác nghiệp vụ thật.

### [9:15] Sự thật — hạn chế và đóng góp
Ba hạn chế em tự nêu, trước khi hội đồng hỏi: một, tầng vé là mô phỏng — camera
hình học, tỉ lệ vé, nhiễu đều giả lập; hai, recall tổng thể 0.45-0.59 tùy điểm
vận hành — người bị che dày đặc vẫn lọt; ba, ID-switch của mô hình finetuned tăng
16.7 lên 33.6 — đổi lấy 13 điểm recall, được gát bằng ngưỡng liên kết 0.71 và
human review.

Đóng góp chính của đề tài: một — một pipeline end-to-end đa camera đặt ra nguyên
tắc "abstain instead of fake confidence"; hai — một nghiên cứu tối ưu đa phiên
bản có kiểm chứng với hai chuẩn đo quốc tế và audit 108/108 số khớp với CSV;
ba — một protocol chống leakage halves có thể tái dùng cho dữ liệu thật.

### [9:45] Kết
Đề tài chứng minh: với đúng phương pháp đánh giá và quy trình kiểm chứng, 88%
có thể được tối ưu lên 0.913-0.928 mà không đánh đổi recall. Bước tiếp theo —
quy trình để xác thực tầng vé trên dữ liệu thật đã soạn sẵn; khi có camera và
200 nhãn người thật, các protocol chính xác này có thể chạy lại nguyên trạng.

Em xin hết phần trình bày. Kính mời hội đồng đặt câu hỏi.

---

## PHỤ LỤC A — 12 câu hỏi reviewer dự kiến + khung trả lời ngắn
(maps sang defense_qa.md để có số chi tiết và nhánh hỏi-đuổi)

1. Hệ thống làm gì khi người chỉ hiện 1-2 frame rồi biến mất?
   -> Track <10 frame bị lọc trước tracklet; journey không sinh cảnh báo từ track ngắn; lọc min_frames 10.
2. Vì sao chọn ngưỡng HIGH 0.70 / MEDIUM 0.50?
   -> Sensitivity analysis NB11 + sweep 3 lặp; 0.70 cân bằng workload 145 HIGH/364 tracket (~40%) cho reviewer.
3. OSNet là SOTA? Có so TransReID/SOLIDER chưa?
   -> OSNet đủ mạnh + chạy được 4GB VRAM; TransReID là roadmap (không có GPU cần thiết); em khao khát, nhưng chưa có dữ liệu thật để chứng minh sự khác biệt đáng kể.
4. Vì sao dùng MOT17 để train finetune? Không leakage từ camera test?
   -> Halves protocol 2 chiều; mọi số trên frame unseen; memorization gap được đo và loại khỏi số báo cáo.
5. Nếu dùng người thật, ngưỡng 0.71 có còn đúng?
   -> Phải hiệu chỉnh lại bằng cặp crop thật của camera mới — protocol 418pos/1500neg có thể chạy lại; em đặt là bước chuẩn hóa khi triển khai.
6. MOT17 có ignore-region — vì sao không dùng?
   -> Chọn no-preproc để mọi cấu hình cùng điều kiện (comparability nội bộ); protocol chính thức là roadmap; HOTA không dùng để xếp hạng với leaderboard.
7. ID-switch ảnh hưởng gì tới alert thật?
   -> Switch tạo tracklet mới không làm mất evidence (replay từ frame thật); association 0.71 hạn chế merge nhầm; reviewer cuối cùng quyết định.
8. Recall 0.45 với bài kiểm soát vé — người lọt lưới là lỗ hổng?
   -> Điểm vận hành là LỰA CHỌN chính sách; đường cong có sẵn điểm R 0.60 tại P 0.77; đa camera + track dài bắt người trượt; V4 nâng recall +13.1 thật.
9. Bộ số macro và pooled khác nhau — ai đúng?
   -> Cả hai đúng, trả lời góc nhìn khác nhau; đề tài trình bày song song; em không chọn gộp thuận lợi.
10. Có thể mở rộng cho nhiều camera không-đặt sẵn như Hội An phố cổ?
    -> Kiến trúc association dùng topology + travel time cấu hình được; cần bản đồ camera mới + Re-ID cặp crop thật để hiệu chỉnh lại threshold.
11. Scoring rule-based vì sao không học?
    -> Chưa có nhãn thật để học — tập nhãn từ con người review sẽ là dữ liệu học; mô phỏng không đủ độ tin để học (mô phỏng GT chính là luật em đặt).
12. Độ phức tạp phần cứng — chạy thật được không?
    -> RTX 3050 Ti 4GB @1280 v8s đạt 11-13 fps offline; 20 camera cần giảm imgsz, đổi v8n hoặc TensorRT — tradeoff precision được thể hiện trong bảng.

## PHỤ LỤC B — Mẹo trình bày
- Lướt bảng số nhanh ở cuối defense_qa.md vào đầu khi chờ — số nào không nhớ hãy để hội đồng hỏi lại, đừng đoán số.
- Khi được hỏi số: trả lời kèm phép gộp: "0.913 macro / 0.928 pooled".
- Nếu câu hỏi ngoài scope: "Câu này em đã ghi nhận ở hướng phát triển như..." — không nói suông.
- Câu chốt các trường hợp khó: "Em để con số này trung thực trong phần hạn chế vì..."
- Thời gian: nếu hội đồng ngắt, mục 1-2 lược còn 30 giây, giữ nguyên mục 3-5 (đo lường + tối ưu + V4) vì đó là phần "đóng góp".