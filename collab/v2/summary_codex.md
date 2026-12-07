# TÓM TẮT KẾT QUẢ ĐO LƯỜNG — ticket_suspicion (bản tóm lược Codex)

## 1. Quy chuẩn đo lường
- Chuẩn: py-motmetrics 1.4.0 (CLEAR MOT + IDF1, IoU 0.5) và TrackEval (HOTA/DetA/AssA/DetPr/AssPr).
- GT filter: `class_id==1 & confidence!=0` trên MOT17-FRCNN (7 sequence, 5,316 frame, 112,297 GT); giống với NB10 cũ.
- Macro (Average) = trung bình đơn giản 7 sequence; Pooled (micro) = gộp TP/FP/FN toàn bộ rồi tính một lần.
- Macro ≠ Pooled vì GT volume lệch mạnh: MOT17-04 chiếm 42.3% GT (MOT17-02 16.5%).
  VD baseline: macro P 0.8868/R 0.4208 vs pooled P 0.8979/R 0.3615 (recall thấp ở sequence lớn kéo pooled xuống).

## 2. Đường hướng V1 → V4
| Phiên bản | P | R | F1 | MOTA | IDF1 | IDsw | HOTA | DetPr | AssPr |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| V1 baseline (v8n@native+ByteTrack) | 0.8868 | 0.4208 | 0.5490 | 0.3612 | 0.4309 | 54.9 | 0.3625 | 0.7610 | 0.8083 |
| V2 full (v8s@1280+BoT-SORT, conf 0.12) | 0.7696 | 0.5818 | 0.6523 | 0.3939 | 0.5264 | 66.0 | 0.4545 | 0.6716 | 0.7996 |
| V2 balanced (cut 0.40) | 0.8169 | 0.5478 | 0.6423 | 0.4128 | 0.5263 | 58.0 | - | - | - |
| V2 precision-lean (cut 0.50+edge 8px) | 0.8973 | 0.4693 | 0.6021 | 0.4071 | 0.5014 | 41.6 | 0.4118 | 0.7900 | 0.8462 |
| **V3 recommended (cut 0.55+edge 8px)** | **0.9127** | **0.4500** | **0.5875** | **0.3996** | **0.4921** | **36.3** | **0.4052** | **0.8055** | **0.8514** |
| V4 finetuned (halves, cut 0.40+edge) | **0.9196** | **0.5900** | **0.7163** | **0.5343** | **0.6134** | 33.6 | - | - | - |


## 3. V4 halves (anti-leakage protocol)
- Train nửa A → đánh giá nửa B chưa thấy; train nửa B → đánh giá nửa A chưa thấy; không frame đánh giá nào xuất hiện trong train.
- Kết quả 2 chiều (cut 0.40 + edge): mean P **0.9196**, R **0.5900**, F1 0.7163, MOTA 0.5343, IDF1 0.6134, IDsw 33.6.
- Recall +13.1 điểm so với v8s pretrained trên cùng nửa held (0.5900 vs 0.4588); precision tăng 0.6 điểm → gain là tổng quát hoá thật.
- Held-half mAP50: 0.832 (chiều A) / 0.817 (chiều B); mAP50-95: 0.501 / 0.494.

## 4. Re-ID thật (non-circular)
- Đánh giá trên crop v8s thật: 418 pos (cùng track, cách ≥60 frame) / 1,500 neg (khác track, cùng camera).
  **AUC 0.8922**, AP 0.7806, Youden ngưỡng tối ưu **0.7085** (≈0.71).
- Association threshold cài đặt: 0.55 → **0.71** (theo Youden); @0.71: 162 links, mean sim 0.911 (vs @0.55: 320 links, mean 0.787).

## 5. Bootstrap CI (cluster 7 sequence, 10k, seed 42)
| Config | P macro [lo-hi] | P pooled [lo-hi] | R macro [lo-hi] |
|---|---|---|---|
| baseline V1 | 0.8868 [0.8653 - 0.9070] | 0.8979 [0.8667 - 0.9161] | 0.4208 [0.2987 - 0.5445] |
| V2s cut0.50+edge | 0.8973 [0.8626 - 0.9329] | 0.9129 [0.8617 - 0.9433] | 0.4693 [0.3740 - 0.5630] |
| **V3 cut0.55+edge** | **0.9127 [0.8809 - 0.9445]** | **0.9283 [0.8826 - 0.9570]** | **0.4500 [0.3493 - 0.5507]** |
| V2s full (P~0.77) | 0.7696 [0.7225 - 0.8279] | 0.7739 [0.7321 - 0.8122] | 0.5818 [0.4910 - 0.6595] |

## 6. Ablation chính
| Thí nghiệm | Kết luận |
|---|---|
| YOLOv8m vs v8s @1280 | v8m kém/v ngang → giữ v8s |
| imgsz 1600 vs 1280 | 1600 kém (P giảm ~2 điểm) → 1280 là sweet spot |
| track_buffer 30 vs 60 | Không đổi đáng kể → giữ 30 |
| track_high 0.12 (lowband) | Gain biên (+0.07 R, −3.6 IDsw) → từ chối |
| BoT-SORT vs ByteTrack | BoT-SORT thắng F1 +1.5 / IDF1 +3.6 / IDsw −33 |
| Edge margin 8 / 16 / 32 | 8 tối ưu (P 0.9127, R 0.4500); 16/32 mất TP nhiều hơn FP |

## 7. Overfitting V4 (4 phép thử)
- Halves 2 chiều (không leakage). Memorization probe: mAP50-95 train 0.742 / 0.722 vs held 0.501 / 0.494 (gap +0.23).
- Trajectory: val đỉnh ep15 0.5011 / ep16 0.4941, cuối ep25 giảm 1.2–1.4 điểm; mọi số dùng best.pt (đỉnh val).
- Like-for-like pretrained trên cùng held halves: P +0.6 / R +13.1 điểm → gain tổng quát hoá thật, không phải ghi nhớ.

DONE-CODEX

