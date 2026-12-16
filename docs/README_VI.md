# Adaptive SE với đủ đặc trưng trên 3 mẫu HCCI

Luật được đánh giá là `adaptive|10|5|1|all`. Mỗi lượt LOSO giữ riêng toàn bộ 4 vùng của một mẫu, học trên 8 vùng của 2 mẫu còn lại. B có 21 đặc trưng, C có 46. Mỗi seed từ 0 đến 19 lấy 4.096 pixel mỗi vùng học, hồi quy logistic giữ C = 1. Không chọn lại tham số. Ngưỡng 10/5 được nhận ra sau khi đã xem dữ liệu. Với τ = 5 pp, bất đẳng thức tam giác bảo đảm nếu |A − B| > 2τ thì ít nhất một nhánh sai quá τ. Điều này không cho biết nhánh nào sai. T_s = τ là quy ước.

## Kết quả chính

Tính trung bình đều 4 vùng trong mỗi mẫu, sau đó trung bình đều 3 mẫu. Bảng báo trung bình ± độ lệch chuẩn mẫu giữa 20 seed. Mỗi seed dùng lại ba mẫu phát triển, nên độ lệch chuẩn chỉ mô tả tác động của lấy mẫu pixel.

| Chỉ số | Adaptive SE | Giữ tuyến, thay C bằng B |
|---|---:|---:|
| MAE (pp) | 2,676 ± 0,361 | 3,581 ± 0,351 |
| IoU trung bình từng vùng | 0,7886 ± 0,0012 | 0,7742 ± 0,0011 |
| FP trên toàn ảnh (%) | 3,46 ± 0,24 | 4,40 ± 0,23 |
| FN trên toàn ảnh (%) | 3,96 ± 0,19 | 4,00 ± 0,18 |
| FP + FN trên toàn ảnh (%) | 7,41 ± 0,08 | 8,40 ± 0,07 |
| Vùng chụp SE mỗi seed | 1 | 0 |
| Chi phí tương đối | 1,0625× | 1× |

Từng pixel dự đoán 256 × 256 được lặp thành khối 4 × 4 trước khi đối chiếu nhãn gốc 1024 × 1024. IoU = TP / (TP + FP + FN) tính riêng từng vùng. FP và FN chia cho 1.048.576 pixel, không chia riêng cho lớp nền hay carbide. MAE dùng |FP% − FN%| ở từng vùng rồi mới lấy trung bình. Mọi tổng và chênh lệch tính trước khi làm tròn.

| Mẫu | MAE (pp) | IoU | FP (%) | FN (%) |
|---|---:|---:|---:|---:|
| AsCast | 3,52 | 0,7902 | 5,08 | 5,30 |
| Q980_0h_WC | 2,38 | 0,7840 | 3,14 | 3,75 |
| Q980_9h_AC | 2,13 | 0,7915 | 2,15 | 2,82 |

MAE dao động 2,109–3,002 pp, IoU 0,7860–0,7903. Có 7 seed không vùng nào sai quá 5 pp và 13 seed có một vùng sai. Cả 13 lần đều ở AsCast Overview Vilella, nhánh A. AUROC gộp của R = max(d/10, s/5) là 0,648. Chỉ số chưa hiệu chuẩn và không dùng để từ chối vùng. Tất cả 12 vùng đều có kết quả.

Ở cả 20 seed, chỉ Q980_0h_WC Overview Nital dùng SE. Tại đây, thay B bằng C làm MAE giảm từ 13,44 xuống 2,59 pp, IoU tăng từ 0,4022 lên 0,5746, FP giảm từ 18,89% xuống 7,54% và FN giảm từ 5,45% xuống 4,96%. Trên cả 12 vùng, mức giảm MAE theo cặp là 0,904 ± 0,032 pp. Chưa có kiểm chứng trên mẫu độc lập.

## Kiểm tra tính nhất quán

| Phương án trên 20 seed | MAE (pp) | IoU |
|---|---:|---:|
| Luôn A | 5,63 | 0,7656 |
| Luôn B | 8,50 | 0,6997 |
| Luôn C | 6,72 | 0,7386 |

Các số 7,42 và 5,38 pp của B và C thuộc bộ rút gọn ở seed 17. Bản audit gốc cũng tạo grid.csv cho cấu hình đó. Lưới của bộ đầy đủ dưới đây chỉ dùng để mô tả độ nhạy. Giữ nguyên 10/5 để tránh chọn theo kết quả đã xem.

| T_d / T_s (pp) | MAE (pp) | Lượt đổi nhánh so với 10/5 trên 240 lượt | SE mỗi seed |
|---|---:|---:|---:|
| 9 / 5 | 3,076 | 21 | 1 |
| 10 / 5 | 2,676 | 0 | 1 |
| 11 / 5 | 2,423 | 8 | 1 |
| 10 / 4,95 | 3,978 | 20 | 2 |

Ở AsCast Detail Vilella, s = 4,95224 pp. Hạ ngưỡng xuống 4,95 pp khiến vùng này chuyển từ A sang C ở mọi seed.

## Tái lập

Dùng Python và các phiên bản trong versions.txt. Chạy từ thư mục giải nén, tốt nhất trong một bản sao mới. Cần dữ liệu gốc của đề có result_1A/D0 hoặc thư mục processed có index.json, images và labels. Dữ liệu D0 đã có trong data/processed.

    python -B audit_full.py data/processed reference

Mã sẽ ghi lại thư mục recomputed. Có thể thêm đối số thứ hai là thư mục kết quả của MicHack3_Nested_LOSO_v3 có estimates.csv, packed.npy và outer_roi.csv để kiểm tra từng bit dự đoán với bản lưu. Bản audit gốc khóa no_texture ở seed 17. Script này dùng cùng quy tắc chấm, huấn luyện lại bộ all ở cả 60 fold và chỉ dùng nhãn giữ riêng khi tính điểm. Mã tính sẵn C cho mọi vùng để đối chứng ngoại tuyến. Chỉ quyết định từ BSE mới xác định lượt SE tính phí.

- summary.csv ghi trung bình, SD, min, max theo seed. seeds.csv và specimens.csv tách chi tiết.
- roi.csv có 5 phương án × 240 lượt, gồm cả số pixel nguyên. Lọc method = adaptive cho bảng chính.
- grid.csv kiểm tra độ nhạy. hashes.csv chứa SHA-256 của nhãn bool và ba dự đoán đóng gói theo thứ tự A, B, C. SHA256.txt dùng kiểm tra tệp xuất sau khi chạy, không phải đăng ký trước thí nghiệm.
- Dữ liệu HCCI của Bachmann và cộng sự, Zenodo 21931379, CC BY 4.0. Nhãn tham chiếu là xấp xỉ.
