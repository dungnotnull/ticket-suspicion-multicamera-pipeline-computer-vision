# Tóm tắt Thực nghiệm & Ứng dụng: Đề tài Ticket Suspicion

### 1. Tầng nghiệp vụ (Business Layer)
- **Hành trình 5 trạng thái (Journey States)**:
  1. `observed`: Đang quan sát, chưa đủ dữ kiện để đánh giá.
  2. `ticket_evidence_found`: Đã tìm thấy bằng chứng mua/quẹt vé hợp lệ.
  3. `waiting_for_ticket_evidence`: Đã vào khu vực, còn trong thời gian chờ mua vé.
  4. `uncertain_insufficient_evidence`: Re-ID bất định cao, chủ động từ chối kết luận.
  5. `suspected_no_ticket_evidence`: Nghi vấn cao (vượt thời gian chờ, không có bằng chứng vé).
- **Công thức tính điểm nghi vấn (Scoring Rule-based)**:
  `Score = 0.25*entry + 0.30*no_ticket + 0.20*time_exceeded + 0.10*track_quality + 0.15*assoc_conf`
- **Hiệu chỉnh độ bất định (Uncertainty Calibration)**:
  Nếu `reid_confidence < 0.60`, điểm phạt: `Score = Score * (reid_confidence / 0.60)`.
- **Luật phân loại cảnh báo & Giám sát con người (Human Review)**:
  - `HIGH` (Score ≥ 0.70): Xuất gói bằng chứng thị giác ưu tiên cho nhân viên thẩm định ngay.
  - `MEDIUM` (0.50 ≤ Score < 0.70): Đưa vào danh sách theo dõi (watchlist); `LOW` (< 0.50): Bỏ qua.
  - *Nguyên tắc cốt lõi*: Hệ thống hỗ trợ ra quyết định (human-in-the-loop), không tự kết luận vi phạm pháp lý.

### 2. Số liệu dòng xử lý (Workflow Numbers)
- Từ 7 sequence MOT17 (5.316 frames), pipeline trích xuất **364 tracklet hợp lệ** (global IDs).
- Phân tích hành trình ghi nhận **219 trường hợp có bằng chứng vé** (tỷ lệ mô phỏng ~60,2%).
- Hệ thống kích hoạt **145 cảnh báo mức HIGH** (nhóm không có bằng chứng vé, điểm 0.76 - 0.96) để chuyển sang quy trình kiểm tra thủ công.

### 3. Thử nghiệm Nhóm B mô phỏng (Group B Simulation Sweep)
- Quét kịch bản (scenario sweep) theo tỷ lệ mua vé `ticket_rate` (0.3 / 0.6 / 0.8):
  - `ticket_rate = 0.3`: 408 cảnh báo HIGH (mean score: 0.82).
  - `ticket_rate = 0.6`: 229 cảnh báo HIGH (mean score: 0.67) — kịch bản chuẩn trung bình.
  - `ticket_rate = 0.8`: 117 cảnh báo HIGH (mean score: 0.58).
- *Ý nghĩa*: Đánh giá tải công việc (workload analysis) cho đội ngũ soát vé; độ chính xác trong mô phỏng bằng ground truth giả lập theo thiết kế.

### 4. Hạn chế trung thực & Lộ trình thực tế
- **Hạn chế trung thực**:
  - *Tầng vé mô phỏng (Simulate)*: Hình học camera, tỷ lệ mua vé (60%) và nhiễu Re-ID là nhân tạo; chưa có ground truth vé thực địa.
  - *Trần Recall (Recall ceiling)*: Đạt 0.45 – 0.59 tùy điểm vận hành; cảnh quá đông/che khuất nặng (MOT17-02) vẫn còn bỏ sót.
  - *Khoảng tin cậy rộng (Wide CI)*: Cluster bootstrap theo n=7 sequences khiến 95% CI còn rộng.
- **Lộ trình thực tế**:
  - Ghi hình video đa camera thực tế tại cổng kiểm soát vé thực địa.
  - Gán nhãn thủ công độc lập cho **~200 trường hợp người thật** để kiểm chứng khách quan các chỉ số cấp sự kiện (Event P/R/F1).

DONE-GEMINI
