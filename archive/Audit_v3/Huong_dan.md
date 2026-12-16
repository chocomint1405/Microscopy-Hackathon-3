# Adaptive SE trên 12 vùng HCCI

Mở Adaptive_SE_Audit.pdf để trình chiếu. Chi_phi_va_coverage.pdf là hình phụ cho phần thảo luận. Các slide rời trong figures có bản SVG chỉnh được chữ bằng Segoe UI, PNG và PDF. Thư mục data chứa kết quả. Thư mục replay chứa mô hình đã khóa, dữ liệu dự đoán trung gian và mã để tính lại.

## Cách trả lời khi giám khảo hỏi

**Đóng góp của SE là bao nhiêu?** Với cùng quyết định trên 11 vùng khác, thay C bằng B ở vùng 7 cho MAE 2,8518 pp. Bản có C đạt 1,8967 pp. Khoảng cách 0,9551 pp đến từ đúng một vùng. So với luôn dùng A (5,6329 pp), 74,4% mức giảm MAE đã xuất hiện khi chỉ chọn A hoặc B. B đứng riêng đạt 7,4213 pp. Ở AsCast Detail Nital, B sai 44,11 pp còn A sai 0,63 pp. Chính việc đổi nhánh tránh được lỗi này. Nếu buộc chọn A ở mọi vùng có d > 10 pp, MAE là 3,8347 pp. Hai đối chứng không SE trả lời hai câu hỏi khác nhau.

**Có chọn theo kết quả kiểm tra không?** Đã xem dữ liệu công khai khi phát triển ngưỡng 10/5 và chọn bỏ nhóm đặc trưng kết cấu sau ablation. Mỗi mô hình LOSO học trọng số và chuẩn hóa trên các mẫu khác, nhưng tập 12 vùng vẫn tác động đến thiết kế chung. Vì thế không dùng 1,90 pp làm ước lượng độc lập. Không có bằng chứng rằng riêng vùng số 7 quyết định cách chọn ngưỡng.

**Vòng trong chọn gì?** Mỗi lượt để một specimen ngoài, đổi vai hai mẫu còn lại để chấm tám vùng. Chọn theo MAE, sau đó chi phí, d nhỏ hơn, s nhỏ hơn, ưu tiên bộ đầy đủ khi vẫn hòa. Lưới d gồm 5, 7,5, 8, 9, 10, 11, 12, 12,5, 15, 20 pp. Lưới s gồm 4, 5, 6 pp. Hai bộ đặc trưng là đầy đủ và rút gọn. Số cấu hình đồng hạng trước khi phá hòa trong phép chọn chung là 4, 6, 4 theo thứ tự mẫu ở trang 6. Việc thử 4,95 pp là kiểm tra độ nhạy hậu nghiệm.

Tại seed 17, chỉ chọn bộ đặc trưng trong vòng trong cho 2,5504 pp. Chỉ chọn ngưỡng với bộ rút gọn cho 3,3785 pp và không dùng SE. Chọn cả hai cho 2,8579 pp với 1 lần dùng SE, 1 lỗi > 5 pp ở AsCast Overview Vilella (9,11 pp). Lần này ba fold đều chọn bộ đầy đủ với 10/5, 11/5 và 7,5/5. Cùng kết quả với bộ đầy đủ cố định do các quyết định ngoài tình cờ trùng nhau. Thay C bằng B trong chính lần chạy nested đưa MAE về 3,7847 pp. Trong 20 seed, 17 lần dùng C ở vùng 7. Lặp seed chỉ đánh giá ảnh hưởng của lấy mẫu pixel. Cần thêm mẫu độc lập có nhãn, ảnh BSE và SE cùng vùng.

**So ngẫu nhiên thế nào?** Giá mỗi ảnh low tỷ lệ với 0,3 hoặc 0,5 µs nhân số pixel. Cùng ngân sách trong từng fold chỉ có hai vị trí SE, một đạt 1,8967 và một đạt 2,8200 pp. Lấy trung bình toàn bộ khả năng cho 2,3584 pp. Xác suất chọn trúng vị trí tốt nhất khi bốc đều là 1/2. Không dùng nó làm p-value. Giữ tổng chi phí nhưng cho đổi fold có sáu vị trí, kỳ vọng 2,9879 pp. Chọn đều trong 12 vị trí cho 3,0622 pp với chi phí kỳ vọng 1,0833×. Oracle chỉ xét chọn một vị trí C và giữ nguyên A/B ở các vị trí khác. Kết quả C luôn bật là 5,3769 pp, không suy ra luật cố định sẽ tốt ở quần thể mới.

**Confidence và độ phân giải.** Trong roi.csv, risk = max(d/10, s/5) là chỉ số rủi ro đề xuất, confidence = 1/(1+risk) chỉ để xếp hạng, chưa hiệu chuẩn thành xác suất đúng. Tương quan Spearman của risk với sai số khi luôn dùng B là 0,643, với A/B trước SE là 0,308 và sau quyết định là 0,245. Điều kiện gọi C tương đương gate = min(d/10, s/5) > 1. Tương quan của gate với sai số cuối là 0,657, chỉ là quan sát hậu nghiệm. Không dùng các hệ số này để chỉnh chính sách. Đồ thị coverage xếp hạng vùng trong từng mẫu sau đo, giữ lại 1–4 vùng, nên chi phí không đổi. Tất cả chính sách chính đều chấp nhận 12/12 vùng. Hai mẫu số của tỷ lệ dừng sai trùng nhau khi độ phủ 100%.

Ảnh 1024 × 1024 giảm xuống 256 × 256. Nhãn học theo đa số trong ô 4 × 4, tính cả trường hợp đúng một nửa. Điểm A dùng sigmoid(−6m), m là giá trị nhỏ thứ 10 của các độ lệch chuẩn hóa, giới hạn từ −1,5 đến 1,5. Độ lệch bằng mức xám trừ trung điểm hai phân vị rồi chia độ rộng phân vị. Ở mỗi ảnh có 2 độ làm mờ Gaussian, 3 bán kính phép đóng và 3 cặp phân vị. Tính điểm cuối với nhãn gốc 1024² sau khi lặp mỗi pixel dự đoán thành khối 4 × 4. Nếu thay riêng nhãn chấm bằng nhãn đa số 256² thì MAE 1,8632 pp và IoU 0,7936 so với 1,8967 và 0,7920. Thử nghiệm này không đo hiệu quả của một mô hình huấn luyện ở 1024². FP và FN là phần trăm diện tích trên toàn ảnh hoặc phần tư ảnh nêu rõ. Tỷ phần sai là |FP − FN|. Tổng pixel sai là FP + FN. Mọi phép trừ dùng số chưa làm tròn.

## Dữ liệu và cách chạy lại

- roi.csv dùng ID như scatter, tỷ phần và sai số theo thang 0–100, IoU theo thang 0–1. bench.csv tổng hợp. one_SE.csv liệt kê đủ 12 phương án. grid.csv cho biết lựa chọn khi đổi ngưỡng. nested_by_seed.csv và nested_selections.csv kiểm tra mô hình trong từng fold. grid_eval.csv và quadrants.csv là hai phép kiểm tra mặt nạ.
- Với Python và thư viện trong replay/locked/requirements.txt, mở terminal trong replay rồi chạy các lệnh dưới. Thay DATA bằng đường dẫn thư mục chứa các phần result_1A/D0 hoặc thư mục processed của đề. Trong bản tổng hợp này, từ archive/Audit_v3/replay dùng ../../../data/processed làm DATA.
- audit_final.py kiểm tra checksum và dự đoán theo từng mẫu giữ riêng, đối chiếu từng pixel với mask đã lưu, tái lập Otsu và các đối chứng. Đây là mã đánh giá ngoại tuyến, đọc đủ SE để so các đối chứng. Quyết định chỉ phụ thuộc BSE. Hàm infer trong locked/locked.py chỉ gọi get_se khi chọn C. nested_replay.py dùng dự đoán từng fold đã lưu để tính lại 240 lượt chọn, không huấn luyện lại các mô hình. extra.py phân tích mask. tradeoff.py vẽ đồ thị chi phí và độ phủ.

```
python audit_final.py "DATA"
python nested_replay.py
python extra.py "DATA"
python tradeoff.py
```

## Nguồn

- [Kết quả đối chứng MicHack3](https://github.com/DL4EM/michack3-reliable-sem/blob/main/docs/baseline-results.md)
- [Quy tắc chấm](https://github.com/DL4EM/michack3-reliable-sem/blob/main/docs/evaluation.md)
- [Phân đoạn starter](https://github.com/DL4EM/michack3-reliable-sem/blob/main/src/reliable_sem/core.py) và [đánh giá](https://github.com/DL4EM/michack3-reliable-sem/blob/main/src/reliable_sem/benchmark.py)
- [HCCI, Bachmann và cộng sự](https://doi.org/10.5281/zenodo.21931379), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Ảnh đã cắt, thu nhỏ, đánh dấu và so với mặt nạ tham chiếu xấp xỉ.

