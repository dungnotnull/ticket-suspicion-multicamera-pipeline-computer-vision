# Tóm tắt KIẾN TRÚC & HUẤN LUYỆN — ticket_suspicion (summary_claude)

Nguồn: README.md (2026-11-04), src/, collab/v2/train_v4.py, collab/v2/overfit_analysis_v4.py

## 1. Pipeline 8 bước (detect -> alert) và model từng bước

- [01] Setup & dataset: MOT17-FRCNN, 7 sequence / 5,316 frame; GT filter class_id==1 & conf!=0, IoU 0.5
- [02] Input video & sync -> frame_index.csv (src/video_sync.py)
- [03] Detection & tracking: V1 = YOLOv8n + ByteTrack; V3/V4 = YOLOv8s @1280 + BoT-SORT -> tracks.csv (45,445 rows)
- [04] Tracklet & crop extraction -> 704 tracks / 364 valid tracklets
- [05] Re-ID embedding: OSNet x1.0 (torchreid, vector 512 chiều)
- [06] Multi-camera association: Hungarian + cosine + camera topology + travel time; ngưỡng 0.71 (hiệu chỉnh bằng cross-crop thật, AUC 0.8922)
- [07] ROI event + journey state (5 trạng thái) + scoring rule-based (trọng số 0.25/0.30/0.20/0.10/0.15; calibration reid<0.60) -> events.csv (583)
- [08] Alert + visual evidence + human review: HIGH >=0.70, MEDIUM >=0.50 -> alerts.csv (145 HIGH), evidence/, human_review.csv
- Ghi chú: bước 09-11 (visualization, metrics, ablation) nằm ngoài luồng detect->alert

## 2. Thiết kế V4 finetune và ý nghĩa chống leakage

- Halves protocol 2 chiều (train_v4.py): mỗi sequence chia tại mid=(seqLength+1)//2; dirA train=frames 1..mid / val=mid+1..end; dirB đối xứng
- GT -> YOLO labels: giữ class==1 & conf!=0 (bỏ distractor), box chuẩn hóa xc/yc/w/h; ảnh copy thật (không symlink trên Windows)
- Huấn luyện: finetune YOLOv8s, imgsz 960, batch 4, 25 epochs, AMP trên RTX 3050 Ti 4GB
- Chống leakage: mọi số liệu V4 tính trên frame chưa từng xuất hiện trong train; tracking vẫn chạy full sequence, giới hạn held-half thực hiện ở bước eval (--halves)
- Kết quả (mean 2 chiều, cut 0.40 + edge 8px): P 0.9196, R 0.5900 (+13.1 điểm vs v8s pretrained), F1 0.7163, MOTA 0.5343, IDF1 0.6134; held-half mAP50-95 = 0.501/0.494

## 3. Bốn phép thử overfitting (overfit_analysis_v4.py + README)

1. Halves 2 chiều: mọi số V4 đều trên frame unseen — không số nào lấy từ tập train
2. Memorization probe: best.pt đánh trên chính train split đạt mAP50-95 0.742/0.722 so với 0.501/0.494 trên held half (gap +0.23) — memorization ở mức vừa, đã loại khỏi mọi số báo cáo
3. Epoch trajectory: val mAP50-95 đỉnh ep15 (0.5011) / ep16 (0.4941), giảm 1.2-1.4 điểm đến ep25 — overfit muộn nhẹ; luôn dùng best.pt, không dùng last checkpoint
4. Like-for-like: trên cùng held halves, precision VÀ recall đều vượt v8s pretrained — gain là generalization thật, không phải do khác protocol

## 4. Hạn chế phần cứng và hướng tăng tốc

- RTX 3050 Ti 4GB VRAM: v8s @1280 chạy ~11-13 fps — đủ cho workflow offline human-review, chưa đủ real-time quy mô lớn
- v8s ~3x tham số v8n (11.2M vs 3.2M); lúc train phải hạ imgsz 960 + batch 4 + AMP để vừa VRAM
- Đã thử và loại: v8m và imgsz 1600 đều kém v8s @1280 — không phải hướng nâng cấp
- Hướng tăng tốc hợp lệ: GPU VRAM lớn hơn (tăng batch/imgsz khi train, tăng fps khi xử lý); nếu cần real-time thì đổi model nhỏ hơn (v8n) với cái giá là precision

DONE-CLAUDE
